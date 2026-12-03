"""Ownership resolution with modeled platforms and real disposable directories."""

from dataclasses import replace
from pathlib import PurePath, PurePosixPath, PureWindowsPath
import os
import sys

import pytest

from product_ownership import (
    DirectoryObservation,
    InstallDescriptor,
    InstallIdentity,
    LaunchMode,
    OwnershipRefusal,
    Platform,
    Product,
    observe_directory,
    resolve_ownership,
)


@pytest.fixture(params=list(Platform))
def layout(request):
    platform = request.param
    base = PureWindowsPath("C:/Fixture") if platform is Platform.WINDOWS else PurePosixPath("/fixture")
    identity = InstallIdentity(Product.ELNOX, "install-one", "account-one")
    install = InstallDescriptor(identity, platform, str(base / "account"),
                                str(base / "code"), str(base / "runtime"), str(base / "desktop"))
    return base, install


def resolver_fixture(install, observations=()):
    flavor = PureWindowsPath if install.platform is Platform.WINDOWS else PurePosixPath
    directories = {
        flavor(install.code_root): DirectoryObservation(install.code_root, True, True,
                                                         owner=install.identity),
        **dict(observations),
    }

    def resolve(**options):
        return resolve_ownership(
            install, **{"principal": install.identity.principal, "mode": LaunchMode.INTERACTIVE,
                        "observe": lambda path: directories.get(path, DirectoryObservation(str(path), False)),
                        **options},
        )

    return resolve


@pytest.mark.parametrize("product", list(Product))
@pytest.mark.parametrize("mode", list(LaunchMode))
def test_defaults_and_distinct_roots(layout, product, mode, monkeypatch):
    base, install = layout
    install = replace(install, identity=replace(install.identity, product=product))
    monkeypatch.setenv("HERMES_HOME", str(base / "foreign"))
    monkeypatch.setenv("HERMES_SHARED_AUTH_DIR", str(base / "foreign" / "shared"))
    options = {"pinned_profile": "default"} if mode is LaunchMode.SUPERVISED else {}
    current = resolver_fixture(install)(mode=mode, **options)
    name = product.value if install.platform is Platform.WINDOWS else "." + product.value
    assert current.identity == install.identity
    assert current.profile == "default"
    assert current.profile_home == current.data_root == base / "account" / name
    assert current.shared_auth_dir == current.data_root / "shared"
    assert current.code_root == base / "code"
    assert current.desktop_user_data == base / "desktop"
    assert current.runtime_root == base / "runtime"


def test_owned_named_profile_and_supervised_pin(layout):
    base, install = layout
    root = base / "custom"
    install = replace(install, data_root=str(root))
    profiles = [(root / "profiles" / name) for name in ("research", "other")]
    resolve = resolver_fixture(install, {
        root: DirectoryObservation(str(root), True, True, owner=install.identity),
        **{path: DirectoryObservation(str(path), True, True) for path in profiles},
    })
    assert resolve(sticky_profile="research").profile_home == profiles[0]
    assert resolve(explicit_profile="other", sticky_profile="research").profile_home == profiles[1]
    assert resolve(mode=LaunchMode.ACP, sticky_profile="research").profile_home == root
    assert resolve(mode=LaunchMode.DESKTOP, sticky_profile="research").profile_home == root
    assert resolve(mode=LaunchMode.SUPERVISED, pinned_profile="research",
                   sticky_profile="other").profile_home == profiles[0]
    with pytest.raises(OwnershipRefusal, match="profile pin"):
        resolve(mode=LaunchMode.SUPERVISED, explicit_profile="other", pinned_profile="research")
    with pytest.raises(OwnershipRefusal, match="profile pin"):
        resolve(mode=LaunchMode.SUPERVISED, sticky_profile="other")
    with pytest.raises(OwnershipRefusal, match="required directory is missing"):
        resolve(explicit_profile="absent")


@pytest.mark.parametrize("profile", ["", "..", "team/sub", "team\\sub", "Research", "a" * 65])
def test_invalid_profile_is_refused(layout, profile):
    with pytest.raises(OwnershipRefusal, match="canonical profile"):
        resolver_fixture(layout[1])(explicit_profile=profile)


def test_principal_and_installation_id(layout):
    _, install = layout
    with pytest.raises(OwnershipRefusal, match="launch principal"):
        resolver_fixture(install)(principal="elevated-account")
    identity = replace(install.identity, installation_id="")
    with pytest.raises(OwnershipRefusal, match="installation ID"):
        resolver_fixture(replace(install, identity=identity))()


@pytest.mark.parametrize("field", ["code_root", "data_root", "runtime_root", "desktop_user_data", "shared_auth_dir"])
def test_each_store_refuses_foreign_owner(layout, field):
    base, install = layout
    path = base / "custom"
    install = replace(install, **{field: str(path)})
    for peer in (replace(install.identity, product=Product.HERMES),
                 replace(install.identity, installation_id="install-two"),
                 replace(install.identity, principal="account-two")):
        with pytest.raises(OwnershipRefusal) as error:
            resolver_fixture(install, {path: DirectoryObservation(str(path), True, owner=peer)})()
        assert error.value.selector == field


def test_missing_unverified_and_inaccessible_paths(layout):
    base, install = layout
    directory = base / "runtime"
    with pytest.raises(OwnershipRefusal, match="no verified installation owner"):
        resolver_fixture(install, {directory: DirectoryObservation(str(directory), True, True)})()
    with pytest.raises(OwnershipRefusal, match="required directory is missing"):
        resolver_fixture(install, {base / "code": DirectoryObservation(install.code_root, False)})()

    def inaccessible(path: PurePath):
        raise PermissionError(path)

    with pytest.raises(OwnershipRefusal, match="could not be inspected"):
        resolver_fixture(install)(observe=inaccessible)


def test_overlap_with_known_peer_root(layout):
    base, install = layout
    peer = base / "state" / "peer"
    for candidate in (peer, peer / "nested", peer.parent):
        with pytest.raises(OwnershipRefusal, match="overlaps a foreign root"):
            resolver_fixture(replace(install, data_root=str(candidate)))(foreign_roots=(str(peer),))
    peer_default = "hermes" if install.platform is Platform.WINDOWS else ".hermes"
    with pytest.raises(OwnershipRefusal, match="overlaps a foreign root"):
        resolver_fixture(replace(install, data_root=str(base / "account" / peer_default)))()


def test_canonical_and_file_identity_aliases(layout):
    base, install = layout
    candidate = base / "runtime"
    peer = base / "peer"
    with pytest.raises(OwnershipRefusal, match="overlaps a foreign root"):
        resolver_fixture(install, {
            candidate: DirectoryObservation(str(peer / "runtime"), False),
        })(foreign_roots=(str(peer),))
    with pytest.raises(OwnershipRefusal, match="overlaps a foreign root"):
        resolver_fixture(install, {
            candidate: DirectoryObservation(str(candidate), True, file_id=(1, 432)),
            peer: DirectoryObservation(str(peer), True, file_id=(1, 432)),
        })(foreign_roots=(str(peer),))


@pytest.mark.parametrize("platform", [Platform.MACOS, Platform.WINDOWS])
def test_case_variants_overlap(platform):
    root = PureWindowsPath("C:/Fixture") if platform is Platform.WINDOWS else PurePosixPath("/fixture")
    identity = InstallIdentity(Product.ELNOX, "install", "principal")
    install = InstallDescriptor(identity, platform, str(root / "account"), str(root / "code"),
                                str(root / "Peer" / "run"))
    with pytest.raises(OwnershipRefusal, match="overlaps a foreign root"):
        resolver_fixture(install)(foreign_roots=(str(root / "peer"),))


@pytest.mark.parametrize("value", [
    "C:relative", "C:/base/../peer", "C:/base/AUX.txt", "C:/base/alt:stream",
    "C:/base/peer.", "C:/base/peer ", "//?/C:/base/peer", "//./C:/base/peer",
])
def test_ambiguous_windows_paths(value):
    identity = InstallIdentity(Product.ELNOX, "install", "principal")
    install = InstallDescriptor(identity, Platform.WINDOWS, "C:/account", "C:/code", value)
    with pytest.raises(OwnershipRefusal) as error:
        resolver_fixture(install)()
    assert error.value.selector == "runtime_root"


def test_redirected_profile_and_default_shared(layout):
    base, install = layout
    root = base / "custom"
    install = replace(install, data_root=str(root))
    requested = root / "profiles" / "research"
    with pytest.raises(OwnershipRefusal, match="profile is redirected"):
        resolver_fixture(install, {
            requested: DirectoryObservation(str(requested.parent / "peer"), True),
        })(explicit_profile="research")
    with pytest.raises(OwnershipRefusal, match="shared directory is redirected"):
        resolver_fixture(install, {root / "shared": DirectoryObservation(str(base / "other"), False)})()


def test_owning_directories_must_be_distinct(layout):
    base, install = layout
    with pytest.raises(OwnershipRefusal, match="overlaps code_root"):
        resolver_fixture(replace(install, runtime_root=str(base / "code" / "run")))()
    with pytest.raises(OwnershipRefusal, match="desktop launch requires"):
        resolver_fixture(replace(install, desktop_user_data=None))(mode=LaunchMode.DESKTOP)


def test_native_observation_keeps_directory_tree_unchanged(tmp_path):
    real = tmp_path / "peer"
    real.mkdir()
    (real / "auth.json").write_text("fixture", encoding="utf-8")
    before = set(tmp_path.rglob("*"))
    existing = observe_directory(real)
    missing = observe_directory(real / "missing" / "child")
    assert existing.exists and existing.nonempty
    assert existing.file_id == (real.stat().st_dev, real.stat().st_ino)
    assert not missing.exists
    assert PurePath(missing.canonical) == real.resolve() / "missing" / "child"
    with pytest.raises(NotADirectoryError):
        observe_directory(real / "auth.json" / "child")
    assert set(tmp_path.rglob("*")) == before


@pytest.mark.platforms("linux", "macos")
def test_native_symlink_to_foreign_root_and_dangling_alias(tmp_path):
    peer = tmp_path / "peer"
    peer.mkdir()
    code = tmp_path / "code"
    code.mkdir()
    alias = tmp_path / "alias"
    alias.symlink_to(peer, target_is_directory=True)
    identity = InstallIdentity(Product.ELNOX, "install", "principal")
    platform = Platform(sys.platform)
    install = InstallDescriptor(identity, platform, str(tmp_path), str(code), str(alias / "uncreated"))

    def observe(path):
        report = observe_directory(path)
        return replace(report, owner=identity) if path == code else report

    with pytest.raises(OwnershipRefusal, match="overlaps a foreign root"):
        resolve_ownership(install, principal="principal", mode=LaunchMode.INTERACTIVE,
                          observe=observe, foreign_roots=(str(peer),))
    assert not (peer / "uncreated").exists()
    alias.unlink()
    alias.symlink_to(tmp_path / "missing", target_is_directory=True)
    with pytest.raises(OwnershipRefusal, match="could not be inspected"):
        resolve_ownership(install, principal="principal", mode=LaunchMode.INTERACTIVE, observe=observe)


def test_shared_override_and_profile_without_owner(layout):
    base, install = layout
    root = base / "custom"
    shared = base / "custom-shared"
    profile = root / "profiles" / "research"
    install = replace(install, data_root=str(root), shared_auth_dir=str(shared))
    resolve = resolver_fixture(install, {
        shared: DirectoryObservation(str(shared), True, True, owner=install.identity),
        profile: DirectoryObservation(str(profile), True, True),
    })
    assert resolve().shared_auth_dir == shared
    with pytest.raises(OwnershipRefusal, match="no verified installation owner"):
        resolve(explicit_profile="research")


@pytest.mark.platforms("windows")
def test_windows_junction_observation(tmp_path):
    import subprocess

    peer = tmp_path / "peer"
    peer.mkdir()
    junction = tmp_path / "junction"
    subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", str(junction), str(peer)],
                   check=True, capture_output=True)
    try:
        assert observe_directory(junction).file_id == observe_directory(peer).file_id
        missing = observe_directory(junction / "uncreated")
        assert PureWindowsPath(missing.canonical) == peer.resolve() / "uncreated"
        assert not (peer / "uncreated").exists()
    finally:
        junction.rmdir()


def test_native_resolver_uses_only_directory_metadata(tmp_path, monkeypatch):
    import socket
    import subprocess
    from pathlib import Path

    identity = InstallIdentity(Product.ELNOX, "install", "principal")
    code = tmp_path / "code"
    code.mkdir()
    platform = Platform(sys.platform)
    install = InstallDescriptor(identity, platform, str(tmp_path), str(code), str(tmp_path / "runtime"))

    def observe(path):
        report = observe_directory(path)
        return replace(report, owner=identity) if path == code else report

    def unexpected(*args, **kwargs):
        pytest.fail("resolution attempted file I/O, process launch or networking")

    before = dict(os.environ)
    entries = set(tmp_path.iterdir())
    with monkeypatch.context() as patch:
        patch.setattr(Path, "open", unexpected)
        patch.setattr(Path, "mkdir", unexpected)
        patch.setattr(subprocess, "Popen", unexpected)
        patch.setattr(socket, "socket", unexpected)
        context = resolve_ownership(install, principal="principal", mode=LaunchMode.ACP, observe=observe)
    assert dict(os.environ) == before
    assert not Path(context.data_root).exists()
    assert not Path(context.runtime_root).exists()
    assert set(dict(context.directory_ids)) == {"code_root"}
    assert set(tmp_path.iterdir()) == entries
