"""Resolve an installation's paths before importing stateful startup modules.

Launchers supply the descriptor and ownership observations from trusted sources.
The result is a snapshot for planning. Writers must revalidate it at use time.
"""

from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from itertools import combinations
from pathlib import Path, PurePath, PurePosixPath, PureWindowsPath
import os
import re
import stat


class Product(str, Enum):
    HERMES = "hermes"
    ELNOX = "elnox"


class Platform(str, Enum):
    LINUX = "linux"
    MACOS = "darwin"
    WINDOWS = "win32"


class LaunchMode(str, Enum):
    INTERACTIVE = "interactive"
    ACP = "acp"
    DESKTOP = "desktop"
    SUPERVISED = "supervised"


class OwnershipRefusal(ValueError):
    """A selector could not be bound to the requesting installation."""

    def __init__(self, selector: str, reason: str):
        self.selector = selector
        self.reason = reason
        super().__init__(f"{selector}: {reason}")


@dataclass(frozen=True)
class InstallIdentity:
    product: Product
    installation_id: str
    principal: str


@dataclass(frozen=True)
class InstallDescriptor:
    identity: InstallIdentity
    platform: Platform
    account_data_base: str
    code_root: str
    runtime_root: str
    desktop_user_data: str | None = None
    data_root: str | None = None
    shared_auth_dir: str | None = None


@dataclass(frozen=True)
class DirectoryObservation:
    canonical: str
    exists: bool
    nonempty: bool = False
    file_id: tuple[int, int] | None = None
    owner: InstallIdentity | None = None


@dataclass(frozen=True)
class OwnershipContext:
    identity: InstallIdentity
    profile: str
    code_root: PurePath
    data_root: PurePath
    profile_home: PurePath
    runtime_root: PurePath
    desktop_user_data: PurePath | None
    shared_auth_dir: PurePath
    directory_ids: tuple[tuple[str, tuple[int, int]], ...]


def observe_directory(path: PurePath) -> DirectoryObservation:
    """Observe a native directory without reading file contents or creating paths.

    Use verified receipt metadata to supply owner separately. Errors propagate
    so an inaccessible or broken path cannot be treated as a fresh directory.
    """
    local = Path(path)
    native = PureWindowsPath if isinstance(local, PureWindowsPath) else PurePosixPath
    if not isinstance(path, native):
        raise ValueError("directory observation requires the native path flavour")

    existing = local
    missing = []
    while True:
        try:
            existing.lstat()
        except FileNotFoundError:
            if existing.parent == existing:
                raise
            missing.append(existing.name)
            existing = existing.parent
        else:
            break

    canonical = existing.resolve(strict=True)
    info = canonical.stat()
    if not stat.S_ISDIR(info.st_mode):
        raise NotADirectoryError(str(canonical))
    if missing:
        return DirectoryObservation(str(canonical.joinpath(*reversed(missing))), exists=False)

    with os.scandir(canonical) as entries:
        nonempty = next(entries, None) is not None
    file_id = (info.st_dev, info.st_ino) if info.st_ino else None
    return DirectoryObservation(str(canonical), exists=True, nonempty=nonempty, file_id=file_id)


_WINDOWS_RESERVED = re.compile(r"(?i:con|prn|aux|nul|conin\$|conout\$|(?:com|lpt)[1-9¹²³])")
_PROFILE_NAME = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}")


def _absolute(value: str, platform: Platform, selector: str) -> PurePath:
    flavor = PureWindowsPath if platform is Platform.WINDOWS else PurePosixPath
    path = flavor(value)
    if not path.is_absolute() or path == path.parent or ".." in path.parts or "\0" in value:
        raise OwnershipRefusal(selector, "expected an absolute directory below the filesystem root")
    if platform is Platform.WINDOWS:
        if path.drive.startswith(("\\\\?\\", "\\\\.\\")) or any(
            part.endswith((" ", ".")) or _WINDOWS_RESERVED.fullmatch(part.split(".")[0].rstrip())
            or any(char in '<>:"|?*' or ord(char) < 32 for char in part)
            for part in path.parts[1:]
        ):
            raise OwnershipRefusal(selector, "ambiguous or reserved Windows path")
    elif path.anchor != "/":
        raise OwnershipRefusal(selector, "ambiguous POSIX path")
    return path


@dataclass(frozen=True)
class _Directory:
    path: PurePath
    observed: DirectoryObservation

    def same_file(self, other: "_Directory") -> bool:
        return self.observed.file_id is not None and self.observed.file_id == other.observed.file_id

    def overlaps(self, other: "_Directory", platform: Platform) -> bool:
        first, second = self.path, other.path
        if platform is Platform.MACOS:
            # Be conservative across volumes with different case policies.
            first, second = PurePosixPath(str(first).casefold()), PurePosixPath(str(second).casefold())
        return first.is_relative_to(second) or second.is_relative_to(first) or self.same_file(other)


def _select_profile(
    mode: LaunchMode, explicit: str | None, sticky: str | None, pinned: str | None,
) -> str:
    if mode is LaunchMode.SUPERVISED:
        if pinned is None or (explicit is not None and explicit != pinned):
            raise OwnershipRefusal("profile", "supervised launch requires an agreeing profile pin")
        profile = pinned
    elif pinned is not None:
        raise OwnershipRefusal("profile", "a profile pin requires supervised launch")
    elif explicit is not None:
        profile = explicit
    elif mode is LaunchMode.INTERACTIVE and sticky is not None:
        profile = sticky
    else:
        profile = "default"
    if not _PROFILE_NAME.fullmatch(profile):
        raise OwnershipRefusal("profile", "expected a canonical profile name")
    return profile


def _inspect(
    platform: Platform, observe: Callable[[PurePath], DirectoryObservation], selector: str, value: str,
) -> _Directory:
    requested = _absolute(value, platform, selector)
    try:
        observed = observe(requested)
    except (OSError, RuntimeError, ValueError) as exc:
        raise OwnershipRefusal(selector, "directory could not be inspected") from exc
    if not observed.exists and (observed.nonempty or observed.owner is not None or observed.file_id):
        raise OwnershipRefusal(selector, "inconsistent directory observation")
    return _Directory(_absolute(observed.canonical, platform, selector), observed)


def _require_owner(
    directory: _Directory, identity: InstallIdentity, selector: str, *,
    required: bool = False, owned_parent: bool = False,
) -> None:
    evidence = directory.observed
    if evidence.owner is not None and evidence.owner != identity:
        raise OwnershipRefusal(selector, "directory belongs to another installation or principal")
    if required and not evidence.exists:
        raise OwnershipRefusal(selector, "required directory is missing")
    if (required or evidence.nonempty) and evidence.owner is None and not owned_parent:
        raise OwnershipRefusal(selector, "existing directory has no verified installation owner")


def _product_dir(base: PurePath, platform: Platform, product: Product) -> str:
    name = product.value if platform is Platform.WINDOWS else "." + product.value
    return str(base / name)


def resolve_ownership(
    install: InstallDescriptor,
    *,
    principal: str,
    mode: LaunchMode,
    observe: Callable[[PurePath], DirectoryObservation],
    foreign_roots: tuple[str, ...] = (),
    explicit_profile: str | None = None,
    sticky_profile: str | None = None,
    pinned_profile: str | None = None,
) -> OwnershipContext:
    """Bind product-specific paths using the caller's read-only observations.

    foreign_roots includes known peer code, data, desktop and runtime roots,
    including overrides. The peer's default data root is always excluded.
    """
    identity, platform = install.identity, install.platform
    if not isinstance(identity.product, Product) or not identity.installation_id.strip():
        raise OwnershipRefusal("identity", "expected a trusted product and installation ID")
    if not principal.strip() or identity.principal != principal:
        raise OwnershipRefusal("principal", "launch principal differs from the installation")
    if not isinstance(platform, Platform) or not isinstance(mode, LaunchMode):
        raise OwnershipRefusal("launch", "unsupported platform or launch mode")
    if mode is LaunchMode.DESKTOP and install.desktop_user_data is None:
        raise OwnershipRefusal("desktop_user_data", "desktop launch requires a private user data directory")
    profile = _select_profile(mode, explicit_profile, sticky_profile, pinned_profile)
    base = _absolute(install.account_data_base, platform, "account_data_base")
    peer = Product.HERMES if identity.product is Product.ELNOX else Product.ELNOX
    excluded = tuple(
        _inspect(platform, observe, "foreign_root", value)
        for value in (_product_dir(base, platform, peer), *foreign_roots)
    )
    data_value = (_product_dir(base, platform, identity.product)
                  if install.data_root is None else install.data_root)
    values = {"code_root": install.code_root, "data_root": data_value,
              "runtime_root": install.runtime_root}
    if install.desktop_user_data is not None:
        values["desktop_user_data"] = install.desktop_user_data
    roots = {key: _inspect(platform, observe, key, value) for key, value in values.items()}

    for selector, directory in roots.items():
        _require_owner(directory, identity, selector, required=selector == "code_root")
        if any(directory.overlaps(foreign, platform) for foreign in excluded):
            raise OwnershipRefusal(selector, "directory overlaps a foreign root")
    for (left, first), (right, second) in combinations(roots.items(), 2):
        if first.overlaps(second, platform):
            raise OwnershipRefusal(right, f"directory overlaps {left}")

    data = roots["data_root"]
    owned_data = data.observed.owner == identity
    expected_shared = data.path / "shared"
    shared = _inspect(platform, observe, "shared_auth_dir",
                      str(expected_shared) if install.shared_auth_dir is None else install.shared_auth_dir)
    within_data = shared.path == expected_shared
    _require_owner(shared, identity, "shared_auth_dir", owned_parent=within_data and owned_data)
    other_roots = (*excluded, *(directory for key, directory in roots.items() if key != "data_root"))
    if (any(shared.overlaps(directory, platform) for directory in other_roots)
            or shared.same_file(data) or (not within_data and shared.overlaps(data, platform))):
        raise OwnershipRefusal("shared_auth_dir", "directory overlaps another ownership boundary")
    if install.shared_auth_dir is None and not within_data:
        raise OwnershipRefusal("shared_auth_dir", "default shared directory is redirected")

    named = data
    if profile != "default":
        expected = data.path / "profiles" / profile
        named = _inspect(platform, observe, "profile", str(expected))
        if (named.path != expected or named.same_file(data)
                or any(named.overlaps(root, platform) for root in (shared, *other_roots))):
            raise OwnershipRefusal("profile", "profile is redirected or overlaps another ownership boundary")
        _require_owner(named, identity, "profile", required=True, owned_parent=owned_data)

    desktop = roots.get("desktop_user_data")
    selected = {**roots, "shared_auth_dir": shared, "profile_home": named}
    directory_ids = tuple(
        (key, file_id) for key, directory in selected.items()
        if (file_id := directory.observed.file_id) is not None
    )
    return OwnershipContext(
        identity, profile, roots["code_root"].path, data.path, named.path,
        roots["runtime_root"].path, desktop.path if desktop else None, shared.path, directory_ids,
    )
