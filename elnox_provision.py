"""One-time default agent provisioning for the owned Linux package layout."""

from __future__ import annotations

from contextlib import ExitStack
from dataclasses import replace
import json
import os
from pathlib import Path
import shutil
import stat
import sys
from uuid import uuid4

from elnox_agents import initial_config
from elnox_bootstrap import (
    AGENT_ROSTER,
    BootstrapRefusal,
    HOME_AGENT,
    LEGACY_AGENT_ROSTER,
    MAX_RECEIPT_BYTES,
    RECEIPT,
    _entry_stat,
    _file_id,
    _open_probe_directory,
    _parse_installation,
    _read_record,
    _rename_exclusive,
    _refuse_pending_recovery,
    _text,
    _unique_record,
    specialist_soul,
)
from product_ownership import (
    InstallDescriptor,
    InstallIdentity,
    LaunchMode,
    OwnershipRefusal,
    Platform,
    Product,
    observe_directory,
    resolve_ownership,
)


_SEED_RECORD = ".elnox-default-agents.json"
_STAGE_RECORD = ".elnox-agents-staging.json"
_ROOT_NAME = ".elnox"
_STAGE_PREFIX = ".elnox-agents-stage-"


def _write_new(directory: int, name: str, content: bytes, mode: int = 0o600) -> None:
    fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode, dir_fd=directory)
    with os.fdopen(fd, "wb") as stream:
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())


def _json(value: dict) -> bytes:
    return (json.dumps(value, indent=2) + "\n").encode()


def _seed_record(root: Path, owner: dict, inode: tuple[int, int], *, version=2) -> dict:
    return {
        "version": version,
        "product": "elnox",
        "installation_id": _text(owner, "installation_id"),
        "principal": _text(owner, "principal"),
        "data_root": str(root),
        "data_identity": list(inode),
        "defaults": [row[0] for row in AGENT_ROSTER] if version == 2 else list(LEGACY_AGENT_ROSTER),
    }


def _matches_seed(directory: int, uid: int, root: Path, owner: dict, *, stage_name: str | None = None) -> bool:
    filename = _SEED_RECORD
    if stage_name is not None:
        filename = _STAGE_RECORD
    try:
        actual = json.loads(_read_record(directory, filename, uid, 4096),
                            object_pairs_hook=_unique_record)
    except FileNotFoundError:
        return False
    if not isinstance(actual, dict) or type(actual.get("version")) is not int or actual["version"] not in (1, 2):
        raise BootstrapRefusal("default agent record has an invalid version")
    expected = _seed_record(root, owner, _file_id(os.fstat(directory)), version=actual["version"])
    if stage_name is not None:
        expected["stage_name"] = stage_name
    elif actual["version"] == 2:
        profiles = _open_probe_directory("profiles", uid, parent=directory)
        try:
            home = _open_probe_directory(HOME_AGENT, uid, parent=profiles)
            try:
                expected["home_identity"] = list(_file_id(os.fstat(home)))
            finally:
                os.close(home)
        finally:
            os.close(profiles)
    if actual != expected:
        raise BootstrapRefusal("default agent record does not match this installation and directory")
    return True


def seed_agent_files(agent, display, role, home_soul):
    config = initial_config()
    if agent == "scout":
        config["elnox"] = {"research_modes": {"quick": {}, "deep": {}}}
    return {
        "config.yaml": _json(config),
        "profile.yaml": _json({"display_name": display, "description": role}),
        ".env": b"",
        "SOUL.md": home_soul if agent == HOME_AGENT else specialist_soul(display, role),
    }


def _stage_agents(stage: int, code: int, uid: int) -> list[int]:
    # Preserve the inherited named-profile layout and metadata format. An
    # intentionally empty env and tool selection create no grants or aliases.
    os.mkdir("profiles", mode=0o700, dir_fd=stage)
    home_soul = _read_record(code, "SOUL.md", uid, 65536)
    with ExitStack() as stack:
        profiles = _open_probe_directory("profiles", uid, parent=stage)
        stack.callback(os.close, profiles)
        for agent, display, role in AGENT_ROSTER:
            os.mkdir(agent, mode=0o700, dir_fd=profiles)
            with ExitStack() as profile_stack:
                profile = _open_probe_directory(agent, uid, parent=profiles)
                profile_stack.callback(os.close, profile)
                for name, content in seed_agent_files(agent, display, role, home_soul).items():
                    _write_new(profile, name, content)
                os.fsync(profile)
        os.fsync(profiles)
        return list(_file_id(os.stat(HOME_AGENT, dir_fd=profiles, follow_symlinks=False)))


def _publish(parent: int, stage_name: str, destination: str = _ROOT_NAME) -> None:
    try:
        _rename_exclusive(parent, stage_name, destination)
    except FileExistsError as exc:
        label = "data root" if destination == _ROOT_NAME else destination
        raise BootstrapRefusal(f"{label} appeared during provisioning") from exc
    os.fsync(parent)


def _enroll(code: int, record: dict, root: Path, identity: tuple[int, int]) -> None:
    # Publishing the root precedes receipt enrollment. A retry can finalize
    # that gap only with the matching staging record in the published root.
    directories = dict(record["directories"])
    directories[str(root)] = list(identity)
    update_receipt(code, {**record, "directories": directories})


def update_receipt(code: int, receipt: dict) -> None:
    content = _json(receipt)
    if len(content) > MAX_RECEIPT_BYTES:
        raise BootstrapRefusal("the installation receipt is too large")
    temp = f".elnox-install-{uuid4().hex}.tmp"
    try:
        _write_new(code, temp, content)
        os.replace(temp, RECEIPT, src_dir_fd=code, dst_dir_fd=code)
    finally:
        if _entry_stat(code, temp) is not None:
            os.unlink(temp, dir_fd=code)
    os.fsync(code)


def _check_layout(code: Path, root: Path, record: dict, identities: dict) -> None:
    principal = _text(record, "principal")
    identity = InstallIdentity(Product.ELNOX, _text(record, "installation_id"), principal)
    if record.get("account_data_base") != str(code.parent) or record.get("data_root", str(root)) != str(root):
        raise BootstrapRefusal("agent provisioning requires the package's canonical sibling data root")
    descriptor = InstallDescriptor(
        identity, Platform(sys.platform), str(code.parent), str(code), _text(record, "runtime_root"),
        record.get("desktop_user_data"), str(root), record.get("shared_auth_dir"),
    )
    foreign = record.get("foreign_roots")
    if not isinstance(foreign, list) or any(not isinstance(path, str) for path in foreign):
        raise BootstrapRefusal("installation receipt requires a foreign root inventory")

    def observe(path):
        evidence = observe_directory(path)
        canonical = Path(evidence.canonical)
        if path in {code, root} and canonical != path:
            raise BootstrapRefusal("package directory is redirected")
        if canonical not in identities:
            return evidence
        if identities[canonical] != evidence.file_id:
            raise BootstrapRefusal("package directory identity changed")
        fd = _open_probe_directory(canonical, os.getuid(), evidence.file_id)
        os.close(fd)
        return replace(evidence, owner=identity)

    try:
        resolve_ownership(descriptor, principal=principal, mode=LaunchMode.INTERACTIVE,
                          observe=observe, foreign_roots=tuple(foreign), explicit_profile="default")
    except OwnershipRefusal as exc:
        raise BootstrapRefusal(str(exc)) from exc


def _discard_stages(parent: int, uid: int, root: Path, record: dict) -> None:
    for name in os.listdir(parent):
        if not name.startswith(_STAGE_PREFIX):
            continue
        info = _entry_stat(parent, name)
        if info is None or not stat.S_ISDIR(info.st_mode) or info.st_uid != uid or info.st_mode & 0o077:
            continue
        fd = _open_probe_directory(name, uid, _file_id(info), parent=parent)
        try:
            try:
                owned = (_matches_seed(fd, uid, root, record, stage_name=name)
                         or _matches_seed(fd, uid, root, record))
            except (BootstrapRefusal, ValueError):
                continue
            if owned and _file_id(os.stat(name, dir_fd=parent, follow_symlinks=False)) == _file_id(info):
                shutil.rmtree(name, dir_fd=parent)
        finally:
            os.close(fd)


def provision_default_agents(code: Path) -> str:
    """Seed a fresh POSIX package or resume its enrollment, preserving enrolled roots.

    The caller supplies the trusted package code directory after writing its
    install receipt. Call during setup, before exposing the product launcher.
    """
    if sys.platform not in {"linux", "darwin"}:
        raise BootstrapRefusal("default agent provisioning requires a supported POSIX package layout")
    import fcntl

    uid = os.getuid()
    if (uid != os.geteuid() or os.getgid() != os.getegid() or not code.is_absolute()
            or code.resolve(strict=True) != code):
        raise BootstrapRefusal("default agent provisioning requires a canonical, non-elevated installation")
    root = code.parent / _ROOT_NAME
    with ExitStack() as stack:
        parent = _open_probe_directory(code.parent, uid)
        stack.callback(os.close, parent)
        fcntl.flock(parent, fcntl.LOCK_EX)
        code_fd = _open_probe_directory(code.name, uid, parent=parent)
        stack.callback(os.close, code_fd)
        raw = _read_record(code_fd, RECEIPT, uid, MAX_RECEIPT_BYTES)
        record, identities = _parse_installation(raw, code, f"uid:{uid}", _file_id(os.fstat(code_fd)))
        _refuse_pending_recovery(code_fd, uid)
        enrolled = identities.get(root)
        data_info = _entry_stat(parent, _ROOT_NAME)
        if data_info is not None:
            if not stat.S_ISDIR(data_info.st_mode):
                raise BootstrapRefusal("data root must be an unredirected directory")
            data_fd = _open_probe_directory(_ROOT_NAME, uid, enrolled or _file_id(data_info), parent=parent)
            stack.callback(os.close, data_fd)
            inode = _file_id(os.fstat(data_fd))
            seeded = _matches_seed(data_fd, uid, root, record)
            if enrolled is None and not seeded:
                raise BootstrapRefusal("existing data root has no verified installation owner")
            _check_layout(code, root, record, {**identities, root: inode})
            if enrolled is None:
                _enroll(code_fd, record, root, inode)
                return "recovered"
            return "already-provisioned" if seeded else "existing-installation"
        if enrolled is not None:
            raise BootstrapRefusal("enrolled data root is missing")
        _check_layout(code, root, record, identities)
        _discard_stages(parent, uid, root, record)
        name = _STAGE_PREFIX + uuid4().hex
        os.mkdir(name, mode=0o700, dir_fd=parent)
        stage = _open_probe_directory(name, uid, parent=parent)
        stack.callback(os.close, stage)
        inode = _file_id(os.fstat(stage))
        try:
            seed = _seed_record(root, record, inode)
            _write_new(stage, _STAGE_RECORD, _json({**seed, "stage_name": name}))
            os.fsync(stage)
            home_id = _stage_agents(stage, code_fd, uid)
            _write_new(stage, _SEED_RECORD, _json({**seed, "home_identity": home_id}))
            os.unlink(_STAGE_RECORD, dir_fd=stage)
            os.fsync(stage)
            if _file_id(os.stat(name, dir_fd=parent, follow_symlinks=False)) != inode:
                raise BootstrapRefusal("staging directory changed before publication")
            _publish(parent, name)
            _enroll(code_fd, record, root, inode)
        finally:
            remaining = _entry_stat(parent, name)
            if remaining is not None and _file_id(remaining) == inode:
                shutil.rmtree(name, dir_fd=parent)
    return "provisioned"
