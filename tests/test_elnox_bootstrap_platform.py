"""Platform policy tests and disposable native packaged-launch smoke tests."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from elnox_bootstrap import (
    WindowsReceiptError, _validate_windows_handle_path, _verify_windows_acl,
)


_USER = "S-1-5-21-100-200-300-1001"
_PEER = "S-1-5-21-100-200-300-1002"


def test_windows_acl_permits_only_trusted_writers():
    _verify_windows_acl(_USER, _USER, [
        (0, 0x1F01FF, _USER), (0, 0x1F01FF, "S-1-5-18"),
        (0, 0x1F01FF, "S-1-5-32-544"), (0, 0xA01200A9, _PEER),
        (1, 0x1F01FF, _PEER),
    ])


def test_windows_owner_rights_ace_requires_the_verified_owner():
    owner_rights = [(0, 0x1F01FF, "S-1-3-4")]
    _verify_windows_acl(_USER, _USER, owner_rights)
    with pytest.raises(WindowsReceiptError, match="object owner SID differs"):
        _verify_windows_acl(_PEER, _USER, owner_rights)


@pytest.mark.parametrize("mask", [2, 4, 0x10, 0x40, 0x100, 0x10000, 0x40000, 0x80000, 0x40000000, 0x10000000])
def test_windows_acl_refuses_peer_mutation_rights(mask):
    with pytest.raises(WindowsReceiptError, match="foreign SID"):
        _verify_windows_acl(_USER, _USER, [(0, mask, _PEER)])


@pytest.mark.parametrize(("owner", "entries"), [
    (_PEER, []), (_USER, None), (_USER, [(5, 0, _USER)]), (_USER, [(0, 0, "not-a-sid")]),
])
def test_windows_acl_rejects_unknown_ownership(owner, entries):
    with pytest.raises(WindowsReceiptError):
        _verify_windows_acl(owner, _USER, entries)


@pytest.mark.parametrize(("final", "attributes", "links"), [
    ("C:/Elsewhere/receipt", 0, 1), ("C:/Install/receipt", 0x400, 1),
    ("C:/Install/receipt", 0, 2), ("C:/Install/receipt", 0x10, 1),
])
def test_windows_handle_refuses_redirected_or_linked_receipt(final, attributes, links):
    with pytest.raises(WindowsReceiptError):
        _validate_windows_handle_path("C:/Install/receipt", final, attributes, directory=False, links=links)


def test_windows_handle_accepts_canonical_case_and_win32_prefix():
    _validate_windows_handle_path(
        r"C:\Install\Receipt", r"\\?\c:\install\receipt", 0, directory=False, links=1,
    )


@pytest.fixture
def bundle(tmp_path):
    fixture = Path(__file__).resolve().parents[1] / "docs/internal/fixtures/packaged_bootstrap.py"
    spec = importlib.util.spec_from_file_location("elnox_fixture", fixture)
    fixture_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fixture_module)
    return fixture_module.provision(tmp_path.resolve())


def _launch(bundle, surface):
    return subprocess.run(
        [sys.executable, "-I", "-S", "-B", str(bundle / "launch.py"), surface],
        capture_output=True, text=True, timeout=25, check=False,
    )


@pytest.mark.platforms("linux", "macos")
@pytest.mark.parametrize(("surface", "profile"), [
    ("cli", "default"), ("acp", "default"), ("gateway", "worker"), ("desktop", "default"),
])
def test_packaged_launcher_orders_admission_before_payload(bundle, surface, profile):
    marker = bundle / "code" / ".hermes-update-zip-swap"
    marker.write_text("pending", encoding="utf-8")
    result = _launch(bundle, surface)
    assert result.returncode == 1, result.stderr
    assert "interrupted archive update" in result.stderr
    assert not (bundle / "payload.started").exists()
    assert marker.read_text(encoding="utf-8") == "pending"
    marker.unlink()
    result = _launch(bundle, surface)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == {"surface": surface, "profile": profile}
    assert (bundle / "payload.started").read_text(encoding="utf-8") == surface


@pytest.mark.platforms("macos")
def test_native_macos_receipt_acl_denies_admission(bundle):
    receipt = bundle / "code" / ".elnox-install.json"
    subprocess.run(["/bin/chmod", "+a", "everyone allow write", str(receipt)], check=True)
    result = _launch(bundle, "cli")
    assert result.returncode == 1 and "extended ACL" in result.stderr
    assert not (bundle / "payload.started").exists()


@pytest.mark.platforms("windows")
def test_native_windows_bundle_and_foreign_grant(bundle):
    result = _launch(bundle, "desktop")
    assert result.returncode == 0, result.stderr
    (bundle / "payload.started").unlink()
    receipt = bundle / "code" / ".elnox-install.json"
    system = Path(os.environ["SystemRoot"]) / "System32" / "icacls.exe"
    subprocess.run([str(system), str(receipt), "/grant", "*S-1-1-0:(W)"], check=True, capture_output=True)
    result = _launch(bundle, "desktop")
    assert result.returncode == 1 and "foreign SID" in result.stderr
    assert not (bundle / "payload.started").exists()


@pytest.mark.platforms("windows", "macos")
@pytest.mark.parametrize(("options", "message"), [
    (["desktop", "--launch-probe"], "packaged launch probes require verified native platform tests"),
    (["cli", "--product-command", "--", "--help"], "packaged commands require verified native platform tests"),
    (["acp", "--product-command", "--", "--version"], "packaged commands require verified native platform tests"),
])
def test_packaged_launch_remains_disabled_before_receipt_open(tmp_path, options, message):
    import shutil

    source = Path(__file__).resolve().parents[1] / "elnox_bootstrap.py"
    entry = tmp_path / source.name
    shutil.copyfile(source, entry)
    result = subprocess.run(
        [sys.executable, "-I", "-S", "-B", str(entry), *options],
        capture_output=True, text=True, timeout=15, check=False,
    )
    assert result.returncode == 1
    assert message in result.stderr
