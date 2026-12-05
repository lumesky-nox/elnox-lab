"""Pinned, deterministic elnox source rehearsal packages."""

from dataclasses import dataclass
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import re
import stat
import subprocess
import sys
import tomllib
import zipfile


class DistributionRefusal(ValueError):
    """A source package or request did not establish its authority."""


REPOSITORY = "https://github.com/lumesky-nox/elnox-lab.git"
FORMAT = "elnox-source-v1"
MANIFEST = "elnox-manifest.json"
CHANNEL = "offline-rehearsal"
TARGETS = ("darwin-arm64", "darwin-x64", "linux-arm64", "linux-x64", "win32-x64")
PYTHON = ">=3.11,<3.15"
INSTALL_ENTRY = "scripts/install_elnox.py"
NOTICES = ("LICENSE", "docs/internal/UPSTREAM.md")
FILES = tuple(sorted((
    *NOTICES, "SOUL.md", "elnox_agents.py", "elnox_bootstrap.py", "elnox_provision.py",
    "elnox_session_store.py", "elnox_windows_desktop.py", "elnox_windows_gateway.py",
    "elnox_windows_store.py", "product_ownership.py", INSTALL_ENTRY, "scripts/install_elnox_windows.py",
)))
EXCLUDED = (
    "Desktop and gateway builds", "runtime workers and Python distribution", "third-party packages and assets",
    "Hermes installer and updater", "live feeds and signing data", "working-tree files",
)
MAX_FILE = 512 * 1024
MAX_PACKAGE = 4 * 1024 * 1024


@dataclass(frozen=True)
class SourcePackage:
    commit: str
    manifest_sha256: str
    files: dict[str, bytes]


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_json(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":")) + "\n").encode()


def target_for(system: str, machine: str) -> str:
    arch = {"amd64": "x64", "x86_64": "x64", "arm64": "arm64", "aarch64": "arm64"}.get(machine.lower())
    target = f"{system}-{arch}"
    if target not in TARGETS:
        raise DistributionRefusal(f"unsupported elnox source target {system}/{machine}")
    return target


def host_target() -> str:
    if not ((3, 11) <= sys.version_info[:2] < (3, 15)):
        raise DistributionRefusal(f"source setup requires trusted Python {PYTHON}")
    return target_for(sys.platform, platform.machine())


def git(root: Path, *args: str, input_bytes: bytes | None = None, timeout: int = 20) -> bytes:
    # Git may read missing objects from a promisor remote by default.
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
    env.update(GIT_ALLOW_PROTOCOL="", GIT_GRAFT_FILE=os.devnull, GIT_NO_LAZY_FETCH="1",
               GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0")
    result = subprocess.run(["git", "--no-replace-objects", "-c", "core.fsmonitor=false", *args], cwd=root, env=env,
                            input=input_bytes, capture_output=True, check=False, timeout=timeout)
    if result.returncode:
        raise DistributionRefusal(f"local Git verification failed ({args[0]})")
    return result.stdout


def require_commit(root: Path, commit: str) -> None:
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise DistributionRefusal("use an explicitly trusted full Git commit SHA")
    if (root.absolute() != root.resolve()
            or root.resolve() != Path(os.fsdecode(git(root, "rev-parse", "--show-toplevel").removesuffix(b"\n"))).resolve()
            or git(root, "config", "--local", "--no-includes", "--get-all", "remote.origin.url").splitlines()
            != [REPOSITORY.encode()]):
        raise DistributionRefusal("Git source must be the explicit elnox lab checkout")
    if git(root, "cat-file", "-t", commit).strip() != b"commit":
        raise DistributionRefusal("source SHA must identify a local commit")


def _blob(root: Path, commit: str, name: str, *, limit: int = MAX_FILE) -> bytes:
    entry = git(root, "ls-tree", "-z", commit, "--", name)
    if not re.fullmatch(rb"100644 blob [a-f0-9]{40}\t" + re.escape(name.encode()) + rb"\0", entry):
        raise DistributionRefusal(f"expected a regular non-executable Git blob for {name}")
    spec = f"{commit}:{name}"
    if not 0 < int(git(root, "cat-file", "-s", spec)) <= limit:
        raise DistributionRefusal(f"unexpected source size for {name}")
    return git(root, "cat-file", "blob", spec)


def _manifest(commit: str, files: dict[str, bytes]) -> bytes:
    return canonical_json({
        "schema": 1, "product": "elnox", "format": FORMAT, "channel": CHANNEL, "publisher": None,
        "source": {"repository": REPOSITORY, "commit": commit},
        "runtime": {"external": [], "python": PYTHON, "dependencies": "standard-library-only"},
        "targets": TARGETS, "entry_points": {"native_python": INSTALL_ENTRY},
        "notices": NOTICES, "excluded": EXCLUDED,
        "files": {name: {"size": len(data), "sha256": digest(data)} for name, data in files.items()},
    })


def files_from_commit(root: Path, commit: str) -> dict[str, bytes]:
    require_commit(root, commit)
    metadata = tomllib.loads(_blob(root, commit, "pyproject.toml").decode())
    if metadata.get("project", {}).get("requires-python") != PYTHON:
        raise DistributionRefusal("the source Python requirement has changed")
    return {name: _blob(root, commit, name) for name in FILES}


def prepare(root: Path, commit: str, output: Path) -> str:
    files = files_from_commit(root, commit)
    manifest = _manifest(commit, files)
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as package:
        for name, contents in [(MANIFEST, manifest), *files.items()]:
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o600) << 16
            package.writestr(info, contents)
    if output.absolute().parent != output.parent.resolve(strict=True):
        raise DistributionRefusal("choose an unaliased output directory")
    with output.open("xb") as handle:
        handle.write(data.getbuffer())
    return digest(manifest)


def _read_package(path: Path) -> bytes:
    info = path.lstat()
    reparse = getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    if path.absolute() != path.resolve(strict=True) or reparse or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise DistributionRefusal("package must be an unaliased local regular file")
    with path.open("rb") as handle:
        if not os.path.samestat(info, os.fstat(handle.fileno())):
            raise DistributionRefusal("package changed while opening")
        data = handle.read(MAX_PACKAGE + 1)
    if len(data) > MAX_PACKAGE:
        raise DistributionRefusal("source package exceeds its size limit")
    return data


def verify(path: Path, manifest_sha256: str) -> SourcePackage:
    return verify_bytes(_read_package(path), manifest_sha256)


def verify_bytes(data: bytes, manifest_sha256: str) -> SourcePackage:
    if not re.fullmatch(r"[0-9a-f]{64}", manifest_sha256):
        raise DistributionRefusal("an independently trusted manifest SHA-256 is required")
    if len(data) > MAX_PACKAGE:
        raise DistributionRefusal("source package exceeds its size limit")
    with zipfile.ZipFile(io.BytesIO(data)) as package:
        members = package.infolist()
        if tuple(item.filename for item in members) != (MANIFEST, *FILES):
            raise DistributionRefusal("unexpected, missing or duplicate source package entries")
        for item in members:
            if (item.compress_type != zipfile.ZIP_STORED or not 0 < item.file_size <= MAX_FILE
                    or item.orig_filename != item.filename or item.extra
                    or item.external_attr >> 16 != (stat.S_IFREG | 0o600) or item.flag_bits & 1):
                raise DistributionRefusal(f"invalid payload entry {item.filename}")
        raw = package.read(MANIFEST)
        if digest(raw) != manifest_sha256:
            raise DistributionRefusal("source manifest does not match the trusted SHA-256")
        manifest = json.loads(raw)
        origin = manifest.get("source") if isinstance(manifest, dict) else None
        commit = origin.get("commit") if isinstance(origin, dict) else None
        if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
            raise DistributionRefusal("invalid source commit in the manifest")
        files = {name: package.read(name) for name in FILES}
    if raw != _manifest(commit, files):
        raise DistributionRefusal("source package contents or authority differ from the verified manifest")
    return SourcePackage(commit, manifest_sha256, files)


def stage(package: SourcePackage, directory: Path) -> None:
    """Materialize bytes already verified, never re-open the archive."""
    for name, contents in package.files.items():
        target = directory / name
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with target.open("xb") as handle:
            handle.write(contents)
