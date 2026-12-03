"""Exercise the standalone startup gate using copied entry points and fake installs."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest


SOURCE = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.platforms("linux", "macos")


def _identity(path):
    info = path.stat()
    return [info.st_dev, info.st_ino]


@pytest.fixture
def installation(tmp_path):
    base = tmp_path.resolve()
    code = base / "code"
    code.mkdir()
    for filename in ("elnox_bootstrap.py", "product_ownership.py"):
        shutil.copyfile(SOURCE / filename, code / filename)
    for filename in ("hermes_bootstrap.py", "hermes_cli.py", "gateway.py", "acp_adapter.py"):
        (code / filename).write_text("raise AssertionError('inherited startup imported')\n", encoding="utf-8")
    data = base / ".elnox"
    for name in ("research", "pinned"):
        (data / "profiles" / name).mkdir(parents=True)
    (data / "active_profile").write_text("research\n", encoding="utf-8")
    receipt = code / ".elnox-install.json"
    record = {
        "version": 1, "product": "elnox", "principal": f"uid:{os.getuid()}",
        "installation_id": "fixture-install", "code_root": str(code),
        "account_data_base": str(base), "runtime_root": str(base / "runtime"),
        "desktop_user_data": str(base / "desktop"), "gateway_profile": "pinned",
        "directories": {str(path): _identity(path) for path in (code, data)},
        "foreign_roots": [str(base / "other-product")],
    }

    def launch(*args, env=None, flags=("-I", "-S", "-B")):
        return subprocess.run(
            [sys.executable, *flags, str(code / "elnox_bootstrap.py"), *args],
            cwd=base, env={} if env is None else env, capture_output=True, text=True, timeout=15,
            check=False,
        )

    receipt.write_text(json.dumps(record), encoding="utf-8")
    return base, code, receipt, record, launch


@pytest.mark.parametrize(("args", "profile"), [
    (("cli",), "research"), (("cli", "--profile", "default"), "default"),
    (("acp",), "default"), (("acp", "--profile", "research"), "research"),
    (("gateway",), "pinned"), (("gateway", "--profile", "pinned"), "pinned"),
    (("desktop",), "default"), (("desktop", "--profile", "research"), "research"),
])
def test_surface_selection_with_scrubbed_environment(installation, args, profile):
    base, _, _, _, launch = installation
    before = set(base.rglob("*"))
    for env in ({}, {"HERMES_HOME": str(base / ".hermes"), "HERMES_SHARED_AUTH_DIR": "/foreign",
                     "HERMES_RUNTIME_DIR": "/foreign", "PYTHONPATH": str(base / "other-product")}):
        result = launch(*args, env=env)
        assert result.returncode == 0, result.stderr
        context = json.loads(result.stdout)
        assert context["identity"]["product"] == "elnox"
        assert context["profile"] == profile
        assert context["data_root"] == str(base / ".elnox")
        assert context["runtime_root"] == str(base / "runtime")
        assert context["desktop_user_data"] == str(base / "desktop")
    assert set(base.rglob("*")) == before


def test_gateway_pin_and_missing_profile(installation):
    _, _, _, _, launch = installation
    assert "profile pin" in launch("gateway", "--profile", "research").stderr
    assert "required directory is missing" in launch("acp", "--profile", "missing").stderr


@pytest.mark.parametrize(("key", "value", "error"), [
    ("product", "hermes", "different product or principal"),
    ("principal", "uid:foreign", "different product or principal"),
    ("code_root", "/foreign", "different code root"),
    ("version", True, "unsupported installation receipt version"),
    ("installation_id", "", "requires installation_id"),
])
def test_receipt_binds_product_principal_and_code(installation, key, value, error):
    _, _, receipt, record, launch = installation
    record[key] = value
    receipt.write_text(json.dumps(record), encoding="utf-8")
    result = launch("cli")
    assert result.returncode == 1 and error in result.stderr
    assert result.stdout == ""


@pytest.mark.parametrize("marker", [".git/hermes-update-pull", ".git/hermes-update-pull.claim",
                                    ".hermes-update-zip-swap", ".git/rebase-merge"])
def test_pending_update_is_refused_before_load(installation, marker):
    _, code, _, _, launch = installation
    path = code / marker
    path.parent.mkdir(exist_ok=True)
    path.write_text("fixture marker", encoding="utf-8")
    (code / "product_ownership.py").write_text("raise AssertionError('loaded during update')\n",
                                                encoding="utf-8")
    result = launch("desktop")
    assert result.returncode == 1 and "requires separate review" in result.stderr
    assert path.read_text(encoding="utf-8") == "fixture marker"


@pytest.mark.parametrize("kind", ["symlink", "hardlink", "writable", "missing", "fifo"])
def test_untrusted_receipt(installation, kind):
    base, _, receipt, _, launch = installation
    if kind == "symlink":
        original = receipt.rename(base / "receipt")
        receipt.symlink_to(original)
    elif kind == "hardlink":
        os.link(receipt, base / "alias")
    elif kind == "writable":
        receipt.chmod(0o666)
    elif kind == "missing":
        receipt.unlink()
    else:
        receipt.unlink()
        os.mkfifo(receipt)
    result = launch("cli")
    assert result.returncode == 1 and "bootstrap refused" in result.stderr


def test_replacement_and_foreign_path_are_refused(installation):
    base, _, receipt, record, launch = installation
    record["runtime_root"] = str(base / "other-product" / "nested")
    receipt.write_text(json.dumps(record), encoding="utf-8")
    assert "overlaps a foreign root" in launch("cli").stderr
    record["runtime_root"] = str(base / "runtime")
    receipt.write_text(json.dumps(record), encoding="utf-8")
    data = base / ".elnox"
    data.rename(base / "prior")
    data.mkdir()
    assert "could not be inspected" in launch("cli").stderr


def test_sticky_profile_is_checked_after_root_seed(installation):
    base, _, _, _, launch = installation
    active = base / ".elnox" / "active_profile"
    active.unlink()
    foreign = base / "foreign-profile"
    foreign.write_text("pinned", encoding="utf-8")
    active.symlink_to(foreign)
    result = launch("cli")
    assert result.returncode == 1 and "bootstrap refused" in result.stderr
    assert launch("cli", "--profile", "default").returncode == 0


def test_unisolated_interpreter_refused(installation):
    _, _, _, _, launch = installation
    assert launch("cli", flags=("-B",)).returncode == 2


def test_resolver_symlink_and_linked_git_are_refused(installation):
    base, code, _, _, launch = installation
    module = code / "product_ownership.py"
    displaced = module.rename(base / module.name)
    module.symlink_to(displaced)
    assert launch("cli").returncode == 1
    module.unlink()
    displaced.rename(module)
    (code / ".git").write_text("gitdir: ../outside\n", encoding="utf-8")
    assert "linked Git metadata" in launch("cli").stderr


def test_malformed_and_duplicate_receipt_fields(installation):
    _, _, receipt, _, launch = installation
    for raw in ('{"version": 1, "version": 1}', '{"version":'):
        receipt.write_text(raw, encoding="utf-8")
        result = launch("cli")
        assert result.returncode == 1 and "bootstrap refused" in result.stderr
