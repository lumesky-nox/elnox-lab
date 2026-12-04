"""Offline migration of the enrolled Linux source installation's agent roster."""

from contextlib import ExitStack
import fcntl
import hashlib
import json
import os
from pathlib import Path
from uuid import UUID, uuid4

from elnox_agents import DISABLED, SERVICE_STATE
from elnox_bootstrap import (
    AGENT_ROSTER,
    HOME_AGENT,
    MAX_RECEIPT_BYTES,
    MAX_RESOLVER_BYTES,
    RECEIPT,
    BootstrapRefusal,
    _entry_stat,
    _file_id,
    _open_probe_directory,
    _read_record,
    _rename_exclusive,
    _unique_record,
    specialist_soul,
)
from elnox_provision import _SEED_RECORD, _check_layout, _json, _seed_record, _write_new


# Earlier launchers already check this exact recovery boundary before using
# the owned code. This module never invokes the inherited archive updater.
GATE = ".hermes-update-zip-swap"
_KIND = "elnox source roster migration v2"
_PAYLOADS = {"elnox_bootstrap.py": "bootstrap_sha256", "elnox_agents.py": "agent_management_sha256",
             "SOUL.md": "soul_sha256"}
_LEGACY_METADATA = {
    "morphy": (HOME_AGENT, "Main assistant"),
    "scout": ("scout", "Research assistant"),
    "forge": ("echo", "Coding assistant"),
    "echo": ("null", "Secondary assistant for high-reasoning work"),
}
_NEW_METADATA = {name: _json({"display_name": display, "description": role}) for name, display, role in AGENT_ROSTER}
_ARCHIVED_DISABLED = ".elnox-legacy-home-disabled"


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _read(fd, name, uid, limit=MAX_RECEIPT_BYTES):
    try:
        return _read_record(fd, name, uid, limit, private=True)
    except FileNotFoundError:
        return None


def _directory(stack, name, parent, uid, expected=None):
    fd = _open_probe_directory(name, uid, expected, parent=parent)
    stack.callback(os.close, fd)
    return fd


def _identity(fd):
    return list(_file_id(os.fstat(fd)))


def _exclusive(fd, label):
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError as exc:
        raise BootstrapRefusal(f"{label} is in use. Close elnox and retry roster migration") from exc


def _require_idle(uid, code):
    # A v1 agent editor can wait for stdin before taking a directory lock.
    # Existing bootstrap processes must exit before the marker is removed.
    launcher = os.fsencode(code / "elnox_bootstrap.py")
    for process in Path("/proc").iterdir():
        if not process.name.isdecimal():
            continue
        try:
            if process.stat().st_uid == uid and launcher in (process / "cmdline").read_bytes().split(b"\0"):
                raise BootstrapRefusal("an elnox launcher is still active. Close it and retry roster migration")
        except (FileNotFoundError, ProcessLookupError):
            continue


def _require_no_gateway(fd):
    if any(_entry_stat(fd, name) is not None for name in SERVICE_STATE):
        raise BootstrapRefusal("a profile has unverified gateway state. Resolve it before roster migration")


def _replace(fd, name, data, current, uid, token, *, limit=MAX_RECEIPT_BYTES):
    if current == data:
        return
    temp = f".elnox-roster-{token}-{name}.tmp"
    # Resume a write interrupted before publication. This per-transaction
    # pathname was reserved by the verified record and created with O_EXCL.
    if _read(fd, temp, uid, limit) is not None:
        os.unlink(temp, dir_fd=fd)
    _write_new(fd, temp, data)
    if _read(fd, name, uid, limit) != current:
        raise BootstrapRefusal(f"{name} changed during roster migration")
    if current is None:
        _rename_exclusive(fd, temp, name)
    else:
        os.replace(temp, name, src_dir_fd=fd, dst_dir_fd=fd)
    os.fsync(fd)


def _read_gate(code, uid):
    raw = _read(code, GATE, uid, 4 * MAX_RECEIPT_BYTES)
    if raw is None:
        return None
    gate = json.loads(raw, object_pairs_hook=_unique_record)
    if (not isinstance(gate, dict) or gate.get("kind") != _KIND
            or any(not isinstance(gate.get(side), dict) for side in ("original", "target"))):
        raise BootstrapRefusal("an unrelated archive recovery blocks roster migration")
    return gate


def _scope(package, prefix, uid, inventory, stack):
    root_path = prefix / ".elnox"
    if root_path not in inventory:
        raise BootstrapRefusal("roster migration requires an enrolled elnox data root")
    root = _directory(stack, ".elnox", package, uid, inventory[root_path])
    _exclusive(root, "the elnox data root")
    _require_no_gateway(root)
    profiles = _directory(stack, "profiles", root, uid)
    return root, profiles


def _old_metadata(old):
    return _json({"display_name": old.upper(), "description": _LEGACY_METADATA[old][1]})


def _plan(profiles, uid, token, stock_soul):
    moves = {}
    for old, (new, _) in _LEGACY_METADATA.items():
        if _entry_stat(profiles, old) is None:
            continue
        with ExitStack() as stack:
            fd = _directory(stack, old, profiles, uid)
            if _read(fd, "profile.yaml", uid, MAX_RESOLVER_BYTES) != _old_metadata(old):
                raise BootstrapRefusal(f"legacy profile {old!r} has ambiguous seed metadata. Preserve it and review its identity")
            soul = _read(fd, "SOUL.md", uid, MAX_RESOLVER_BYTES) if old == "morphy" else None
            if old == "morphy" and _entry_stat(fd, _ARCHIVED_DISABLED) is not None:
                raise BootstrapRefusal("the legacy home disable archive name is occupied")
            moves[old] = {"identity": _identity(fd), "stock_soul": old == "morphy" and soul == stock_soul}
    if "morphy" not in moves:
        raise BootstrapRefusal("legacy home profile 'morphy' is missing. Review its replacement before roster migration")
    # A preexisting destination only belongs to this plan when it is itself
    # a verified source, as with old echo before forge becomes new echo.
    for name in set(_NEW_METADATA) - moves.keys():
        if _entry_stat(profiles, name) is not None:
            raise BootstrapRefusal(f"roster migration destination {name!r} already exists")
    for name in moves:
        if _entry_stat(profiles, _stage(token, name)) is not None:
            raise BootstrapRefusal("a roster migration staging name is occupied")
    return moves


def _stage(token, old):
    return f".elnox-roster-{token}-{old}"


def _check_plan(gate, root, profiles):
    token, moves = gate.get("token"), gate.get("moves")
    if (not isinstance(token, str) or UUID(token).hex != token or not isinstance(moves, dict)
            or "morphy" not in moves or not moves.keys() <= _LEGACY_METADATA.keys()
            or gate.get("root") != _identity(root) or gate.get("profiles") != _identity(profiles)):
        raise BootstrapRefusal("roster migration record does not match the enrolled directories")
    for row in moves.values():
        identity = row.get("identity") if isinstance(row, dict) else None
        if (not isinstance(identity, list) or len(identity) != 2
                or any(type(value) is not int or value < 0 for value in identity) or not identity[1]
                or type(row.get("stock_soul")) is not bool):
            raise BootstrapRefusal("roster migration record has an invalid profile identity")
    if len({tuple(row["identity"]) for row in moves.values()}) != len(moves):
        raise BootstrapRefusal("roster migration record repeats a profile identity")


def _locate(gate, profiles, uid, stack):
    token, moves = gate["token"], gate["moves"]
    allowed = {old: {old, _stage(token, old), _LEGACY_METADATA[old][0]} for old in moves}
    expected = {tuple(row["identity"]): old for old, row in moves.items()}
    found = {}
    for name in sorted(set.union(*allowed.values()) | set(_NEW_METADATA)):
        info = _entry_stat(profiles, name)
        if info is None:
            continue
        identity = _file_id(info)
        old = expected.get(identity)
        if old is None or old in found or name not in allowed[old]:
            raise BootstrapRefusal(f"unexpected profile at roster migration path {name!r}")
        fd = _directory(stack, name, profiles, uid, identity)
        _exclusive(fd, f"agent {name!r}")
        _require_no_gateway(fd)
        found[old] = (name, fd)
    if found.keys() != moves.keys():
        raise BootstrapRefusal("a roster migration source moved outside its verified paths")
    return found


def _old_home_soul(new_soul):
    return new_soul.replace(b"Fenko, the permanent home assistant in elnox",
                            b"MORPHY, the default home assistant in elnox", 1)


def _update_profile(fd, old, new, gate, payload, uid):
    token = gate["token"]
    current = _read(fd, "profile.yaml", uid, MAX_RESOLVER_BYTES)
    if current not in (_old_metadata(old), _NEW_METADATA[new]):
        raise BootstrapRefusal(f"profile metadata changed during migration of {old!r}")
    _replace(fd, "profile.yaml", _NEW_METADATA[new], current, uid, token, limit=MAX_RESOLVER_BYTES)
    if new == HOME_AGENT and gate["moves"][old]["stock_soul"]:
        current_soul = _read(fd, "SOUL.md", uid, MAX_RESOLVER_BYTES)
        if current_soul == _old_home_soul(payload["SOUL.md"]):
            _replace(fd, "SOUL.md", payload["SOUL.md"], current_soul, uid, token, limit=MAX_RESOLVER_BYTES)
    if new != HOME_AGENT and _entry_stat(fd, "SOUL.md") is None:
        _, display, role = next(row for row in AGENT_ROSTER if row[0] == new)
        _replace(fd, "SOUL.md", specialist_soul(display, role), None, uid, token)
    if new == HOME_AGENT and _read(fd, DISABLED, uid, 0) is not None:
        _rename_exclusive(fd, DISABLED, _ARCHIVED_DISABLED)
        os.fsync(fd)


def _move_profiles(gate, profiles, found, payload, uid):
    token = gate["token"]
    for old, (located, _) in found.items():
        new = _LEGACY_METADATA[old][0]
        if old != new and located == old:
            _rename_exclusive(profiles, old, _stage(token, old))
            os.fsync(profiles)
    for old, (_, fd) in found.items():
        new = _LEGACY_METADATA[old][0]
        staged = _stage(token, old)
        if old != new and _entry_stat(profiles, staged) is not None:
            if list(_file_id(_entry_stat(profiles, staged))) != _identity(fd):
                raise BootstrapRefusal(f"staged profile changed during migration of {old!r}")
            _rename_exclusive(profiles, staged, new)
            os.fsync(profiles)
        info = _entry_stat(profiles, new)
        if info is None or list(_file_id(info)) != _identity(fd):
            raise BootstrapRefusal(f"published profile changed during migration of {old!r}")
        _update_profile(fd, old, new, gate, payload, uid)


def _transition(code, source, uid, record, gate):
    payload = {name: _read_record(source, name, uid, MAX_RESOLVER_BYTES) for name in _PAYLOADS}
    digests = {key: _sha(payload[name]) for name, key in _PAYLOADS.items()}
    original = record if gate is None else gate.get("original")
    if not isinstance(original, dict) or any(not isinstance(original.get(key), str) for key in digests):
        raise BootstrapRefusal("roster migration requires a complete source installation receipt")
    desired = {**original, **digests, "agent_roster_version": 2}
    if record not in (original, desired) or (gate is not None and gate.get("target") != digests):
        raise BootstrapRefusal("resume roster migration with the same trusted checkout")
    if len(_json(desired)) > MAX_RECEIPT_BYTES:
        raise BootstrapRefusal("roster migration receipt exceeds the installation size limit")
    for name, key in _PAYLOADS.items():
        current = _read_record(code, name, uid, MAX_RESOLVER_BYTES, private=True)
        allowed = {original[key], desired[key]} if gate is not None else {original[key]}
        if _sha(current) not in allowed:
            raise BootstrapRefusal(f"installed file does not match its migration receipt: {name}")
    return payload, desired


def _publish_receipt(code, uid, record, desired, token):
    raw = _read_record(code, RECEIPT, uid, MAX_RECEIPT_BYTES, private=True)
    if json.loads(raw, object_pairs_hook=_unique_record) != record:
        raise BootstrapRefusal("the installation receipt changed during roster migration")
    if record != desired:
        _replace(code, RECEIPT, _json(desired), raw, uid, token)


def migrate(prefix, package, source_path, uid, read_installation, validate_installation):
    """Move profile directory entries in place and repin the three changed payloads."""
    with ExitStack() as stack:
        _exclusive(package, "the elnox installation")
        code = _directory(stack, "code", package, uid)
        if _entry_stat(code, ".git") is not None:
            raise BootstrapRefusal("roster migration requires a managed source prefix")
        source = _open_probe_directory(source_path, uid)
        stack.callback(os.close, source)
        gate = _read_gate(code, uid)
        record, inventory = read_installation(prefix, package, uid, transition=gate)
        validate_installation(record, inventory)
        if record.get("gateway_profile") is not None:
            raise BootstrapRefusal("an enrolled standalone gateway profile needs independent ownership review")
        _check_layout(prefix / "code", prefix / ".elnox", record, inventory)
        root, profiles = _scope(package, prefix, uid, inventory, stack)
        payload, desired = _transition(code, source, uid, record, gate)
        seed = _read(root, _SEED_RECORD, uid)
        legacy = _seed_record(prefix / ".elnox", record, tuple(_identity(root)), version=1)
        if gate is None:
            if seed != _json(legacy):
                return _already_migrated(seed, legacy, profiles, record, desired, uid)
            stock = _read(code, "SOUL.md", uid, MAX_RESOLVER_BYTES)
            token = uuid4().hex
            gate = {"kind": _KIND, "token": token, "original": record,
                    "target": {key: desired[key] for key in _PAYLOADS.values()},
                    "root": _identity(root), "profiles": _identity(profiles),
                    "moves": _plan(profiles, uid, token, stock)}
            _require_idle(uid, prefix / "code")
        _check_plan(gate, root, profiles)
        found = _locate(gate, profiles, uid, stack)
        new_seed = {**_seed_record(prefix / ".elnox", record, tuple(_identity(root))),
                    "home_identity": _identity(found["morphy"][1])}
        if seed not in (_json(legacy), _json(new_seed)):
            raise BootstrapRefusal("the roster seed record changed during migration")
        if _entry_stat(code, GATE) is None:
            with_gate = _json(gate)
            _replace(code, GATE, with_gate, None, uid, gate["token"], limit=4 * MAX_RECEIPT_BYTES)
        _require_idle(uid, prefix / "code")
        _move_profiles(gate, profiles, found, payload, uid)
        _replace(root, _SEED_RECORD, _json(new_seed), seed, uid, gate["token"])
        for name, content in payload.items():
            current = _read_record(code, name, uid, MAX_RESOLVER_BYTES, private=True)
            if _sha(current) not in (gate["original"][_PAYLOADS[name]], desired[_PAYLOADS[name]]):
                raise BootstrapRefusal(f"installed file changed during migration: {name}")
            _replace(code, name, content, current, uid, gate["token"], limit=MAX_RESOLVER_BYTES)
        _publish_receipt(code, uid, record, desired, gate["token"])
        if _read_gate(code, uid) != gate:
            raise BootstrapRefusal("roster migration gate changed before completion")
        os.unlink(GATE, dir_fd=code)
        os.fsync(code)
    return "roster-migrated"


def _already_migrated(seed, legacy, profiles, record, desired, uid):
    with ExitStack() as stack:
        home = _directory(stack, HOME_AGENT, profiles, uid)
        current = {**legacy, "version": 2, "defaults": list(_NEW_METADATA), "home_identity": _identity(home)}
    if record != desired or seed != _json(current):
        raise BootstrapRefusal("expected a legacy seed or an installation already migrated by this checkout")
    return "roster-already-current"
