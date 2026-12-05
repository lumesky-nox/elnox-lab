"""The inherited updater refuses elnox before touching checkout or profile state."""

import argparse
from pathlib import Path
import subprocess
import sys
from unittest.mock import Mock

import pytest

from hermes_cli import source_check, steward, update_contract


def _git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, text=True, check=True,
    ).stdout.strip()


@pytest.fixture
def local_checkout(tmp_path):
    remote = tmp_path / "remote"
    remote.mkdir()
    _git(remote, "init", "-b", "main")
    _git(remote, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
         "commit", "--allow-empty", "-m", "base")
    root = tmp_path / "checkout"
    _git(tmp_path, "clone", str(remote), str(root))
    return root, remote


@pytest.mark.parametrize("revision", ["clean", "dirty", "diverged", "interrupted"])
def test_source_update_refuses_before_retargeting_or_recovery(local_checkout, tmp_path, monkeypatch, revision):
    from hermes_cli import main, update_cmd, update_owning_install

    root, remote = local_checkout
    (root / "elnox_bootstrap.py").touch()
    (root / "elnox_provision.py").touch()
    _git(root, "remote", "add", "upstream", str(remote))
    if revision == "dirty":
        (root / "local-work").write_text("keep", encoding="utf-8")
    if revision == "diverged":
        for repo in (root, remote):
            _git(repo, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "--allow-empty", "-m", str(repo))
    if revision == "interrupted":
        (root / ".git" / "index.lock").touch()
    state = (_git(root, "rev-parse", "HEAD"), _git(root, "status", "--porcelain"),
             _git(root, "config", "--local", "--list"), (root / ".git" / "index.lock").exists())
    monkeypatch.setattr(main, "PROJECT_ROOT", root)
    retarget = Mock(side_effect=AssertionError("an elnox invocation must not retarget another install"))
    monkeypatch.setattr(update_owning_install, "owning_install_root", retarget)
    for command in (main.cmd_update, update_cmd._cmd_update_impl):
        with pytest.raises(SystemExit) as refused:
            if command is main.cmd_update:
                command(argparse.Namespace(channel="stable"))
            else:
                command(argparse.Namespace(channel="stable"), gateway_mode=False)
        assert refused.value.code == 2
    retarget.assert_not_called()
    assert (_git(root, "rev-parse", "HEAD"), _git(root, "status", "--porcelain"),
            _git(root, "config", "--local", "--list"), (root / ".git" / "index.lock").exists()) == state

    probe = source_check.check_for_updates(install_root=root, home=tmp_path / "unused-home", force=True)
    assert probe["reason"] == "elnox-channel-unapproved"
    assert probe["supported"] is False
    assert not (tmp_path / "unused-home").exists()


@pytest.mark.parametrize("url", [
    "https://github.com/lumesky-nox/elnox-lab.git",
    "git@github.com:Lumesky-Nox/elnox-lab",
    "ssh://git@github.com/lumesky-nox/elnox.git/",
])
def test_repository_identity_refuses_without_contacting_the_remote(local_checkout, monkeypatch, url):
    root, remote = local_checkout
    _git(root, "remote", "set-url", "origin", url)
    _git(root, "config", f"url.{remote}.insteadOf", url)
    monkeypatch.setenv("GIT_DIR", str(remote / ".git"))
    assert update_contract.evaluate_update_admission(root).code == "elnox-channel-unapproved"
    assert not (root / ".git" / "FETCH_HEAD").exists()


def test_desktop_probe_channel_change_leaves_the_profile_unmodified(tmp_path, monkeypatch, capsys):
    import json

    root = tmp_path / "install"
    root.mkdir()
    # An incomplete receipt still excludes the inherited updater.
    (root / ".elnox-install.json").write_text("{", encoding="utf-8")
    home = tmp_path / "profile"
    monkeypatch.setattr(sys, "argv", ["source_check", "--install-root", str(root), "--home", str(home),
                                    "--set-channel", "stable"])
    source_check.main()
    status = json.loads(capsys.readouterr().out)
    assert status["reason"] == "elnox-channel-unapproved"
    assert status["channelSelectable"] is False
    assert not home.exists()


def test_hermes_checkout_remains_eligible(local_checkout, monkeypatch):
    root, _ = local_checkout
    monkeypatch.setattr("hermes_cli.image_provenance.read_image_provenance", lambda: None)
    monkeypatch.setattr("hermes_cli.config.detect_install_method", lambda _root: "source")
    assert not steward.is_elnox_distribution(root)
    assert update_contract.evaluate_update_admission(root) is None


def test_stock_update_cannot_retarget_into_an_elnox_install(local_checkout, tmp_path, monkeypatch):
    from hermes_cli import update_owning_install

    root, _ = local_checkout
    owner = tmp_path / "owner"
    owner.mkdir()
    (owner / ".elnox-install.json").touch()
    monkeypatch.setattr(update_owning_install, "owning_install_root", lambda _root: owner)
    launch = Mock(side_effect=AssertionError("an elnox owner must refuse before launch"))
    monkeypatch.setattr(update_owning_install.subprocess, "call", launch)
    with pytest.raises(SystemExit) as refused:
        update_owning_install.retarget_to_owning_install(root)
    assert refused.value.code == 2
    launch.assert_not_called()
