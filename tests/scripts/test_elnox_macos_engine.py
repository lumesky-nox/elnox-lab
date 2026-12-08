"""Contracts for Mach-O verification and target wheel admission."""

import struct

import pytest

from scripts.elnox_dist.source import DistributionRefusal
from scripts.elnox_macengine import macho, native, runtime


@pytest.mark.platforms("not macos")
def test_native_qualification_refuses_other_platforms_before_running_tools(tmp_path, monkeypatch):
    def unexpected_command(*args, **kwargs):
        pytest.fail("macOS qualification tried to run a host tool before selecting the platform")

    monkeypatch.setattr(native, "command", unexpected_command)
    with pytest.raises(RuntimeError, match="native, non-root macOS qualification account"):
        native.verified_host(tmp_path, "darwin-arm64")


@pytest.mark.platforms("windows")
def test_macos_staging_refuses_windows_before_checking_the_stage(tmp_path, monkeypatch):
    def unexpected_stage(*args):
        pytest.fail("macOS staging entered the native Windows staging path")

    monkeypatch.setattr(runtime.staging, "_check_stage", unexpected_stage)
    with pytest.raises(DistributionRefusal, match="requires POSIX ownership checks"):
        runtime._stage(None, tmp_path, [])


def _load_path(command, text):
    raw = text.encode() + b"\0"
    size = (12 + len(raw) + 7) & ~7
    return struct.pack("<III", command, size, 12) + raw.ljust(size - 12, b"\0")


def _thin(cpu, kind, *commands):
    load = b"".join(commands)
    return struct.pack("<IIIIIIII", 0xFEEDFACF, cpu, 0, kind, len(commands), len(load), 0, 0) + load


def test_macho_fat_slices_are_selected_and_ranges_checked():
    intel = _thin(0x01000007, 8)
    arm = _thin(0x0100000C, 8)
    header = struct.pack(">IIIIIIIIIIII", 0xCAFEBABE, 2, 0x01000007, 0, 48, len(intel), 0,
                         0x0100000C, 0, 48 + len(intel), len(arm), 0)
    data = header + intel + arm
    assert macho.inspect(data, "arm64")["slices"] == ["arm64", "x64"]
    assert macho.inspect(data, "x64")["type"] == "bundle"
    with pytest.raises(DistributionRefusal, match="overlapping"):
        macho.inspect(data[:36] + struct.pack(">I", 48) + data[40:], "x64")


def test_rpath_resolves_exact_bundle_and_refuses_unknown_absolute_paths():
    exe = "python/bin/python3.14"
    lib = "python/lib/libdemo.dylib"
    binary = _thin(0x0100000C, 2, _load_path(0x8000001C, "@executable_path/../lib"),
                   _load_path(0xC, "@rpath/libdemo.dylib"), _load_path(0xC, "/usr/lib/libSystem.B.dylib"))
    inventory = {exe: macho.inspect(binary, "arm64"), lib: macho.inspect(_thin(0x0100000C, 6), "arm64")}
    macho.resolve(inventory, exe)
    assert inventory[exe]["resolvedDependencies"] == {
        "@rpath/libdemo.dylib": {"bundled": lib}, "/usr/lib/libSystem.B.dylib": {"system": "/usr/lib/libSystem.B.dylib"},
    }
    inventory[exe]["dependencies"].append("/opt/homebrew/lib/libdemo.dylib")
    with pytest.raises(DistributionRefusal, match="unexpected Mach-O path"):
        macho.resolve(inventory, exe)
    inventory[exe]["dependencies"].pop()
    inventory.pop(lib)
    with pytest.raises(DistributionRefusal, match="unresolved or ambiguous"):
        macho.resolve(inventory, exe)


def test_reviewed_build_rpath_is_refused_if_it_could_affect_loading():
    exe = "python/bin/python3.14"
    jpeg = "site/PIL/.dylibs/libjpeg.62.4.0.dylib"
    sibling = "site/PIL/.dylibs/sibling.dylib"
    origin = "pillow-13.0.0-cp314-cp314-macosx_11_0_arm64.whl"
    build_path = "/Users/runner/work/Pillow/Pillow/build/deps/darwin/lib"
    inventory = {exe: macho.inspect(_thin(0x0100000C, 2), "arm64"),
                 sibling: macho.inspect(_thin(0x0100000C, 6), "arm64")}
    for mode in ("@loader_path", "@rpath"):
        image = _thin(0x0100000C, 6, _load_path(0x8000001C, build_path), _load_path(0x8000001C, "@loader_path/."),
                      _load_path(0xC, mode + "/sibling.dylib"))
        inventory[jpeg] = {**macho.inspect(image, "arm64"), "origin": origin}
        if mode == "@loader_path":
            macho.resolve(inventory, exe)
            assert inventory[jpeg]["inactiveBuildRpaths"] == [build_path]
        else:
            with pytest.raises(DistributionRefusal, match="build path could affect loader resolution"):
                macho.resolve(inventory, exe)


@pytest.mark.parametrize(("tags", "arch", "accepted"), [
    ("cp311-abi3-macosx_11_0_arm64", "arm64", True),
    ("cp311-abi3-macosx_11_0_arm64", "x64", False),
    ("cp314-cp314t-macosx_11_0_arm64", "arm64", False),
    ("cp314-cp314-macosx_26_0_x86_64", "x64", False),
    ("cp314-cp314-macosx_10_15_x86_64", "x64", True),
    ("cp314-cp314-macosx_11_0_universal2", "x64", True),
    ("py3-none-any", "arm64", True),
])
def test_wheel_abi_architecture_and_deployment_boundary(tags, arch, accepted):
    assert runtime._compatible(tags, arch) is accepted
