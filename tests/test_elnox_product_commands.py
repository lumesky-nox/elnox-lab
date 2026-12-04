"""Exercise command discovery and admission through disposable Linux executables."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import runpy
import shutil
import subprocess

import pytest


pytestmark = pytest.mark.platforms("linux")
_PROVISIONER = Path(__file__).resolve().parents[1] / "docs/internal/fixtures/packaged_bootstrap.py"


@pytest.fixture
def package(tmp_path):
    # Spaces in the fixture path exercise quoting of the code and launcher roots.
    parent = tmp_path / "coinstall fixture"
    parent.mkdir()
    bundle = runpy.run_path(str(_PROVISIONER))["provision_commands"](parent)
    peer = parent / "hermes-peer"
    (peer / "profiles" / "worker").mkdir(parents=True)
    (peer / "profiles" / "worker" / "SOUL.md").write_text("Peer persona\n", encoding="utf-8")
    for name in ("hermes_bootstrap.py", "hermes_cli.py", "acp_adapter.py"):
        (bundle / "code" / name).write_text("raise AssertionError('unexpected startup')\n", encoding="utf-8")
    return bundle, peer


def _command(package, name, *args):
    bundle, peer = package
    bin_dir = str(bundle / "bin")
    launcher = shutil.which(name, path=bin_dir)
    assert launcher is not None
    return subprocess.run(
        [launcher, *args], cwd=peer,
        env={"PATH": bin_dir, "HOME": str(peer), "HERMES_HOME": str(peer),
             "HERMES_RUNTIME_DIR": str(peer / "run"), "PYTHONPATH": str(peer)},
        capture_output=True, text=True, check=False, timeout=15,
    )


@pytest.mark.parametrize("name", ["elnox", "elnox-acp"])
def test_packaged_help_and_version_are_read_only(package, name):
    bundle, _ = package
    before = set(bundle.rglob("*"))
    assert shutil.which("hermes", path=str(bundle / "bin")) is None
    for flag, expected in (("--help", f"usage: {name} "), ("-V", f"{name} development build")):
        result = _command(package, name, flag)
        assert result.returncode == 0, result.stderr
        assert result.stdout.startswith(expected)
    assert set(bundle.rglob("*")) == before


def test_concurrent_commands_select_owned_profiles_from_a_foreign_cwd(package):
    bundle, peer = package
    before = {path: path.read_bytes() for path in peer.rglob("*") if path.is_file()}
    with ThreadPoolExecutor(max_workers=2) as worker:
        cli = worker.submit(_command, package, "elnox", "status", "-p", "worker")
        acp = worker.submit(_command, package, "elnox-acp", "--profile", "default", "status")
        for result, profile in ((cli.result(), "worker"), (acp.result(), "default")):
            assert result.returncode == 0, result.stderr
            status = json.loads(result.stdout)
            assert status["identity"]["product"] == "elnox"
            assert status["profile"] == profile
            assert Path(status["profile_home"]).is_relative_to(bundle / ".elnox")
            assert status["runtime_root"] == str(bundle / "runtime")
    assert {path: path.read_bytes() for path in peer.rglob("*") if path.is_file()} == before
    assert not (bundle / "runtime").exists()


def test_conflicts_and_pending_recovery_refuse_without_writing(package):
    bundle, peer = package
    receipt = bundle / "code" / ".elnox-install.json"
    record = json.loads(receipt.read_text(encoding="utf-8"))
    receipt.write_text(json.dumps({**record, "data_root": str(peer)}), encoding="utf-8")
    conflict = _command(package, "elnox", "status")
    assert conflict.returncode == 1 and conflict.stdout == ""
    assert "no verified installation owner" in conflict.stderr

    peer_info = peer.stat()
    directories = {**record["directories"], str(peer): [peer_info.st_dev, peer_info.st_ino]}
    receipt.write_text(json.dumps({**record, "data_root": str(peer), "directories": directories}), encoding="utf-8")
    conflict = _command(package, "elnox", "status")
    assert conflict.returncode == 1 and conflict.stdout == ""
    assert "overlaps a foreign root" in conflict.stderr

    receipt.write_text(json.dumps(record), encoding="utf-8")
    update = bundle / "code" / ".hermes-update-zip-swap"
    update.write_text("pending synthetic update", encoding="utf-8")
    refused = _command(package, "elnox-acp", "--version")
    assert refused.returncode == 1 and refused.stdout == ""
    assert "interrupted archive update" in refused.stderr
    assert update.read_text(encoding="utf-8") == "pending synthetic update"


def test_unknown_commands_cannot_fall_through_to_inherited_cli(package):
    refused = _command(package, "elnox", "uninstall")
    assert refused.returncode == 2 and refused.stdout == ""
    assert "invalid choice" in refused.stderr


def test_four_agent_package_status_refuses_missing_home_from_hermes_directory(tmp_path):
    parent = tmp_path / "four agent install"
    parent.mkdir()
    bundle = runpy.run_path(str(_PROVISIONER))["provision_commands"](parent, default_agents=True)
    peer = parent / "hermes-peer"
    peer_morphy = peer / "profiles" / "morphy"
    peer_morphy.mkdir(parents=True)
    peer_soul = peer_morphy / "SOUL.md"
    peer_soul.write_text("Local Hermes profile\n", encoding="utf-8")
    root = bundle / ".elnox"
    profiles = root / "profiles"

    def selected(*args):
        result = _command((bundle, peer), "elnox", "status", *args)
        assert result.returncode == 0, result.stderr
        return json.loads(result.stdout)["profile"]

    assert {path.name for path in profiles.iterdir()} == {"fenko", "scout", "echo", "null"}
    assert selected() == "fenko"
    assert selected("-p", "scout") == "scout"
    assert selected("-p", "default") == "fenko"

    marker = profiles / "fenko" / ".elnox-disabled"
    marker.touch(mode=0o600)
    disabled = _command((bundle, peer), "elnox", "status")
    assert disabled.returncode == 1 and "permanent home agent is disabled" in disabled.stderr
    marker.unlink()
    assert selected() == "fenko"
    (profiles / "fenko").rename(profiles / "previous-home")
    (profiles / "fenko").mkdir()
    replaced = _command((bundle, peer), "elnox", "status", "-p", "scout")
    assert replaced.returncode == 1 and "directory changed" in replaced.stderr
    assert peer_soul.read_text(encoding="utf-8") == "Local Hermes profile\n"
    assert not (bundle / "runtime").exists()
