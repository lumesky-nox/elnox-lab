"""Offline checks for compiled output inspection and partial-artifact boundaries."""

import struct
import sys

import pytest

from scripts import elnox_first_release_inspection as inspection
from scripts.elnox_dist import source
from scripts.elnox_dist.runtime_archive import Member
from tests.scripts.test_elnox_desktop_distribution import _elf


@pytest.fixture
def outputs():
    inherited = {name: Member(b"// synthetic inherited entry") for name in inspection.INHERITED}
    inherited.update({
        "index.html": Member(b'<script type="module" src="./assets/index.js"></script>'),
        "assets/index.js": Member(b"// synthetic renderer"),
        "renderer-manifest.json": Member(b'{"index.html":{"file":"assets/index.js","isEntry":true}}'),
        "node_modules/node-pty/build/Release/pty.node": Member(_elf()),
    })
    restricted = {name: Member(b"// synthetic restriction fixture") for name in inspection.RESTRICTED}
    return inherited, restricted


def test_reports_verified_outputs_with_separate_main_identity(outputs):
    inherited, restricted = outputs
    observed = inspection.inspect_outputs(inherited, restricted)
    assert observed["renderer_entry"]["file"] == "assets/index.js"
    assert observed["inherited"]["electron-main.mjs"] != observed["restricted"]["electron-main.mjs"]
    assert {entry["target"] for entry in observed["native"].values()} == {"linux-x64"}


@pytest.mark.parametrize("missing", ["index.html", "assets/index.js", "electron-elnox-chat-preload.cjs"])
def test_missing_compiled_artifacts_are_refused(outputs, missing):
    inherited, restricted = outputs
    for artifact_set in (inherited, restricted):
        artifact_set.pop(missing, None)
    with pytest.raises(source.DistributionRefusal):
        inspection.inspect_outputs(inherited, restricted)


def test_mixed_bundle_and_replaced_native_module_are_refused(outputs):
    inherited, restricted = outputs
    name = "electron-elnox-chat-preload.cjs"
    inherited[name] = restricted[name]
    with pytest.raises(source.DistributionRefusal, match="separate inherited Desktop"):
        inspection.inspect_outputs(inherited, restricted)
    inherited.pop(name)
    inherited["node_modules/node-pty/build/Release/pty.node"] = Member(_elf(183))
    with pytest.raises(source.DistributionRefusal, match="wrong architecture"):
        inspection.inspect_outputs(inherited, restricted)


def test_platform_icon_refuses_wrong_header_or_dimensions():
    header = b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"
    image = header + struct.pack(">II", 1, 1) + bytes(9)
    assert inspection._icon_record(image)["sha256"] == source.digest(image)
    for invalid in (b"wrong format", header + bytes(17)):
        with pytest.raises(source.DistributionRefusal, match="PNG dimensions"):
            inspection._icon_record(invalid)


def test_an_independent_inspection_pin_refuses_substituted_output(monkeypatch, capsys):
    result = {"activation": "unavailable", "status": "missing-required-artifact"}
    pin = source.digest(source.canonical_json(result))
    monkeypatch.setattr(inspection, "inspect", lambda *_: {**result, "extra": "altered"})
    argv = ["inspect", "--repo", ".", "--commit", "0" * 40, "--stamp", "stamp", "--dist", "dist",
            "--admission", "admission", "--pin", pin]
    monkeypatch.setattr(sys, "argv", argv)
    assert inspection.main() == 2
    assert "independent inspection pin" in capsys.readouterr().err
