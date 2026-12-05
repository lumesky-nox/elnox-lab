"""Synthetic binary identities exercise validation without a publisher or feed."""

import json
from pathlib import Path
import subprocess
import sys

import pytest

from scripts.elnox_dist import identity, source


ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def config():
    return {
        "schema": 1, "product": "elnox", "application_id": "example.fixture.elnox", "executable": "elnox",
        "source": {"repository": "https://github.com/fixture-owner/elnox-test.git", "refs": ["refs/heads/rehearsal"]},
        "channel": {"name": "fixture", "feed": "https://artifact.fixture.example/binary"},
        "provenance": {"upstream_commit": "a6d60eda2aa6d0bf59189a79647ca8e35600a141",
                       "notices": list(source.NOTICES)},
        "packages": {
            "win32-x64": {"format": "msix", "artifact": "elnox-fixture-win-x64.msix", "package_id": "Fixture.elnox",
                         "publisher": "CN=Offline Fixture", "signing": "authenticode", "signing_identity": "test-cert"},
            "darwin-arm64": {"format": "dmg", "artifact": "elnox-fixture-mac-arm64.dmg",
                            "package_id": "example.fixture.elnox", "publisher": "Offline Fixture",
                            "signing": "developer-id-notarization", "signing_identity": "test-developer-id"},
            "linux-x64": {"format": "appimage", "artifact": "elnox-fixture-linux-x64.AppImage", "package_id": "elnox-fixture",
                          "publisher": "Offline Fixture", "signing": "detached-signature", "signing_identity": "test-key"},
        },
    }


def _write_config(config, path):
    contents = source.canonical_json(config)
    path.write_bytes(contents)
    return path, source.digest(contents)


def test_release_config_resolves_independent_consistent_identities(config, tmp_path):
    path, sha = _write_config(config, tmp_path / "config.json")
    selected = identity.validate(path, sha)
    assert selected.product == selected.executable == "elnox"
    assert selected.config_sha256 == sha
    assert {package.target for package in selected.packages} == set(config["packages"])
    assert next(package.package_id for package in selected.packages if package.target.startswith("darwin")) == selected.application_id


@pytest.mark.parametrize(("keys", "value", "message"), [
    (["application_id"], None, "owner-selected application_id"),
    (["application_id"], "com.nousresearch.elnox", "independent"),
    (["source", "repository"], "https://github.com/nousresearch/hermes-agent.git", "independently owned"),
    (["source", "refs"], ["main"], "explicit"),
    (["channel", "feed"], "https://hermes-assets.nousresearch.com/releases", "independent canonical"),
    (["channel", "feed"], "https://artifact.fixture.example/a/../repo", "independent canonical"),
    (["packages", "darwin-arm64", "package_id"], "example.fixture.other", "match elnox"),
    (["packages", "win32-x64", "publisher"], None, "owner-selected publisher"),
    (["packages", "win32-x64", "artifact"], "elnox-elsewhere.zip", "owner-selected artifact"),
    (["packages", "linux-x64", "signing_identity"], None, "owner-selected signing_identity"),
    (["provenance", "notices"], [], "attribution"),
])
def test_release_config_refuses_missing_or_cross_product_values(config, tmp_path, keys, value, message):
    target = config
    for key in keys[:-1]:
        target = target[key]
    target[keys[-1]] = value
    path, pin = _write_config(config, tmp_path / "config.json")
    with pytest.raises(source.DistributionRefusal, match=message):
        identity.validate(path, pin)


def test_configuration_template_keeps_production_fields_unset():
    path = ROOT / "scripts/elnox_dist/identity.template.json"
    with pytest.raises(source.DistributionRefusal, match="owner-selected application_id"):
        identity.validate(path, source.digest(path.read_bytes()))


def test_config_digest_and_selected_target_are_required(config, tmp_path):
    path, pin = _write_config(config, tmp_path / "config.json")
    with pytest.raises(source.DistributionRefusal, match="approved release configuration"):
        identity.validate(path, "1" * 64)
    completed = subprocess.run(
        [sys.executable, "-I", "-S", "-B", str(ROOT / "scripts/elnox_distribution.py"),
         "validate-identity", "--config", str(path), "--config-sha256", pin, "--target", "linux-arm64"],
        capture_output=True, text=True, timeout=15, check=False,
    )
    assert completed.returncode == 2
    assert "requested target has no approved package identity" in completed.stderr
