"""Read-only elnox startup admission for CLI, ACP, gateway and desktop.

Run with the trusted interpreter and -I -S -B. The installer is responsible
for provisioning the fixed receipt alongside this entry point.
"""

import argparse
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
import stat
import sys
from types import ModuleType


RECEIPT = ".elnox-install.json"
MAX_RECEIPT_BYTES = 64 * 1024
MAX_RESOLVER_BYTES = 128 * 1024


class BootstrapRefusal(ValueError):
    """Startup could not establish ownership."""


def _file_id(info: os.stat_result) -> tuple[int, int]:
    if not info.st_ino:
        raise BootstrapRefusal("filesystem did not report a stable file identity")
    return info.st_dev, info.st_ino


def _verify_owner(info: os.stat_result, uid: int, label: str) -> None:
    if info.st_uid != uid or info.st_mode & 0o022:
        raise BootstrapRefusal(f"{label} must be owned by the launch principal and protected from peer writes")


def _read_record(parent: int, name: str, uid: int, limit: int) -> bytes:
    observed = os.stat(name, dir_fd=parent, follow_symlinks=False)
    if not stat.S_ISREG(observed.st_mode) or observed.st_nlink != 1:
        raise BootstrapRefusal(f"{name} must be a regular file with one link")
    _verify_owner(observed, uid, name)
    # The fd anchors the lookup to the directory that was inspected. Nonblocking
    # open lets us refuse a FIFO without waiting for a writer.
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(name, flags, dir_fd=parent), "rb") as handle:
        info = os.fstat(handle.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise BootstrapRefusal(f"{name} must be a regular file with one link")
        _verify_owner(info, uid, name)
        if _file_id(info) != _file_id(observed):
            raise BootstrapRefusal(f"{name} was replaced before it was opened")
        content = handle.read(limit + 1)
    if len(content) > limit:
        raise BootstrapRefusal(f"{name} exceeds its size limit")
    return content


def _unique_record(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise BootstrapRefusal("installation receipt contains duplicate fields")
        result[key] = value
    return result


def _text(record: dict, key: str) -> str:
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise BootstrapRefusal(f"installation receipt requires {key}")
    return value


def _optional_text(record: dict, key: str) -> str | None:
    return None if record.get(key) is None else _text(record, key)


def _directory_inventory(record: dict) -> dict[Path, tuple[int, int]]:
    entries = record.get("directories")
    if not isinstance(entries, dict):
        raise BootstrapRefusal("installation receipt requires a directory inventory")
    result = {}
    for name, identity in entries.items():
        path = Path(name)
        if (not path.is_absolute() or ".." in path.parts or path in result
                or not isinstance(identity, list) or len(identity) != 2
                or any(type(number) is not int or number < 0 for number in identity)
                or identity[1] == 0):
            raise BootstrapRefusal("invalid directory inventory")
        result[path] = tuple(identity)
    return result


def _entry_stat(parent: int, name: str) -> os.stat_result | None:
    try:
        return os.stat(name, dir_fd=parent, follow_symlinks=False)
    except FileNotFoundError:
        return None


def _refuse_pending_recovery(code_fd: int, uid: int) -> None:
    if _entry_stat(code_fd, ".hermes-update-zip-swap") is not None:
        raise BootstrapRefusal("interrupted archive update requires separate review")
    git = _entry_stat(code_fd, ".git")
    if git is None:
        return
    if not stat.S_ISDIR(git.st_mode):
        raise BootstrapRefusal("redirected or linked Git metadata is unsupported by read-only admission")
    git_fd = os.open(".git", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=code_fd)
    try:
        _verify_owner(os.fstat(git_fd), uid, "Git metadata")
        for marker in ("hermes-update-pull", "hermes-update-pull.claim",
                       "MERGE_HEAD", "rebase-merge", "rebase-apply"):
            if _entry_stat(git_fd, marker) is not None:
                raise BootstrapRefusal("pending checkout transaction requires separate review")
    finally:
        os.close(git_fd)


def _load_installation(code: Path, uid: int) -> tuple[dict, dict[Path, tuple[int, int]], bytes]:
    code_fd = os.open(code, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        info = os.fstat(code_fd)
        _verify_owner(info, uid, "code root")
        raw = _read_record(code_fd, RECEIPT, uid, MAX_RECEIPT_BYTES)
        record = json.loads(raw, object_pairs_hook=_unique_record)
        if not isinstance(record, dict) or type(record.get("version")) is not int or record["version"] != 1:
            raise BootstrapRefusal("unsupported installation receipt version")
        if record.get("product") != "elnox" or record.get("principal") != f"uid:{uid}":
            raise BootstrapRefusal("installation receipt belongs to a different product or principal")
        if _text(record, "code_root") != str(code):
            raise BootstrapRefusal("installation receipt belongs to a different code root")
        inventory = _directory_inventory(record)
        if inventory.get(code) != _file_id(info):
            raise BootstrapRefusal("installation receipt does not match the code directory identity")
        _refuse_pending_recovery(code_fd, uid)
        source = _read_record(code_fd, "product_ownership.py", uid, MAX_RESOLVER_BYTES)
    finally:
        os.close(code_fd)
    return record, inventory, source


def _sticky_profile(root: Path, uid: int, expected_id: tuple[int, int]) -> str | None:
    root_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        info = os.fstat(root_fd)
        _verify_owner(info, uid, "data root")
        if _file_id(info) != expected_id:
            raise BootstrapRefusal("data root changed before reading the active profile")
        try:
            return _read_record(root_fd, "active_profile", uid, 256).decode("utf-8-sig").strip()
        except FileNotFoundError:
            return None
    finally:
        os.close(root_fd)


def _admit(code: Path, surface: str, profile: str | None) -> dict:
    if sys.platform not in {"linux", "darwin"}:
        raise BootstrapRefusal("native receipt ownership verification is unavailable on this platform")
    uid = os.getuid()
    if uid != os.geteuid() or os.getgid() != os.getegid():
        raise BootstrapRefusal("launch principal changed across a privileged boundary")
    record, inventory, source = _load_installation(code, uid)

    # Load the one checked module from the verified fd snapshot. This keeps
    # checkout search paths and bytecode caches outside admission.
    resolver = ModuleType("product_ownership")
    resolver.__file__ = str(code / "product_ownership.py")
    sys.modules[resolver.__name__] = resolver
    exec(compile(source, resolver.__file__, "exec"), resolver.__dict__)

    identity = resolver.InstallIdentity(resolver.Product.ELNOX, _text(record, "installation_id"), f"uid:{uid}")
    descriptor = resolver.InstallDescriptor(
        identity, resolver.Platform(sys.platform), _text(record, "account_data_base"), str(code),
        _text(record, "runtime_root"), _optional_text(record, "desktop_user_data"),
        _optional_text(record, "data_root"), _optional_text(record, "shared_auth_dir"),
    )
    modes = {"cli": resolver.LaunchMode.INTERACTIVE, "acp": resolver.LaunchMode.ACP,
             "gateway": resolver.LaunchMode.SUPERVISED, "desktop": resolver.LaunchMode.DESKTOP}
    foreign = record.get("foreign_roots")
    if not isinstance(foreign, list) or any(not isinstance(path, str) for path in foreign):
        raise BootstrapRefusal("installation receipt requires a foreign root inventory")

    def observe(path):
        evidence = resolver.observe_directory(path)
        canonical = Path(evidence.canonical)
        if canonical not in inventory:
            return evidence
        if inventory[canonical] != evidence.file_id:
            raise BootstrapRefusal("enrolled directory no longer matches the receipt")
        info = canonical.stat()
        _verify_owner(info, uid, "enrolled directory")
        if _file_id(info) != evidence.file_id:
            raise BootstrapRefusal("enrolled directory changed while being inspected")
        return replace(evidence, owner=identity)

    def resolve(sticky=None):
        return resolver.resolve_ownership(
            descriptor, principal=f"uid:{uid}", mode=modes[surface], observe=observe,
            foreign_roots=tuple(foreign), explicit_profile=profile, sticky_profile=sticky,
            pinned_profile=_optional_text(record, "gateway_profile") if surface == "gateway" else None,
        )

    try:
        context = resolve()
        root = Path(context.data_root)
        if surface == "cli" and profile is None and root in inventory:
            sticky = _sticky_profile(root, uid, inventory[root])
            if sticky:
                context = resolve(sticky)
    except resolver.OwnershipRefusal as exc:
        raise BootstrapRefusal(str(exc)) from exc

    for name, expected in context.directory_ids:
        location = Path(getattr(context, name))
        info = location.lstat()
        if not stat.S_ISDIR(info.st_mode) or _file_id(info) != expected:
            raise BootstrapRefusal(f"{name} changed after resolution")
        _verify_owner(info, uid, name)
    return asdict(context)


def main() -> int:
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        print("Run the elnox bootstrap with a trusted Python and -I -S -B.", file=sys.stderr)
        return 2
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("surface", choices=("cli", "acp", "gateway", "desktop"))
    parser.add_argument("--profile")
    args = parser.parse_args()
    try:
        result = _admit(Path(__file__).resolve(strict=True).parent, args.surface, args.profile)
    except (BootstrapRefusal, OSError, ValueError, ImportError, SyntaxError) as exc:
        print(f"elnox bootstrap refused: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
