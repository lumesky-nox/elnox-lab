"""Offline protection for the Windows full-engine artifact pins."""

import json

import pytest

from scripts.elnox_dist import runtime_archive as archive, source
from scripts.elnox_winengine import runtime
from tests.scripts.test_elnox_source_package import ROOT


def test_reviewed_wheel_selection_uses_exact_source_lock(tmp_path, monkeypatch):
    raw = (ROOT / "uv.lock").read_bytes()
    selected = runtime._locked_wheels(raw)
    assert len(selected) == 85
    assert any(name.startswith("pywin32-") and name.endswith("-cp314-cp314-win_amd64.whl") for name in selected)
    assert not any(name.startswith("ptyprocess-") for name in selected)
    foreign = tmp_path / "wheel-review.json"
    records = json.loads(runtime.WHEEL_REVIEW.read_bytes())
    records[0][1] = "sha256:" + "0" * 64
    foreign.write_bytes(source.canonical_json(records))
    monkeypatch.setattr(runtime, "WHEEL_REVIEW", foreign)
    with pytest.raises(source.DistributionRefusal, match="applicable reviewed lock"):
        runtime._locked_wheels(raw)


@pytest.mark.parametrize("name", ["cpython.tar.gz", "wheel.whl", "sqlite.zip", "uv.zip"])
def test_reblessed_manifest_cannot_substitute_a_locked_input(tmp_path, monkeypatch, name):
    original = b"reviewed archive"
    spec = {"limit": 64, "hash": "sha256:" + source.digest(original)}
    monkeypatch.setattr(runtime, "app_payload", lambda package: ({}, {}))
    monkeypatch.setattr(runtime, "_inputs", lambda members: ({name: spec}, {}, {}))
    changed = {name: archive.Member(b"substituted archive")}
    output = tmp_path / "runtime.zip"
    pin = archive.write_package(output, {"files": {name: changed[name].record()}}, changed, stored=True)
    with pytest.raises(source.DistributionRefusal, match=f"reviewed input changed: {name}"):
        runtime.verify(tmp_path / "application.zip", output, pin)


def test_refuses_changed_application_bytes_before_processing_manifest(tmp_path):
    app = tmp_path / "application.zip"
    app.write_bytes(b"changed reviewed source")
    with pytest.raises(source.DistributionRefusal, match="application ZIP differs"):
        runtime.app_payload(app)


def test_refuses_foreign_installation_prefix_before_materializing(tmp_path):
    root = tmp_path / ".hermes" / "engine"
    root.mkdir(parents=True)
    with pytest.raises(source.DistributionRefusal, match="existing product or peer root"):
        runtime.stage(tmp_path / "application.zip", tmp_path / "runtime.zip", "1" * 64, root)
    assert not list(root.iterdir())


def test_native_audit_checks_each_path_with_the_same_basename(tmp_path, monkeypatch):
    from scripts.elnox_winengine import acceptance

    stage = tmp_path / "stage"
    stage.mkdir()
    approved = stage / "extension.pyd"
    approved.write_bytes(b"reviewed image")
    foreign = tmp_path / approved.name
    foreign.write_bytes(b"unreviewed image")
    host_record = tmp_path / "host.json"
    host_record.write_text("{}", encoding="utf-8")
    monkeypatch.setenv("SystemRoot", str(tmp_path / "Windows"))
    monkeypatch.setenv("ProgramData", str(tmp_path / "ProgramData"))
    images = {approved.name: {"sha256": source.digest(approved.read_bytes())}}

    with pytest.raises(RuntimeError, match="unexpected native module"):
        acceptance.windows_libraries([str(foreign), str(approved)], stage, host_record, images)


def test_native_audit_limits_host_record_to_exact_defender_path_and_digest(tmp_path, monkeypatch):
    from scripts.elnox_winengine import acceptance

    system = tmp_path / "Windows"
    program_data = tmp_path / "ProgramData"
    defender = program_data / "Microsoft/Windows Defender/Platform/defender-version/MpOav.dll"
    other = defender.with_name("another.dll")
    windows_temp = system / "Temp" / defender.name
    nested_system = system / "System32" / "Tasks" / defender.name
    for path in (defender, other, windows_temp, nested_system):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"fixture image")
    monkeypatch.setenv("SystemRoot", str(system))
    monkeypatch.setenv("ProgramData", str(program_data))
    pin = source.digest(b"fixture image")
    host_record = tmp_path / "host.json"
    host_record.write_bytes(source.canonical_json({str(path): pin for path in (defender, other, windows_temp, nested_system)}))

    assert acceptance.windows_libraries([str(defender)], tmp_path / "stage", host_record, {}) == {str(defender): pin}
    for path in (other, windows_temp, nested_system):
        with pytest.raises(RuntimeError, match="unexpected native module"):
            acceptance.windows_libraries([str(path)], tmp_path / "stage", host_record, {})
    defender.write_bytes(b"changed fixture image")
    with pytest.raises(RuntimeError, match="unexpected native module"):
        acceptance.windows_libraries([str(defender)], tmp_path / "stage", host_record, {})
