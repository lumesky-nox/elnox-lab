"""Read-only upgrade planning for receipt-bound elnox source installations."""

from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import sys

from . import source
from .staging import private_stage


@dataclass(frozen=True)
class InstalledSource:
    installation_id: str
    file_digests: dict[str, str]
    receipt_digest: str
    foreign_roots: tuple[str, ...]


def _windows_source(prefix: Path) -> InstalledSource:
    from elnox_bootstrap import MAX_RECEIPT_BYTES, MAX_RESOLVER_BYTES, RECEIPT, WindowsReceipt, _load_windows_installation
    from scripts.install_elnox_windows import _DESKTOP_LAUNCHER, _PAYLOADS, _lease_id

    windows = WindowsReceipt()
    code = prefix / "code"
    record, inventory, _ = _load_windows_installation(code, windows, windows.principal)
    if record.get("windows_install_version") != 1 or record.get("account_data_base") != str(prefix):
        raise source.DistributionRefusal("unsupported or redirected Windows source receipt")
    for name in ("", "code", "elnox", "runtime", "desktop-state"):
        location = prefix / name
        with windows.checked(location, directory=True) as (_, identity):
            if inventory.get(location) != identity:
                raise source.DistributionRefusal(f"installation directory changed: {location}")
    if record.get("desktop_lease_identity") != _lease_id(windows, prefix / "runtime"):
        raise source.DistributionRefusal("Windows lease file differs from the native receipt")
    payloads = _PAYLOADS | _DESKTOP_LAUNCHER
    digests = {name: source.digest(windows.read_record(code / name, MAX_RESOLVER_BYTES)) for name in payloads}
    return _checked_observation(record, payloads, digests,
                                windows.read_record(code / RECEIPT, MAX_RECEIPT_BYTES))


def _posix_source(prefix: Path) -> InstalledSource:
    from elnox_bootstrap import MAX_RECEIPT_BYTES, MAX_RESOLVER_BYTES, RECEIPT, _read_record
    from scripts.install_elnox import _OPTIONAL_PAYLOADS, _PAYLOADS, _directory, _read_installation

    uid = os.getuid()  # windows-footgun: ok — observe dispatches Windows to _windows_source
    with _directory(prefix, uid) as root:
        record, inventory = _read_installation(prefix, root, uid)
        for name in ("bin", ".elnox"):
            if prefix / name not in inventory:
                raise source.DistributionRefusal(f"native receipt does not enroll {name}")
            with _directory(name, uid, inventory[prefix / name], parent=root):
                pass
        with _directory("code", uid, inventory[prefix / "code"], parent=root) as code:
            payloads = _PAYLOADS | _OPTIONAL_PAYLOADS
            digests = {name: source.digest(_read_record(code, name, uid, MAX_RESOLVER_BYTES, private=True))
                       for name in payloads}
            raw = _read_record(code, RECEIPT, uid, MAX_RECEIPT_BYTES, private=True)
    return _checked_observation(record, payloads, digests, raw)


def _checked_observation(record: dict, payloads: dict, digests: dict, raw: bytes) -> InstalledSource:
    # The read came from the native checked directory. Compare the receipt
    # again against the parsed snapshot before trusting any build identity.
    from elnox_bootstrap import _unique_record

    foreign = record.get("foreign_roots")
    installation_id = record.get("installation_id")
    if (not isinstance(installation_id, str) or not re.fullmatch(r"[0-9a-f]{32}", installation_id)
            or not isinstance(foreign, list) or any(not isinstance(path, str) for path in foreign)
            or json.loads(raw, object_pairs_hook=_unique_record) != record or record.get("source_install_version") != 2
            or any(record.get(key) != digests[name] for name, key in payloads.items())):
        raise source.DistributionRefusal("installed payload or receipt differs from its native inventory")
    return InstalledSource(installation_id, digests, source.digest(raw), tuple(foreign))


def observe(prefix: Path) -> InstalledSource:
    if not prefix.is_absolute() or prefix != prefix.resolve(strict=True):
        raise source.DistributionRefusal("choose the absolute, unaliased installed prefix")
    return _windows_source(prefix) if sys.platform == "win32" else _posix_source(prefix)


def _validate_lineage(repo: Path, installed: source.SourcePackage, candidate: source.SourcePackage) -> None:
    for package in (installed, candidate):
        if source.files_from_commit(repo, package.commit) != package.files:
            raise source.DistributionRefusal("package bytes do not match the stated Git revision")
    if source.git(repo, "status", "--porcelain"):
        raise source.DistributionRefusal("use a clean, explicit checkout for upgrade planning")
    try:
        source.git(repo, "merge-base", "--is-ancestor", installed.commit, candidate.commit)
    except source.DistributionRefusal as exc:
        raise source.DistributionRefusal("candidate must descend from the installed revision; rollback is unapproved") from exc


def plan(prefix: Path, installation_id: str, repo: Path, installed: source.SourcePackage,
         candidate: source.SourcePackage, *, other_prefixes: list[Path], rehearse: bool) -> dict:
    target = source.host_target()
    if not re.fullmatch(r"[0-9a-f]{32}", installation_id):
        raise source.DistributionRefusal("supply the exact installed elnox installation ID")
    state = observe(prefix)
    if state.installation_id != installation_id:
        raise source.DistributionRefusal("native installation ID differs from the selected installation")
    if any(observe(peer).installation_id == installation_id for peer in other_prefixes):
        raise source.DistributionRefusal("duplicate installation ID in the supplied installation inventory")
    if any(source.digest(installed.files[name]) != checksum for name, checksum in state.file_digests.items()):
        raise source.DistributionRefusal("installed payload differs from the supplied baseline package")
    _validate_lineage(repo, installed, candidate)
    changed = [name for name in source.FILES if installed.files[name] != candidate.files[name]]
    installed_changes = [name for name in changed if name in state.file_digests]
    if rehearse:
        with private_stage([prefix, *map(Path, state.foreign_roots), *other_prefixes]) as staging:
            source.stage(candidate, staging)
            if any((staging / name).read_bytes() != contents for name, contents in candidate.files.items()):
                raise source.DistributionRefusal("rehearsal candidate changed in staging")
    if observe(prefix) != state:
        raise source.DistributionRefusal("installed state changed during planning; start again")
    return {
        "schema": 1, "product": "elnox", "result": "planned", "activation": "unavailable",
        "target": target, "format": source.FORMAT, "channel": source.CHANNEL, "installation_id": installation_id,
        "baseline": {"commit": installed.commit, "manifest_sha256": installed.manifest_sha256,
                     "association": "supplied baseline matched against receipt-bound payload"},
        "candidate": {"commit": candidate.commit, "manifest_sha256": candidate.manifest_sha256},
        "changed_files": changed, "installed_files_changed": installed_changes,
        "runtime": {"python": source.PYTHON, "external": []},
        "requires_exclusive_lease": bool(installed_changes), "requires_restart": bool(installed_changes),
        "rehearsed": rehearse,
    }
