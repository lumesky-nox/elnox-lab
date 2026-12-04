"""Exercise the installed desktop admission launcher before any Electron startup."""

import json
from pathlib import Path
import subprocess

import pytest


pytestmark = pytest.mark.platforms("linux")
SOURCE = Path(__file__).resolve().parents[1]


@pytest.fixture
def installed(tmp_path):
    prefix = tmp_path / "desktop-install"
    peer = tmp_path / "hermes-peer"
    peer.mkdir()
    (peer / "config.yaml").write_text("fixture: keep\n", encoding="utf-8")
    result = subprocess.run([SOURCE / "scripts/install-elnox", "--prefix", prefix, "--foreign-root", peer],
                            cwd=peer, text=True, capture_output=True, check=False, timeout=20)
    assert result.returncode == 0, result.stderr
    return prefix, peer


def _launch(installed):
    prefix, peer = installed
    return subprocess.run(
        [prefix / "bin" / "elnox-desktop"], cwd=peer, text=True, capture_output=True, check=False, timeout=20,
        env={"HOME": str(peer), "HERMES_HOME": str(peer), "HERMES_RUNTIME_DIR": str(peer),
             "HERMES_SHARED_AUTH_DIR": str(peer), "HERMES_DESKTOP_USER_DATA": str(peer)},
    )


def test_repeated_desktop_admission_uses_only_installation_paths(installed):
    prefix, peer = installed
    before = set(prefix.rglob("*"))
    for _ in range(2):
        result = _launch(installed)
        assert result.returncode == 0, result.stderr
        context = json.loads(result.stdout)
        assert context["profile"] == "morphy"
        assert context["data_root"] == str(prefix / ".elnox")
        assert context["runtime_root"] == str(prefix / "runtime")
        assert context["desktop_user_data"] == str(prefix / "desktop-state")
        assert context["shared_auth_dir"] == str(prefix / ".elnox" / "shared")
    assert set(prefix.rglob("*")) == before
    assert (peer / "config.yaml").read_text() == "fixture: keep\n"


@pytest.mark.parametrize("case", ("missing", "foreign", "interrupted", "changed-resolver", "unowned-state", "redirect"))
def test_desktop_refuses_unverifiable_state_before_admission(installed, case):
    prefix, peer = installed
    code = prefix / "code"
    receipt = code / ".elnox-install.json"
    match case:
        case "missing":
            receipt.unlink()
        case "foreign":
            record = json.loads(receipt.read_bytes())
            receipt.write_text(json.dumps({**record, "principal": "uid:foreign"}))
        case "interrupted":
            (code / ".hermes-update-zip-swap").touch()
        case "changed-resolver":
            (code / "product_ownership.py").write_text("raise AssertionError('unchecked resolver executed')\n")
        case "unowned-state":
            (prefix / "desktop-state").mkdir(mode=0o700)
        case "redirect":
            (prefix / "desktop-state").symlink_to(peer, target_is_directory=True)
    before = set(prefix.rglob("*"))
    result = _launch(installed)
    assert result.returncode == 1 and not result.stdout
    assert "bootstrap refused" in result.stderr and "unchecked resolver executed" not in result.stderr
    assert set(prefix.rglob("*")) == before
    assert (peer / "config.yaml").read_text() == "fixture: keep\n"
