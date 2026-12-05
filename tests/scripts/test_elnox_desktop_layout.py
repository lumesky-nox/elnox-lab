"""Repeatability and integrity of portable layouts built from synthetic inputs."""

from io import BytesIO
from types import SimpleNamespace
from zipfile import ZipFile, ZipInfo

import pytest

from scripts.elnox_desktop_dist import application, candidate, identity, inputs, layout
from scripts.elnox_dist import source
from scripts.elnox_dist.runtime_archive import Member, write_package
from tests.scripts.test_elnox_desktop_distribution import build_input as build_input  # noqa: PLC0414 -- register the shared pytest fixture
from tests.scripts.test_elnox_desktop_distribution import _app, _elf


@pytest.fixture
def verified_inputs(tmp_path, build_input, monkeypatch):
    files, build = build_input
    app_members = _app(files, build)
    app_zip = tmp_path / "synthetic-build.zip"
    app_pin = write_package(app_zip, application.manifest(app_members), app_members)

    shell = BytesIO()
    executable = ZipInfo("electron", (2025, 7, 1, 12, 0, 0))
    executable.create_system = 3
    executable.external_attr = 0o100755 << 16
    with ZipFile(shell, "w") as archive:
        archive.writestr(executable, _elf())
        archive.writestr("version", inputs.ELECTRON)
        archive.writestr("LICENSE", "synthetic Electron license")
        archive.writestr("LICENSES.chromium.html", "synthetic Chromium notices")

    shell_bytes = shell.getvalue()
    target = "linux-x64"
    monkeypatch.setitem(inputs.PINNED_ELECTRON, target, source.digest(shell_bytes))
    members = {"electron.zip": Member(shell_bytes), "desktop-build.zip": Member(app_zip.read_bytes()),
               "source.zip": Member(b"synthetic source payload"), "runtime.zip": Member(b"synthetic runtime payload")}
    # Replay the upstream candidate verifier's result. The layout writer,
    # Electron archive inspection and ASAR handling all run normally.
    verified = SimpleNamespace(manifest={"status": "verified", "target": target})
    monkeypatch.setattr(candidate, "verify_bytes", lambda *_: (verified, members))
    package = tmp_path / "synthetic-candidate.zip"
    package.write_bytes(b"synthetic candidate for layout tests")
    return package, "1" * 64, {"desktop_build_manifest_sha256": app_pin}, "2" * 64


def test_portable_layout_is_byte_identical_in_independent_directories(tmp_path, verified_inputs):
    first = tmp_path / "first" / "portable.zip"
    second = tmp_path / "second" / "portable.zip"
    first.parent.mkdir()
    second.parent.mkdir()

    first_pin = layout.prepare(*verified_inputs, first)
    second_pin = layout.prepare(*verified_inputs, second)

    assert first_pin == second_pin
    assert first.read_bytes() == second.read_bytes()
    with ZipFile(first) as first_zip, ZipFile(second) as second_zip:
        assert first_zip.read(layout.MANIFEST) == second_zip.read(layout.MANIFEST)
    assert layout.verify(first, first_pin) == layout.verify(second, second_pin)


def test_portable_layout_refuses_repacked_payload_under_original_pin(tmp_path, verified_inputs):
    package = tmp_path / "portable.zip"
    pin = layout.prepare(*verified_inputs, package)
    altered = tmp_path / "altered.zip"
    replaced = f"{identity.NAME}/{identity.NAME}.png"
    with ZipFile(package) as original, ZipFile(altered, "w") as copy:
        assert replaced in original.namelist()
        for item in original.infolist():
            raw = original.read(item)
            copy.writestr(item, raw[::-1] if item.filename == replaced else raw)

    with pytest.raises(source.DistributionRefusal, match="Desktop layout bytes or permissions changed"):
        layout.verify(altered, pin)
