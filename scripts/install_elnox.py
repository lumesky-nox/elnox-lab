"""Install elnox in an owner-controlled native source prefix."""

from __future__ import annotations

import argparse
from contextlib import ExitStack, contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import stat
import subprocess
import sys
from uuid import uuid4


SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE))  # The isolated interpreter imports only this trusted checkout.

from elnox_bootstrap import (
    BootstrapRefusal,
    MAX_RECEIPT_BYTES,
    MAX_RESOLVER_BYTES,
    RECEIPT,
    _entry_stat,
    _file_id,
    _open_probe_directory,
    _parse_installation,
    _read_record,
    _refuse_pending_recovery,
    _text,
    _verify_elf_probe_file,
)
from elnox_provision import _check_layout, _enroll, _json, _publish, _write_new, provision_default_agents, update_receipt
from product_ownership import observe_directory


_STAGED_BIN = ".elnox-bin"
_DESKTOP_ENROLLMENT = ".elnox-desktop-enrollment.json"
_PAYLOADS = {"elnox_bootstrap.py": "bootstrap_sha256", "product_ownership.py": "resolver_sha256",
             "SOUL.md": "soul_sha256", "LICENSE": "license_sha256"}
_OPTIONAL_PAYLOADS = {"elnox_agents.py": "agent_management_sha256",
                      "elnox_session_store.py": "session_store_sha256"}


@contextmanager
def _directory(location, uid, expected=None, *, parent=None):
    fd = _open_probe_directory(location, uid, expected, parent=parent)
    try:
        yield fd
    finally:
        os.close(fd)


def _identity(fd: int) -> tuple[int, int]:
    return _file_id(os.fstat(fd))


def _check_path(path: Path, fd: int) -> None:
    if path.resolve(strict=True) != path or _file_id(path.lstat()) != _identity(fd):
        raise BootstrapRefusal(f"{path} changed during installation")


def _read_only_peer_roots(uid: int, requested: list[Path]) -> list[str]:
    from pwd import getpwuid

    try:
        account_home = Path(getpwuid(uid).pw_dir)
    except KeyError as exc:
        raise BootstrapRefusal(f"cannot resolve a home directory for installation owner UID {uid}") from exc
    locations = [*requested, account_home / ".hermes"]
    selectors = ("HERMES_HOME", "HERMES_INSTALL_DIR", "HERMES_RUNTIME_DIR", "HERMES_GATEWAY_LOCK_DIR")
    ambient_home = os.environ.get("HOME")
    if ambient_home and Path(ambient_home).is_absolute():
        locations.append(Path(ambient_home) / ".hermes")
    if sys.platform == "darwin":
        homes = [account_home]
        if ambient_home and Path(ambient_home).is_absolute():
            homes.append(Path(ambient_home))
        locations.extend(home / "Library/Application Support" / name for home in homes
                         for name in ("Hermes", "Hermes Agent", "Hermes Light", "HermesBundled", "HermesLight"))
        selectors += ("HERMES_DESKTOP_USER_DATA_DIR", "HERMES_SHARED_AUTH_DIR")
    for key in selectors:
        if os.environ.get(key):
            locations.append(Path(os.environ[key]))
    for path in locations:
        if not path.is_absolute() or path.anchor != "/" or path == path.parent or ".." in path.parts:
            raise BootstrapRefusal(f"foreign root must be an absolute directory below /: {path}")
    return sorted({str(path) for path in locations})


def _check_peer_boundaries(prefix: Path, foreign: list[str]) -> None:
    comparison = Path(str(prefix).casefold()) if sys.platform == "darwin" else prefix
    if ".hermes" in comparison.parts:
        raise BootstrapRefusal(f"installation prefix uses the reserved Hermes home name: {prefix}")
    ancestors = set(prefix.parents)
    identities = {_file_id(path.lstat()) for path in ancestors}
    for path in (*foreign, str(SOURCE)):
        observed = observe_directory(Path(path))
        excluded = Path(observed.canonical)
        peer = Path(str(excluded).casefold()) if sys.platform == "darwin" else excluded
        if (comparison.is_relative_to(peer) or peer.is_relative_to(comparison)
                or observed.file_id in identities):
            raise BootstrapRefusal(f"installation prefix overlaps a foreign root: {excluded}")
    for path in ancestors:
        if (path / "hermes_bootstrap.py").is_file():
            raise BootstrapRefusal(f"installation prefix is within a Hermes root: {path}")
        if (path / "code" / RECEIPT).is_file():
            raise BootstrapRefusal(f"installation prefix is within an existing elnox installation: {path}")


def _stage_payload(code: int, uid: int) -> dict[str, str]:
    digests = {}
    with _directory(SOURCE, uid) as source:
        for name, key in {**_PAYLOADS, **_OPTIONAL_PAYLOADS}.items():
            if name in _OPTIONAL_PAYLOADS and _entry_stat(source, name) is None:
                continue
            content = _read_record(source, name, uid, MAX_RESOLVER_BYTES)
            _write_new(code, name, content)
            digests[key] = hashlib.sha256(content).hexdigest()
    return digests


def _initial_receipt(stage: int, prefix: Path, uid: int, foreign: list[str]) -> None:
    with ExitStack() as stack:
        directories = {str(prefix): list(_identity(stage))}
        handles = {}
        for name, target in (("code", "code"), ("runtime", "runtime"), (_STAGED_BIN, "bin")):
            os.mkdir(name, mode=0o700, dir_fd=stage)
            fd = stack.enter_context(_directory(name, uid, parent=stage))
            directories[str(prefix / target)] = list(_identity(fd))
            handles[name] = fd
        code = handles["code"]
        interpreter = Path(sys.executable).resolve(strict=True)
        record = {
            "version": 1, "product": "elnox", "principal": f"uid:{uid}",
            "installation_id": uuid4().hex, "code_root": str(prefix / "code"),
            "account_data_base": str(prefix), "runtime_root": str(prefix / "runtime"),
            "data_root": str(prefix / ".elnox"), "desktop_user_data": str(prefix / "desktop-state"),
            "directories": directories, "foreign_roots": foreign,
            "source_install_version": 2, "agent_roster_version": 2, "launcher_interpreter": str(interpreter),
            **_stage_payload(code, uid),
        }
        raw = _json(record)
        # Reserve enough space for the data directory entry added by provisioning.
        data_entry = _json({str(prefix / ".elnox"): [2**64 - 1, 2**64 - 1]})
        if len(raw) + len(data_entry) > MAX_RECEIPT_BYTES:
            raise BootstrapRefusal("the installation receipt is too large; reduce the foreign-root inventory")
        _write_new(code, RECEIPT, raw)
        os.fsync(code)
        os.fsync(stage)


def _initialize(parent: int, prefix: Path, uid: int, foreign: list[str]) -> None:
    if _entry_stat(parent, prefix.name) is not None:
        return
    staging = f".elnox-install-stage-{uuid4().hex}"
    os.mkdir(staging, mode=0o700, dir_fd=parent)
    with _directory(staging, uid, parent=parent) as stage:
        try:
            _initial_receipt(stage, prefix, uid, foreign)
            _check_path(prefix.parent, parent)
            _check_path(prefix.parent / staging, stage)
            _publish(parent, staging, prefix.name)
        finally:
            info = _entry_stat(parent, staging)
            if info is not None and _file_id(info) == _identity(stage):
                shutil.rmtree(staging, dir_fd=parent)


def _read_installation(prefix: Path, package: int, uid: int, *, transition=None) -> tuple[dict, dict]:
    try:
        with _directory("code", uid, parent=package) as code:
            raw = _read_record(code, RECEIPT, uid, MAX_RECEIPT_BYTES, private=True)
            record, inventory = _parse_installation(raw, prefix / "code", f"uid:{uid}", _identity(code))
            if transition is None:
                _refuse_pending_recovery(code, uid)
            source_version = record.get("source_install_version")
            if type(source_version) is not int or source_version not in {1, 2}:
                raise BootstrapRefusal("unsupported source installation version")
            payloads = {**_PAYLOADS, **_OPTIONAL_PAYLOADS}
            if source_version == 1 and "license_sha256" not in record:
                del payloads["LICENSE"]
            for name, key in payloads.items():
                if name in _OPTIONAL_PAYLOADS and key not in record and _entry_stat(code, name) is None:
                    continue
                content = _read_record(code, name, uid, MAX_RESOLVER_BYTES, private=True)
                allowed = {_text(record, key)}
                if transition and key in {"bootstrap_sha256", "agent_management_sha256", "soul_sha256"}:
                    allowed.update(_text(transition[side], key) for side in ("original", "target"))
                if hashlib.sha256(content).hexdigest() not in allowed:
                    raise BootstrapRefusal(f"installed file does not match its receipt: {name}")
    except FileNotFoundError as exc:
        raise BootstrapRefusal(f"{prefix} lacks an intact source installation; choose an unused prefix") from exc
    if inventory.get(prefix) != _identity(package) or prefix / "bin" not in inventory:
        raise BootstrapRefusal("source installation receipt does not match this prefix and launcher directory")
    for key, path in (("account_data_base", prefix), ("data_root", prefix / ".elnox"),
                      ("runtime_root", prefix / "runtime"), ("desktop_user_data", prefix / "desktop-state")):
        if _text(record, key) != str(path):
            raise BootstrapRefusal(f"source installation receipt has an unexpected {key}")
    if record.get("shared_auth_dir") is not None:
        raise BootstrapRefusal("source installation receipt redirects the shared auth directory")
    runtime = inventory.get(prefix / "runtime")
    if runtime is None:
        raise BootstrapRefusal("source installation receipt does not enroll the runtime directory")
    with _directory("runtime", uid, runtime, parent=package):
        pass
    return record, inventory


def _launchers(interpreter: str, code: Path) -> dict[str, bytes]:
    arguments = [interpreter, "-I", "-S", "-B", str(code / "elnox_bootstrap.py")]
    launchers = {
        name: f'#!/bin/sh\nexec {shlex.join([*arguments, surface, "--product-command", "--"])} "$@"\n'.encode()
        for name, surface in (("elnox", "cli"), ("elnox-acp", "acp"))
    }
    launchers["elnox-desktop"] = (
        "#!/bin/sh\n"
        "if [ \"$#\" -ne 0 ]; then echo 'elnox-desktop takes no arguments' >&2; exit 2; fi\n"
        f"exec {shlex.join([*arguments, 'desktop'])}\n"
    ).encode()
    return launchers


def _check_launchers(bin_fd: int, uid: int, launchers: dict[str, bytes], *, staged: bool) -> None:
    for name in os.listdir(bin_fd):
        expected = launchers.get(name)
        if (expected is None or _read_record(bin_fd, name, uid, len(expected), private=True) != expected
                or stat.S_IMODE(os.stat(name, dir_fd=bin_fd, follow_symlinks=False).st_mode) != 0o700):
            raise BootstrapRefusal(f"launcher directory contains an unexpected entry: {name}")
    if not staged and any(_entry_stat(bin_fd, name) is None for name in launchers):
        raise BootstrapRefusal("published launcher directory is incomplete")


def _admit_first_launch(interpreter: str, code: Path) -> None:
    result = subprocess.run(
        [interpreter, "-I", "-S", "-B", str(code / "elnox_bootstrap.py"), "cli", "--profile", "default"],
        cwd=code, env={}, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, timeout=15, check=False,
    )
    if result.returncode:
        raise BootstrapRefusal(f"installation admission failed: {result.stderr.strip()}")


def _finish_install(prefix: Path, package: int, uid: int, foreign: list[str]) -> str:
    record, inventory = _read_installation(prefix, package, uid)
    enrolled_foreign = record.get("foreign_roots")
    if not isinstance(enrolled_foreign, list) or any(not isinstance(item, str) for item in enrolled_foreign):
        raise BootstrapRefusal("source installation receipt has an invalid foreign-root inventory")
    _check_peer_boundaries(prefix, sorted(set(foreign + enrolled_foreign)))
    interpreter = _text(record, "launcher_interpreter")
    python = Path(interpreter)
    if not python.is_absolute() or python.resolve(strict=True) != python or not os.access(python, os.X_OK):
        raise BootstrapRefusal("the enrolled launcher interpreter is unavailable; use a fresh prefix")
    staged = _entry_stat(package, "bin") is None
    if not staged and _entry_stat(package, _STAGED_BIN) is not None:
        raise BootstrapRefusal("both staged and published launcher directories exist")
    bin_name = _STAGED_BIN if staged else "bin"
    code = prefix / "code"
    launchers = _launchers(interpreter, code)
    with _directory(bin_name, uid, inventory[prefix / "bin"], parent=package) as bin_fd:
        _check_launchers(bin_fd, uid, launchers, staged=staged)
        _check_path(prefix, package)
        outcome = provision_default_agents(code)
        _admit_first_launch(interpreter, code)
        _check_path(prefix, package)
        _check_path(prefix / bin_name, bin_fd)
        if staged:
            for name, content in launchers.items():
                if _entry_stat(bin_fd, name) is None:
                    _write_new(bin_fd, name, content, mode=0o700)
            _check_launchers(bin_fd, uid, launchers, staged=False)
            os.fsync(bin_fd)
            _publish(package, _STAGED_BIN, "bin")
    return outcome


def _validate_published_install(prefix, package, uid, foreign, record, inventory):
    peers = record.get("foreign_roots")
    if not isinstance(peers, list) or any(not isinstance(path, str) for path in peers):
        raise BootstrapRefusal("source installation receipt has an invalid foreign-root inventory")
    _check_peer_boundaries(prefix, sorted(set(foreign + peers)))
    _check_path(prefix, package)
    interpreter = _text(record, "launcher_interpreter")
    python = Path(interpreter)
    if not python.is_absolute() or python.resolve(strict=True) != python or not os.access(python, os.X_OK):
        raise BootstrapRefusal("the enrolled launcher interpreter is unavailable")
    with _directory("bin", uid, inventory[prefix / "bin"], parent=package) as bin_fd:
        _check_launchers(bin_fd, uid, _launchers(interpreter, prefix / "code"), staged=False)


def _migrate_roster(prefix: Path, package: int, uid: int, foreign: list[str]) -> str:
    from elnox_roster_migration import migrate

    def validate(record, inventory):
        _validate_published_install(prefix, package, uid, foreign, record, inventory)
    outcome = migrate(prefix, package, SOURCE, uid, _read_installation, validate)
    with _directory("code", uid, parent=package) as code:
        record = json.loads(_read_record(code, RECEIPT, uid, MAX_RECEIPT_BYTES, private=True))
    _admit_first_launch(_text(record, "launcher_interpreter"), prefix / "code")
    return outcome


def _desktop_enrollment_record(record, state, fd):
    return _json({"version": 1, "installation_id": record["installation_id"], "principal": record["principal"],
                  "path": str(state), "identity": list(_identity(fd))})


def _publish_desktop_state(package, uid, record, state):
    staging = ".elnox-desktop-stage-" + uuid4().hex
    os.mkdir(staging, mode=0o700, dir_fd=package)
    with _directory(staging, uid, parent=package) as fd:
        try:
            _write_new(fd, _DESKTOP_ENROLLMENT, _desktop_enrollment_record(record, state, fd))
            os.fsync(fd)
            _check_path(state.parent / staging, fd)
            _publish(package, staging, state.name)
        finally:
            remaining = _entry_stat(package, staging)
            if remaining is not None and _file_id(remaining) == _identity(fd):
                shutil.rmtree(staging, dir_fd=package)


def _enroll_desktop_state(prefix, package, uid, foreign):
    import fcntl

    fcntl.flock(package, fcntl.LOCK_EX)
    record, inventory = _read_installation(prefix, package, uid)
    _validate_published_install(prefix, package, uid, foreign, record, inventory)
    if record.get("agent_roster_version") != 2 or prefix / ".elnox" not in inventory:
        raise BootstrapRefusal("desktop enrollment requires a provisioned v2 elnox installation")
    with _directory(SOURCE, uid) as source:
        bootstrap = _read_record(source, "elnox_bootstrap.py", uid, MAX_RESOLVER_BYTES)
    if hashlib.sha256(bootstrap).hexdigest() != record["bootstrap_sha256"]:
        raise BootstrapRefusal("desktop enrollment requires an installation from this trusted source checkout")
    state = prefix / "desktop-state"
    enrolled = inventory.get(state)
    if enrolled is None:
        directories = {**record["directories"], str(state): [2**64 - 1, 2**64 - 1]}
        if len(_json({**record, "directories": directories})) > MAX_RECEIPT_BYTES:
            raise BootstrapRefusal("the installation receipt has no room to enroll desktop state")
    state_missing = _entry_stat(package, state.name) is None
    interpreter = _text(record, "launcher_interpreter")
    if enrolled is not None or state_missing:
        _admit_first_launch(interpreter, prefix / "code")
    if enrolled is None and state_missing:
        _publish_desktop_state(package, uid, record, state)
    with _directory(state.name, uid, enrolled, parent=package) as fd:
        if os.fstat(fd).st_mode & 0o077:
            raise BootstrapRefusal("desktop state must be private to the installation owner")
        if enrolled is not None:
            return "desktop-state-already-enrolled"
        # Complete a published transaction only while the directory still
        # contains its own inode-bound proof and no application data.
        if (os.listdir(fd) != [_DESKTOP_ENROLLMENT]
                or _read_record(fd, _DESKTOP_ENROLLMENT, uid, 4096, private=True)
                != _desktop_enrollment_record(record, state, fd)):
            raise BootstrapRefusal("existing desktop state has no verified enrollment transaction")
        _check_path(state, fd)
        _check_layout(prefix / "code", prefix / ".elnox", record, {**inventory, state: _identity(fd)})
        with _directory("code", uid, inventory[prefix / "code"], parent=package) as code:
            _enroll(code, record, state, _identity(fd))
    _admit_first_launch(interpreter, prefix / "code")
    return "desktop-state-enrolled"


def _enroll_mock_provider(prefix, package, uid, foreign, provider):
    import fcntl

    port, model = provider
    if (not re.fullmatch(r"[0-9]{1,5}", port) or not 1 <= int(port) <= 65535
            or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.:/-]{0,127}", model)):
        raise BootstrapRefusal("mock provider enrollment requires a loopback port and a valid model name")
    fcntl.flock(package, fcntl.LOCK_EX)
    record, inventory = _read_installation(prefix, package, uid)
    _validate_published_install(prefix, package, uid, foreign, record, inventory)
    if record.get("agent_roster_version") != 2 or prefix / ".elnox" not in inventory:
        raise BootstrapRefusal("mock provider enrollment requires a provisioned v2 elnox installation")

    session = {"provider_port": int(port), "model": model, "retained": True}
    with ExitStack() as stack:
        code = stack.enter_context(_directory("code", uid, inventory[prefix / "code"], parent=package))
        source = stack.enter_context(_directory(SOURCE, uid))
        runtime = stack.enter_context(_directory("session-runtime", uid, parent=code))
        stack.enter_context(_directory("dependencies", uid, parent=runtime))
        tui = stack.enter_context(_directory("tui", uid, parent=runtime))
        for name, key in (("elnox_bootstrap.py", "bootstrap_sha256"), ("elnox_gateway.py", "gateway_sha256"),
                          ("elnox_session.py", "worker_sha256")):
            payload = _read_record(code, name, uid, MAX_RESOLVER_BYTES, private=True)
            if payload != _read_record(source, name, uid, MAX_RESOLVER_BYTES):
                raise BootstrapRefusal(f"staged {name} differs from the trusted checkout")
            if key != "bootstrap_sha256":
                session[key] = hashlib.sha256(payload).hexdigest()
        session["tui_sha256"] = hashlib.sha256(_read_record(tui, "entry.mjs", uid, 16 * 1024 * 1024)).hexdigest()
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        node_fd = os.open("node", flags, dir_fd=runtime)
        with os.fdopen(node_fd, "rb") as node:
            digest = hashlib.file_digest(node, "sha256").hexdigest()
            node.seek(0)
            _verify_elf_probe_file(node, "Node runtime", uid, digest, executable=True)
        session["node_sha256"] = digest
        existing = record.get("disposable_session")
        if existing == session:
            return "mock-provider-already-enrolled"
        if existing is not None:
            raise BootstrapRefusal("installation already has a different mock runtime enrollment")
        _admit_first_launch(_text(record, "launcher_interpreter"), prefix / "code")
        _check_path(prefix, package)
        update_receipt(code, {**record, "disposable_session": session})
    return "mock-provider-enrolled"


def install(prefix: Path, foreign_roots: list[Path], *, migrate_roster=False, enroll_desktop_state=False,
            enroll_mock_provider=None) -> str:
    if sys.platform == "win32":
        if migrate_roster or enroll_desktop_state or enroll_mock_provider:
            raise BootstrapRefusal("Windows source setup supports only initial enrollment and verification")
        from scripts.install_elnox_windows import install_windows

        return install_windows(prefix, foreign_roots, SOURCE)
    if sys.platform not in {"linux", "darwin"}:
        raise BootstrapRefusal("the source installer requires Linux, macOS or Windows")
    if sys.platform == "darwin" and (migrate_roster or enroll_mock_provider):
        raise BootstrapRefusal("macOS source setup supports installation and desktop enrollment only")
    import fcntl

    uid = os.getuid()  # windows-footgun: ok — install has already selected Linux or macOS
    if uid == 0 or uid != os.geteuid() or os.getgid() != os.getegid():  # windows-footgun: ok — same POSIX install branch
        raise BootstrapRefusal("run the installer as the unprivileged installation owner")
    if (not prefix.is_absolute() or prefix.anchor != "/" or prefix == prefix.parent
            or prefix.resolve(strict=False) != prefix or not prefix.parent.is_dir()):
        raise BootstrapRefusal("choose an absolute, unredirected prefix under an existing owner-controlled directory")
    foreign = _read_only_peer_roots(uid, foreign_roots)
    with _directory(prefix.parent, uid) as parent:
        # Keep the full setup serialized. Provisioning locks the distinct
        # package directory while it publishes and enrolls the data root.
        fcntl.flock(parent, fcntl.LOCK_EX)
        _check_path(prefix.parent, parent)
        _check_peer_boundaries(prefix, foreign)
        if not (migrate_roster or enroll_desktop_state or enroll_mock_provider):
            _initialize(parent, prefix, uid, foreign)
        with _directory(prefix.name, uid, parent=parent) as package:
            if migrate_roster:
                return _migrate_roster(prefix, package, uid, foreign)
            if enroll_desktop_state:
                return _enroll_desktop_state(prefix, package, uid, foreign)
            if enroll_mock_provider:
                return _enroll_mock_provider(prefix, package, uid, foreign, enroll_mock_provider)
            return _finish_install(prefix, package, uid, foreign)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefix", type=Path, required=True, help="Unused or already installed absolute prefix")
    parser.add_argument("--foreign-root", type=Path, action="append", default=[], help="Known Hermes root to exclude")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--migrate-roster", action="store_true", help="Migrate an idle, enrolled Linux source prefix")
    mode.add_argument("--enroll-desktop-state", action="store_true", help="Enroll private state in an existing source prefix")
    mode.add_argument("--enroll-mock-provider", nargs=2, metavar=("PORT", "MODEL"),
                      help="Enroll an explicitly staged Linux test runtime and local mock provider")
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        parser.error("run scripts/install-elnox or use a trusted Python with -I -S -B")
    os.umask(0o077)
    try:
        result = install(args.prefix, args.foreign_root, migrate_roster=args.migrate_roster,
                         enroll_desktop_state=args.enroll_desktop_state, enroll_mock_provider=args.enroll_mock_provider)
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(f"elnox install refused: {exc}", file=sys.stderr)
        return 1
    target = args.prefix if sys.platform == "win32" else args.prefix / "bin/elnox"
    print(f"{target} ({result})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
