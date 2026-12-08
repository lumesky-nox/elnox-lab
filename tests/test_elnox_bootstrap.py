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


@pytest.fixture
def seeded_agents(installation):
    base, _, _, receipt, _ = installation
    data = base / ".elnox"
    defaults = ["morphy", "echo", "scout", "forge"]
    for name in defaults:
        (data / "profiles" / name).mkdir()
    (data / "active_profile").unlink()
    marker = data / ".elnox-default-agents.json"
    marker.write_text(json.dumps({
        "version": 1, "product": "elnox", "principal": receipt["principal"],
        "installation_id": receipt["installation_id"], "data_root": str(data),
        "data_identity": _identity(data), "defaults": defaults,
    }), encoding="utf-8")
    return data, marker


def _assert_profile(launch, *args, profile, home):
    result = launch(*args)
    assert result.returncode == 0, result.stderr
    context = json.loads(result.stdout)
    assert context["profile"] == profile
    assert context["profile_home"] == str(home)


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


def test_seeded_morphy_main_preserves_explicit_sticky_and_supervised_selection(installation, seeded_agents):
    _, _, _, _, launch = installation
    data, marker = seeded_agents
    profiles = data / "profiles"
    before = marker.read_bytes()
    for surface in ("cli", "acp", "desktop"):
        _assert_profile(launch, surface, profile="morphy", home=profiles / "morphy")
        _assert_profile(launch, surface, "--profile", "default", profile="default", home=data)
    (data / "active_profile").write_text("echo\n", encoding="utf-8")
    _assert_profile(launch, "cli", profile="echo", home=profiles / "echo")
    _assert_profile(launch, "cli", "--profile", "forge", profile="forge", home=profiles / "forge")
    _assert_profile(launch, "acp", profile="echo", home=profiles / "echo")
    _assert_profile(launch, "gateway", profile="pinned", home=profiles / "pinned")
    assert marker.read_bytes() == before


@pytest.mark.parametrize("change", ["remove", "disable"])
def test_unavailable_morphy_falls_back_only_for_implicit_main(installation, seeded_agents, change):
    _, _, _, _, launch = installation
    data, _ = seeded_agents
    morphy = data / "profiles" / "morphy"
    (data / "active_profile").write_text("morphy\n", encoding="utf-8")
    if change == "remove":
        morphy.rmdir()
        error = "required directory is missing"
    else:
        (morphy / ".elnox-disabled").touch(mode=0o600)
        error = "profile 'morphy' is disabled"
    before = set(data.rglob("*"))
    for surface in ("cli", "acp", "desktop"):
        _assert_profile(launch, surface, profile="default", home=data)
        result = launch(surface, "--profile", "morphy")
        assert result.returncode == 1 and error in result.stderr
    assert set(data.rglob("*")) == before
    assert (data / "active_profile").read_bytes() == b"morphy\n"


def test_disabled_profile_remains_disabled_after_rename(installation, seeded_agents):
    _, _, receipt, install_record, launch = installation
    data, _ = seeded_agents
    echo = data / "profiles" / "echo"
    marker = echo / ".elnox-disabled"
    marker.touch(mode=0o600)
    install_record["gateway_profile"] = "echo"
    receipt.write_text(json.dumps(install_record), encoding="utf-8")
    for args in (("cli", "--profile", "echo"), ("gateway",)):
        result = launch(*args)
        assert result.returncode == 1 and "profile 'echo' is disabled" in result.stderr
    renamed = echo.rename(echo.with_name("personal-review"))
    result = launch("cli", "--profile", renamed.name)
    assert result.returncode == 1 and "profile 'personal-review' is disabled" in result.stderr
    renamed.joinpath(marker.name).unlink()
    _assert_profile(launch, "cli", "--profile", renamed.name, profile=renamed.name, home=renamed)


@pytest.mark.parametrize(("key", "value"), [
    ("product", "hermes"), ("principal", "uid:foreign"), ("installation_id", "foreign"),
    ("data_root", "/foreign"), ("data_identity", [0, 1]),
])
def test_default_agent_marker_is_bound_to_receipt_and_root(installation, seeded_agents, key, value):
    _, _, _, _, launch = installation
    _, marker = seeded_agents
    record = json.loads(marker.read_text(encoding="utf-8"))
    record[key] = value
    marker.write_text(json.dumps(record), encoding="utf-8")
    result = launch("cli")
    assert result.returncode == 1 and "default agent record" in result.stderr
    assert result.stdout == ""


@pytest.mark.parametrize("kind", ["redirected-profile", "dangling-profile", "linked-disable", "public-disable"])
def test_unsafe_morphy_is_refused_instead_of_falling_back(installation, seeded_agents, kind):
    _, _, _, _, launch = installation
    data, _ = seeded_agents
    morphy = data / "profiles" / "morphy"
    disabled = morphy / ".elnox-disabled"
    if kind.endswith("-profile"):
        morphy.rmdir()
        target = "research" if kind == "redirected-profile" else "absent"
        morphy.symlink_to(morphy.with_name(target), target_is_directory=True)
    elif kind == "linked-disable":
        disabled.symlink_to(data / "absent")
    else:
        disabled.touch(mode=0o644)
        disabled.chmod(0o644)
    result = launch("cli")
    assert result.returncode == 1 and "bootstrap refused" in result.stderr
    assert result.stdout == ""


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

    def replace_with_fifo():
        receipt.unlink()
        os.mkfifo(receipt)

    corruptions = {
        "symlink": lambda: receipt.symlink_to(receipt.rename(base / "receipt")),
        "hardlink": lambda: os.link(receipt, base / "alias"),
        "writable": lambda: receipt.chmod(0o666),
        "missing": receipt.unlink,
        "fifo": replace_with_fifo,
    }
    corruptions[kind]()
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
