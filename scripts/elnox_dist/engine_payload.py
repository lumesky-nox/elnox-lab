"""Build and verify an offline, commit-bound elnox Python application archive."""

from hashlib import sha1
import io
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import stat
import sys
from tempfile import TemporaryDirectory
import tomllib
from zipfile import BadZipFile
from zlib import error as CompressionError

from . import engine_stamp, runtime_archive as archive, source
from .source import DistributionRefusal


FORMAT = "elnox-engine-payload-v1"
TARGET = "linux-x64"
STAMP = "install-stamp.json"
HEX40 = re.compile(r"[0-9a-f]{40}")
HEX64 = re.compile(r"[0-9a-f]{64}")
ROOTS = (
    "acp_adapter", "agent", "approval", "bots", "browser", "cron", "gateway", "hermes_agent",
    "hermes_cli", "hermes_platform", "locales", "optional-mcps", "optional-skills", "persistence",
    "plugin-catalog", "plugins", "pm", "providers", "scripts/whatsapp-bridge", "session_rules", "skills",
    "speech", "starter-profiles", "terminal_backends", "tools", "tui_gateway", "utils",
)
NOTICES = (
    "LICENSE", "docs/internal/UPSTREAM.md", "plugins/security-guidance/LICENSE",
    "plugins/security-guidance/NOTICE",
)
ROOT_FILES = {
    *NOTICES, ".env.example", "README.md", "SOUL.md", "cli-config.yaml.example", "pyproject.toml", "uv.lock",
}
REQUIRED = {
    *ROOT_FILES, STAMP, "cli.py", "hermes_constants.py", "run_agent.py", "agent/legacy_cli.py",
    "acp_adapter/entry.py", "hermes_cli/main.py", "hermes_cli/_parser.py",
    "hermes_cli/subcommands/plugins.py", "hermes_cli/config.py", "hermes_cli/plugins.py",
    "hermes_cli/plugin_catalog.py", "hermes_cli/plugins_cmd.py", "hermes_cli/plugins_cmd_install.py",
    "hermes_cli/plugins_cmd_catalog.py", "hermes_cli/plugins_loader.py", "hermes_cli/plugins_context.py",
    "hermes_cli/plugin_capabilities.py", "hermes_cli/default_plugins.py",
    "hermes_cli/default_plugins_ensure.py", "hermes_cli/agent_plugins.py",
    "hermes_cli/desktop_plugin_install.py", "hermes_cli/plugin_host.py", "hermes_cli/plugin_oauth.py",
    "plugins/plugin_loader.py", "plugins/plugin_storage.py", "plugins/security-guidance/plugin.yaml",
    "plugins/security-guidance/__init__.py", "plugins/security-guidance/patterns.py",
    "plugin-catalog/README.md", "plugin-catalog/removed.yaml",
    "pm/lock.json", "pm/pyproject.toml", "pm/uv.lock",
}
ENTRY_POINTS = {
    "hermes": "hermes_cli.main:main", "hermes-agent": "agent.legacy_cli:main", "hermes-acp": "acp_adapter.entry:main",
}
EXCLUSIONS = (
    "distribution installers and startup wrappers", "elnox native runtime and receipt code",
    "compiled Desktop, web and TUI clients", "repository tooling, tests and checkout metadata",
    "third-party dependency wheels and interpreters", "network-fetched plugins and model assets",
    "configuration, secrets and profile data created by users",
)
TEXT_SUFFIXES = frozenset("""
    .bib .bst .css .example .gitignore .html .ini .js .json .lock .md .mjs .npmrc .ps1 .py
    .service .sh .sha256 .sty .tex .tmpl .toml .ts .tsx .txt .yaml .yml
""".split())
DATA_HEADERS = {".jpeg": b"\xff\xd8\xff", ".jpg": b"\xff\xd8\xff", ".pdf": b"%PDF-", ".png": b"\x89PNG\r\n\x1a\n",
                ".wav": b"RIFF"}
MODEL = "speech/wake_word/wakewords/hey_hermes.tflite"
# These files lack an interpreter directive in the reviewed tree.
DATA_MODES = {
    "optional-skills/devops/docker-management/SKILL.md", "optional-skills/devops/watchers/scripts/_watermark.py",
    "plugin-catalog/aegis-gate.yaml", "plugins/disk-cleanup/disk_cleanup.py",
}
REQUIREMENT = re.compile(
    r"([a-zA-Z0-9_.-]+)(?:\[([a-zA-Z0-9_,.-]+)\])?((?:(?:[<>=!~]=?)[\w.*+-]+,?)+)(?:\s*;\s*.+)?\Z"
)
ANDROID_PSUTIL = (
    "psutil @ git+https://github.com/giampaolo/psutil.git@380bd2b59c67b0e1b04bbf3a90b11744f4f96644"
    " ; sys_platform == 'android' and python_version >= '3.14'"
)


def _selected(name: str) -> bool:
    return (
        name in ROOT_FILES or any(name.startswith(root + "/") for root in ROOTS)
        or ("/" not in name and name.endswith(".py") and name != "setup.py"
            and not name.startswith(("elnox_", "hermes_constants_scratch")))
    )


def _check_member(name: str, item: archive.Member) -> None:
    path = PurePosixPath(name)
    suffix = path.suffix.lower()
    if not _selected(name):
        raise DistributionRefusal(f"unexpected application member {name}")
    if item.executable and (suffix not in {".py", ".sh", ".js", ".mjs"} or not item.data.startswith(b"#!")):
        raise DistributionRefusal(f"undeclared executable content at {name}")
    if name == MODEL and item.data[4:8] == b"TFL3":
        return
    if suffix in DATA_HEADERS and item.data.startswith(DATA_HEADERS[suffix]):
        if suffix != ".wav" or item.data[8:12] == b"WAVE":
            return
    if suffix not in TEXT_SUFFIXES and path.name not in {
        ".gitignore", ".npmrc", "LICENSE", "Makefile", "NOTICE", "PASSKEY-LICENSE",
    }:
        raise DistributionRefusal(f"unexpected binary or file type at {name}")
    if b"\0" in item.data or item.data.startswith((b"MZ", b"\x7fELF", b"!<arch>\n", b"PK\x03\x04")):
        raise DistributionRefusal(f"unexpected binary content at {name}")
    try:
        item.data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise DistributionRefusal(f"unexpected non-UTF-8 content at {name}") from exc


def _git_entries(repo: Path, commit: str) -> list[tuple[str, bytes, int, bool]]:
    listing = source.git(repo, "ls-tree", "-r", "-l", "-z", commit)
    entries = []
    for line in listing.split(b"\0")[:-1]:
        header, raw_path = line.split(b"\t", 1)
        name = raw_path.decode("utf-8", errors="surrogateescape")
        if not _selected(name):
            continue
        mode, kind, oid, size = header.split()
        if kind != b"blob" or mode not in {b"100644", b"100755"} or not size.isdigit():
            raise DistributionRefusal(f"expected a regular Git blob for {name}")
        entries.append((name, oid, int(size), mode == b"100755" and name not in DATA_MODES))
    if len(entries) + 2 > archive.MAX_MEMBERS or sum(size for _, _, size, _ in entries) > archive.MAX_OUTPUT:
        raise DistributionRefusal("application source inventory exceeds the archive limits")
    archive.check_names([source.MANIFEST, STAMP, *(name for name, *_ in entries)])
    return entries


def _source_members(repo: Path, commit: str, stamp: dict) -> dict[str, archive.Member]:
    entries = _git_entries(repo, commit)
    requests = b"".join(oid + b"\n" for _, oid, _, _ in entries)
    stream = io.BytesIO(source.git(repo, "cat-file", "--batch", input_bytes=requests, timeout=90))
    members = {STAMP: archive.Member(source.canonical_json(stamp))}
    for name, oid, size, executable in entries:
        size_bytes = str(size).encode()
        if stream.readline(256) != oid + b" blob " + size_bytes + b"\n":
            raise DistributionRefusal(f"missing or invalid Git object for {name}")
        data = stream.read(size)
        git_blob = sha1(b"blob " + size_bytes + b"\0" + data, usedforsecurity=False).hexdigest().encode()
        if git_blob != oid or stream.read(1) != b"\n":
            raise DistributionRefusal(f"Git object hash or length mismatch for {name}")
        members[name] = archive.Member(data, executable)
    if stream.read(1):
        raise DistributionRefusal("unexpected data after the Git object batch")
    return members


def _normal_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _requirements(project: dict, packages: list[dict]) -> list[str]:
    root = next(package for package in packages
                if package["name"] == "hermes-agent" and package["source"] == {"editable": "."})
    core = {_normal_name(entry["name"]) for entry in root["dependencies"]}
    declared = project["dependencies"]
    seen = set()
    for requirement in declared:
        if requirement == ANDROID_PSUTIL:
            continue  # The reviewed Android-only direct reference is outside the Linux x64 closure.
        match = REQUIREMENT.fullmatch(requirement)
        if not match:
            raise DistributionRefusal(f"core dependency is not a reviewed requirement: {requirement}")
        name, extras, spec = match.groups()
        normalized = _normal_name(name)
        exact = re.fullmatch(r"==([\w.+-]+)", spec)
        metadata = root["metadata"]["requires-dist"]
        if normalized not in core or not any(
            entry["name"] == normalized and entry.get("specifier") == spec
            and sorted(entry.get("extras", [])) == sorted(extras.split(",") if extras else [])
            for entry in metadata
        ) or not any(
            package["name"] == normalized and (exact is None or package["version"] == exact[1])
            and package["source"] == {"registry": "https://pypi.org/simple"}
            and any(HEX64.fullmatch(wheel.get("hash", "").removeprefix("sha256:"))
                    for wheel in package.get("wheels", []))
            for package in packages
        ):
            raise DistributionRefusal(f"core dependency is missing a reviewed wheel lock: {requirement}")
        seen.add(normalized)
    if seen != core:
        raise DistributionRefusal("core declarations and lock dependency names differ")
    return declared


def _runtime(members: dict[str, archive.Member]) -> dict:
    try:
        project = tomllib.loads(members["pyproject.toml"].data.decode())["project"]
        lock = tomllib.loads(members["uv.lock"].data.decode())
        managed = json.loads(members["pm/lock.json"].data)["packages"]
        tools = {name: {"version": managed[name]["version"], **managed[name]["artifacts"][TARGET]}
                 for name in ("python", "uv")}
        requirements = _requirements(project, lock["package"])
    except (KeyError, ValueError, TypeError, AttributeError, StopIteration) as exc:
        raise DistributionRefusal("invalid application dependency declaration or lock") from exc
    if (project["name"] != "hermes-agent" or project["requires-python"] != source.PYTHON
            or project["scripts"] != ENTRY_POINTS or lock["requires-python"].replace(" ", "") != source.PYTHON
            or not tools["python"]["version"].startswith("3.14.")
            or any(not HEX64.fullmatch(entry.get("sha256", "")) or not entry.get("url", "").startswith("https://")
                   for entry in tools.values())):
        raise DistributionRefusal("invalid application entry point or Linux dependency contract")
    return {
        "target": TARGET, "python": source.PYTHON, "tools": tools, "coreRequirements": requirements,
        "coreLock": "uv.lock", "packageManagerLock": "pm/uv.lock", "toolLock": "pm/lock.json",
        "wheelPolicy": "compatible locked wheels with SHA-256; offline; no sources or extras",
        "stdlib": ["ctypes", "multiprocessing", "sqlite3", "ssl", "subprocess", "venv"],
        "external": ["Git for plugin checkout and updates"],
        "optional": "Inherited PM and plugin policy controls installation of extras and plugin dependencies.",
    }


def _manifest(members: dict[str, archive.Member], commit: str, tree: str, date: int) -> dict:
    missing = REQUIRED - members.keys()
    if missing:
        raise DistributionRefusal("missing required application files: " + ", ".join(sorted(missing)))
    expected_stamp = archive.Member(source.canonical_json(engine_stamp.record(commit, date)))
    if members[STAMP] != expected_stamp:
        raise DistributionRefusal("foreign or changed application engine stamp")
    for name, member in members.items():
        if name != STAMP:
            _check_member(name, member)
    return {
        "format": FORMAT, "product": "elnox", "engineVersion": engine_stamp.HERMES_VERSION,
        "source": {"repository": source.REPOSITORY, "commit": commit, "tree": tree, "commitDate": date},
        "stamp": {"path": STAMP, "sha256": expected_stamp.record()["sha256"]},
        "entryPoints": ENTRY_POINTS, "notices": list(NOTICES), "exclusions": list(EXCLUSIONS),
        "runtime": _runtime(members), "files": {name: item.record() for name, item in members.items()},
    }


def build(repo: Path, commit: str, output: Path) -> str:
    stamp = engine_stamp.from_git(repo, commit)
    tree = source.git(repo, "rev-parse", commit + "^{tree}").decode().strip()
    members = _source_members(repo, commit, stamp)
    return archive.write_package(output, _manifest(members, commit, tree, stamp["commitDate"]), members)


def verify(package: Path, pin: str, commit: str, *, repo: Path | None = None) -> tuple[dict, dict[str, archive.Member]]:
    if not HEX64.fullmatch(pin) or not HEX40.fullmatch(commit):
        raise DistributionRefusal("independently pinned manifest SHA-256 and full source commit are required")
    try:
        manifest, members = archive.open_package(archive.checked_file(package), pin, canonical=True)
        identity = manifest["source"]
        tree, date = identity["tree"], identity["commitDate"]
        if (identity["repository"] != source.REPOSITORY or identity["commit"] != commit
                or not HEX40.fullmatch(tree) or type(date) is not int or not 0 <= date <= 253402300799):
            raise DistributionRefusal("unexpected application source or commit identity")
        if manifest != _manifest(members, commit, tree, date):
            raise DistributionRefusal("application manifest metadata differs from the verified payload contract")
        if repo is not None:
            stamp = engine_stamp.from_git(repo, commit)
            if (source.git(repo, "rev-parse", commit + "^{tree}").decode().strip() != tree
                    or _source_members(repo, commit, stamp) != members):
                raise DistributionRefusal("application inventory differs from the pinned Git tree")
    except DistributionRefusal:
        raise
    except (BadZipFile, CompressionError, KeyError, ValueError, TypeError, OverflowError, OSError) as exc:
        raise DistributionRefusal("invalid application archive or manifest") from exc
    return manifest, members


def stage(package: Path, pin: str, commit: str, destination: Path) -> None:
    """Materialize into a new disposable directory. This does not install or launch anything."""
    if sys.platform != "linux" or platform.machine().lower() not in {"x86_64", "amd64"}:
        raise DistributionRefusal("application staging requires the reviewed Linux x64 target")
    manifest, members = verify(package, pin, commit)
    _stage_into({**members, source.MANIFEST: archive.Member(source.canonical_json(manifest))}, destination)


def _stage_into(members: dict[str, archive.Member], destination: Path) -> None:
    import fcntl

    from scripts.install_elnox import _check_peer_boundaries, _read_only_peer_roots

    parent = destination.parent
    uid = os.getuid()  # windows-footgun: ok — stage requires Linux x64
    if not destination.is_absolute() or parent != parent.resolve(strict=True) or ".elnox" in destination.parts:
        raise DistributionRefusal("choose a new staging path outside installation roots")
    _check_peer_boundaries(destination, _read_only_peer_roots(uid, []))
    identity = parent.stat()
    if not stat.S_ISDIR(identity.st_mode) or identity.st_uid != uid or identity.st_mode & 0o077:
        raise DistributionRefusal("staging parent must be a private owner-controlled directory")
    for ancestor in parent.parents:
        if ancestor == ancestor.parent:
            continue
        info = ancestor.lstat()
        if info.st_uid not in {0, uid} or (info.st_mode & 0o022 and not info.st_mode & stat.S_ISVTX):
            raise DistributionRefusal("staging ancestor is writable by another principal")
    descriptor = os.open(parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        # A process exit releases the directory lock, including after an uncatchable interruption.
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if not os.path.samestat(identity, os.fstat(descriptor)) or os.path.lexists(destination):
            raise DistributionRefusal("choose an unused staging destination")
        with TemporaryDirectory(dir=parent, prefix=".elnox-engine-") as temporary:
            scratch = Path(temporary) / "app"
            scratch.mkdir(mode=0o700)
            archive.materialize(members, scratch)
            if not os.path.samestat(identity, parent.stat()) or os.path.lexists(destination):
                raise DistributionRefusal("staging destination changed before publication")
            scratch.rename(destination)
    finally:
        os.close(descriptor)
