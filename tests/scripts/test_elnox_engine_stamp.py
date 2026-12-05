"""The elnox packaging stamp supplies the engine version without granting update authority."""

import json

import pytest

from hermes_cli import plugins_manifest, steward, version_info
from scripts.elnox_dist import engine_stamp, source
from tests.scripts.test_elnox_source_package import commit, make_repository


def test_staged_engine_stamp_drives_inherited_plugin_version_checks(tmp_path, monkeypatch):
    repo = make_repository(tmp_path)
    revision = commit(repo)
    monkeypatch.setattr(engine_stamp, "IMPORT", revision)
    output = tmp_path / "install-stamp.json"
    pin = engine_stamp.write(repo, revision, output)

    stamp = json.loads(output.read_bytes())
    assert source.digest(output.read_bytes()) == pin
    assert stamp["commit"] == revision
    assert stamp["engineProvenance"]["commit"] == engine_stamp.HERMES_COMMIT
    assert stamp["tag"] is None and stamp["updateMechanism"] == "external"
    assert steward.is_elnox_distribution(tmp_path)

    monkeypatch.setattr(version_info, "_cached_version_info", None)
    monkeypatch.setattr(version_info, "_resolve_stamp_file", lambda: output)
    assert version_info.get_version_info().derived_version == stamp["displayVersion"]
    assert stamp["displayVersion"].startswith("elnox development")
    assert plugins_manifest.running_hermes_version() == engine_stamp.HERMES_VERSION
    assert plugins_manifest.requires_hermes_error({"requires_hermes": f">={engine_stamp.HERMES_VERSION}"}) is None
    assert plugins_manifest.requires_hermes_error({"requires_hermes": f">{engine_stamp.HERMES_VERSION}"})

    with pytest.raises(source.DistributionRefusal, match="unused output"):
        engine_stamp.write(repo, revision, output)
    assert source.digest(output.read_bytes()) == pin


def test_stamp_refuses_source_outside_the_reviewed_engine_lineage(tmp_path, monkeypatch):
    repo = make_repository(tmp_path)
    before = commit(repo)
    (repo / "SOUL.md").write_text("reviewed snapshot", encoding="utf-8")
    monkeypatch.setattr(engine_stamp, "IMPORT", commit(repo))
    output = tmp_path / "install-stamp.json"

    with pytest.raises(source.DistributionRefusal, match="does not descend"):
        engine_stamp.write(repo, before, output)
    assert not output.exists()
