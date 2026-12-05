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
