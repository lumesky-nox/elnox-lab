"""Publish an unelevated Windows source installation's ownership state."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import shutil
from uuid import uuid4

from elnox_bootstrap import (
    AGENT_ROSTER,
    BootstrapRefusal,
    HOME_AGENT,
    MAX_RECEIPT_BYTES,
    MAX_RESOLVER_BYTES,
    RECEIPT,
    WINDOWS_DESKTOP_LOCK,
    WindowsReceipt,
    _admit,
    _load_windows_installation,
)
from elnox_provision import _json, _seed_record, seed_agent_files
from product_ownership import Platform, _absolute, observe_directory


_PAYLOADS = {"elnox_bootstrap.py": "bootstrap_sha256", "product_ownership.py": "resolver_sha256",
             "SOUL.md": "soul_sha256", "LICENSE": "license_sha256"}
_DESKTOP_LAUNCHER = {"elnox_windows_desktop.py": "windows_desktop_launcher_sha256",
                     "elnox_windows_gateway.py": "windows_gateway_transport_sha256",
                     "elnox_windows_store.py": "windows_session_store_sha256"}
_STAGE_PREFIX = ".elnox-windows-stage-"
_DIRECTORIES = ("code", "elnox", "runtime", "desktop-state")


def _windows_path(path: Path, label: str) -> Path:
    return Path(_absolute(str(path), Platform.WINDOWS, label))


def _peer_roots(paths: list[Path]) -> list[str]:
    home = Path.home()
    roaming = Path(os.environ.get("APPDATA") or home / "AppData/Roaming")
    local = Path(os.environ.get("LOCALAPPDATA") or home / "AppData/Local")
    peers = [*paths, home / ".hermes", local / "hermes"]
    peers.extend(roaming / name for name in ("Hermes", "Hermes Agent", "Hermes Light", "HermesBundled", "HermesLight"))
    for key in ("HERMES_HOME", "HERMES_INSTALL_DIR", "HERMES_RUNTIME_DIR", "HERMES_GATEWAY_LOCK_DIR",
                "HERMES_DESKTOP_USER_DATA_DIR", "HERMES_SHARED_AUTH_DIR"):
        if os.environ.get(key):
            peers.append(Path(os.environ[key]))
    return [str(path) for path in sorted({_windows_path(path, "foreign root") for path in peers})]


def _check_prefix(windows, prefix, source, peers):
    for location in (*peers, str(source)):
        candidate = Path(location)
        windows.check_components(candidate)
        canonical = Path(observe_directory(candidate).canonical)
        if prefix.is_relative_to(canonical) or canonical.is_relative_to(prefix):
            raise BootstrapRefusal(f"installation prefix overlaps a foreign root: {canonical}")
    for ancestor in (prefix, *prefix.parents):
        if ancestor.name.casefold() == ".hermes" or (ancestor / "hermes_bootstrap.py").is_file():
            raise BootstrapRefusal(f"installation prefix is within a Hermes root: {ancestor}")
        if ancestor != prefix and (ancestor / "code" / RECEIPT).is_file():
            raise BootstrapRefusal(f"installation prefix is within an existing elnox installation: {ancestor}")


def _write(path, content, windows, limit=MAX_RESOLVER_BYTES):
    if len(content) > limit:
        raise BootstrapRefusal(f"{path.name} exceeds its size limit")
    with path.open("xb") as stream:
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())
    if windows.read_record(path, limit) != content:
        raise BootstrapRefusal(f"staged file changed during installation: {path.name}")


def _directory_id(windows, path):
    with windows.checked(path, directory=True) as (_, identity):
        return identity


def _lease_id(windows, runtime):
    with windows.checked(runtime / WINDOWS_DESKTOP_LOCK, directory=False) as (_, identity):
        return list(identity)


def _stage(windows, source, staging, prefix, peers, staged_id):
    code, data, runtime, desktop = (staging / name for name in _DIRECTORIES)
    directory_ids = {str(prefix): staged_id}
    for location in (code, data, runtime, desktop):
        location.mkdir(mode=0o700)
        directory_ids[str(prefix / location.name)] = _directory_id(windows, location)
    _write(runtime / WINDOWS_DESKTOP_LOCK, b"", windows, 0)

    digests = {}
    for name, key in (_PAYLOADS | _DESKTOP_LAUNCHER).items():
        with (source / name).open("rb") as stream:
            payload = stream.read(MAX_RESOLVER_BYTES + 1)
        _write(code / name, payload, windows)
        digests[key] = hashlib.sha256(payload).hexdigest()

    record = {
        "version": 1, "source_install_version": 2, "windows_install_version": 1, "agent_roster_version": 2,
        "product": "elnox", "principal": windows.principal, "installation_id": uuid4().hex,
        "account_data_base": str(prefix), "code_root": str(prefix / code.name),
        "data_root": str(prefix / data.name), "runtime_root": str(prefix / runtime.name),
        "desktop_user_data": str(prefix / desktop.name), "gateway_profile": HOME_AGENT,
        "directories": directory_ids, "foreign_roots": peers,
        "desktop_lease_identity": _lease_id(windows, runtime), **digests,
    }
    profiles = data / "profiles"
    profiles.mkdir(mode=0o700)
    _directory_id(windows, profiles)
    soul = windows.read_record(code / "SOUL.md", 65536)
    for agent, display, role in AGENT_ROSTER:
        profile = profiles / agent
        profile.mkdir(mode=0o700)
        _directory_id(windows, profile)
        for name, content in seed_agent_files(agent, display, role, soul).items():
            _write(profile / name, content, windows)
    data_root = prefix / data.name
    seed = _seed_record(data_root, record, directory_ids[str(data_root)])
    seed["home_identity"] = list(_directory_id(windows, profiles / HOME_AGENT))
    _write(data / ".elnox-default-agents.json", _json(seed), windows, MAX_RECEIPT_BYTES)
    _write(code / RECEIPT, _json(record), windows, MAX_RECEIPT_BYTES)


def _verify(windows, prefix, source, peers):
    code = prefix / "code"
    record, inventory, _ = _load_windows_installation(code, windows, windows.principal)
    if (type(record.get("windows_install_version")) is not int or record["windows_install_version"] != 1
            or record.get("agent_roster_version") != 2 or record.get("gateway_profile") != HOME_AGENT
            or inventory.get(prefix) != _directory_id(windows, prefix)
            or record.get("account_data_base") != str(prefix)
            or record.get("shared_auth_dir") is not None):
        raise BootstrapRefusal("existing prefix lacks an intact elnox Windows source installation")
    for field, name in (("code_root", "code"), ("data_root", "elnox"), ("runtime_root", "runtime"),
                        ("desktop_user_data", "desktop-state")):
        location = prefix / name
        if record.get(field) != str(location) or inventory.get(location) != _directory_id(windows, location):
            raise BootstrapRefusal(f"enrolled Windows directory changed: {name}")
    if "desktop_lease_identity" in record and record["desktop_lease_identity"] != _lease_id(windows, prefix / "runtime"):
        raise BootstrapRefusal("enrolled Windows desktop lease file changed")
    recorded_roots = record.get("foreign_roots")
    if not isinstance(recorded_roots, list) or any(not isinstance(item, str) for item in recorded_roots):
        raise BootstrapRefusal("installation receipt requires a foreign root inventory")
    _check_prefix(windows, prefix, source, [*peers, *recorded_roots])
    launchers = {path: key for path, key in _DESKTOP_LAUNCHER.items() if key in record}
    for name, digest_key in (_PAYLOADS | launchers).items():
        if hashlib.sha256(windows.read_record(code / name, MAX_RESOLVER_BYTES)).hexdigest() != record.get(digest_key):
            raise BootstrapRefusal(f"installed file does not match its receipt: {name}")
    _admit(code, "desktop", None)


def install_windows(prefix: Path, foreign_roots: list[Path], source: Path) -> str:
    """Publish one complete NTFS prefix without replacing an existing target."""
    prefix = _windows_path(prefix, "installation prefix")
    if prefix.name.casefold().startswith(_STAGE_PREFIX):
        raise BootstrapRefusal("choose an installation prefix outside the staging namespace")
    windows = WindowsReceipt()
    peers = _peer_roots(foreign_roots)
    with windows.checked(prefix.parent, directory=True):
        _check_prefix(windows, prefix, source, peers)
        if os.path.lexists(prefix):
            _verify(windows, prefix, source, peers)
            return "windows-installation-verified"

        stage = prefix.with_name(_STAGE_PREFIX + uuid4().hex)
        stage.mkdir(mode=0o700)
        staged_id = _directory_id(windows, stage)
        try:
            _stage(windows, source, stage, prefix, peers, staged_id)
            if _directory_id(windows, stage) != staged_id:
                raise BootstrapRefusal("Windows staging directory changed before publication")
            # Windows rename refuses an existing destination. A killed setup
            # leaves its uniquely named stage and no partial public prefix.
            stage.rename(prefix)
            _verify(windows, prefix, source, peers)
        finally:
            if os.path.lexists(stage) and _directory_id(windows, stage) == staged_id:
                shutil.rmtree(stage)
    return "windows-installation-published"
