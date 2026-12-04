"""Exercise one-time default agent provisioning in disposable package installs."""

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
from select import select
import shutil
import subprocess
import sys

import pytest

import elnox_provision
from elnox_bootstrap import BootstrapRefusal
from hermes_yaml import safe_load


pytestmark = pytest.mark.platforms("linux")
SOURCE = Path(__file__).resolve().parents[1]
DEFAULTS = {"fenko": "Fenko", "scout": "scout", "echo": "echo", "null": "null"}


def _identity(path):
    info = path.stat()
    return [info.st_dev, info.st_ino]


def _store_receipt(code, record):
    receipt = code / ".elnox-install.json"
    receipt.write_text(json.dumps(record), encoding="utf-8")
    receipt.chmod(0o600)
    return receipt


@pytest.fixture
def package(tmp_path):
    base = tmp_path.resolve() / "package"
    base.mkdir(mode=0o700)
    code = base / "code"
    code.mkdir(mode=0o700)
    shutil.copyfile(SOURCE / "SOUL.md", code / "SOUL.md")
    record = {
        "version": 1, "product": "elnox", "principal": f"uid:{os.getuid()}",
        "installation_id": "fixture-install", "code_root": str(code),
        "account_data_base": str(base), "runtime_root": str(base / "runtime"),
        "desktop_user_data": str(base / "desktop"),
        "directories": {str(code): _identity(code)},
        "foreign_roots": [str(base / "other-installation")],
    }
    receipt = _store_receipt(code, record)
    return code, base / ".elnox", receipt, record


def _run_provision(code, prelude="", *, stdin=None, pass_fds=()):
    command = f"""
import os
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[1])
import elnox_provision
{prelude}
print(elnox_provision.provision_default_agents(Path(sys.argv[2])))
"""
    return subprocess.run(
        [sys.executable, "-I", "-S", "-B", "-c", command, str(SOURCE), str(code)],
        cwd=code.parent, env={"HERMES_DISABLE_LAZY_INSTALLS": "1"}, stdin=stdin,
        pass_fds=pass_fds, capture_output=True, text=True, timeout=15, check=False,
    )


def _profile_names(root):
    return {path.name for path in (root / "profiles").iterdir()}


def test_fresh_package_provisions_exact_default_agents(package):
    code, root, receipt, record = package
    assert elnox_provision.provision_default_agents(code) == "provisioned"
    assert _profile_names(root) == DEFAULTS.keys()
    assert json.loads(receipt.read_bytes()) == {
        **record, "directories": {**record["directories"], str(root): _identity(root)},
    }
    assert (root / "profiles/fenko/SOUL.md").read_bytes() == (code / "SOUL.md").read_bytes()
    marker = json.loads((root / ".elnox-default-agents.json").read_bytes())
    assert marker["defaults"] == list(DEFAULTS)
    assert marker["home_identity"] == _identity(root / "profiles/fenko")
    assert not (root / "SOUL.md").exists()
    for name, display in DEFAULTS.items():
        profile = root / "profiles" / name
        metadata = safe_load((profile / "profile.yaml").read_bytes())
        config = safe_load((profile / "config.yaml").read_bytes())
        assert metadata["display_name"] == display
        assert (profile / ".env").read_bytes() == b""
        assert config["model"] == {"provider": "auto", "default": ""}
        assert config["platform_toolsets"] == {"cli": [], "acp": []}
        assert config["agent"] == {"coding_context": "off", "disabled_toolsets": ["project", "x_search"]}
        assert config["gateway"]["standalone"] is True
        if name != "fenko":
            assert (profile / "SOUL.md").read_text().startswith(f"You are {name},")
        if name == "scout":
            assert config["elnox"]["research_modes"] == {"quick": {}, "deep": {}}
        else:
            assert "elnox" not in config


def test_repeated_provisioning_preserves_profile_changes(package, monkeypatch):
    code, root, receipt, _ = package
    base = root.parent
    other_home = base / ".hermes"
    alternate = base / "other-installation"
    for foreign in (other_home, alternate):
        (foreign / "profiles" / "morphy").mkdir(parents=True)
        (foreign / "profiles/morphy/config.yaml").write_text(f"# {foreign.name}\n", encoding="utf-8")
    monkeypatch.setenv("HERMES_HOME", str(other_home))
    monkeypatch.setenv("HERMES_RUNTIME_DIR", str(alternate))
    assert elnox_provision.provision_default_agents(code) == "provisioned"
    profiles = root / "profiles"
    soul = profiles / "fenko/SOUL.md"
    soul.write_text("User persona\n", encoding="utf-8")
    (profiles / "echo").rename(profiles / "review")
    shutil.rmtree(profiles / "scout")
    shutil.copytree(profiles / "null", profiles / "null-copy")
    (profiles / "personal").mkdir()
    (profiles / "personal/config.yaml").write_text("model: custom\n", encoding="utf-8")
    before = {file: (file.read_bytes(), _identity(file)) for file in base.rglob("*") if file.is_file()}
    assert elnox_provision.provision_default_agents(code) == "already-provisioned"
    assert _profile_names(root) == {"fenko", "review", "null", "null-copy", "personal"}
    assert {file: (file.read_bytes(), _identity(file)) for file in base.rglob("*") if file.is_file()} == before
    for foreign in (other_home, alternate):
        assert _profile_names(foreign) == {"morphy"}
        assert (foreign / "profiles/morphy/config.yaml").read_text(encoding="utf-8") == f"# {foreign.name}\n"
    assert json.loads(receipt.read_bytes())["directories"][str(root)] == _identity(root)


def test_concurrent_package_setups_publish_once(package):
    code, root, receipt, _ = package
    readers, writer = os.pipe()
    ready_reader, ready_writer = os.pipe()
    with (os.fdopen(readers, "rb") as start, os.fdopen(writer, "wb") as release,
          os.fdopen(ready_reader, "rb", buffering=0) as ready, os.fdopen(ready_writer, "wb") as report_ready,
          ThreadPoolExecutor(max_workers=3) as pool):
        ready_fd = report_ready.fileno()
        prelude = f"os.write({ready_fd}, b'x')\nsys.stdin.buffer.raw.read(1)"
        calls = [pool.submit(_run_provision, code, prelude, stdin=start, pass_fds=(ready_fd,)) for _ in range(3)]
        for _ in calls:
            assert select([ready], [], [], 10)[0], "provisioning subprocess did not reach the start gate"
            assert ready.read(1) == b"x"
        release.write(b"x" * len(calls))
        release.flush()
        results = [call.result(timeout=20) for call in calls]
    assert all(result.returncode == 0 for result in results), [result.stderr for result in results]
    assert sorted(result.stdout.strip() for result in results) == [
        "already-provisioned", "already-provisioned", "provisioned",
    ]
    assert _profile_names(root) == DEFAULTS.keys()
    assert json.loads(receipt.read_bytes())["directories"][str(root)] == _identity(root)
    assert set(root.parent.iterdir()) == {root, code}


@pytest.mark.parametrize(("boundary", "published", "expected"), [
    ("_stage_agents", False, "provisioned"),
    ("_publish", False, "provisioned"),
    ("_enroll", True, "recovered"),
])
def test_abruptly_interrupted_setup_is_recoverable(package, boundary, published, expected):
    code, root, receipt, record = package
    result = _run_provision(code, f"elnox_provision.{boundary} = lambda *args: os._exit(73)")
    assert result.returncode == 73, result.stderr
    assert json.loads(receipt.read_bytes()) == record
    assert root.exists() == published
    if published:
        assert _profile_names(root) == DEFAULTS.keys()
        original_identity = _identity(root)
        settings = root / "profiles/fenko/config.yaml"
        settings.write_text("model: user-choice\n", encoding="utf-8")
    else:
        assert len(set(root.parent.iterdir()) - {code}) == 1

    assert elnox_provision.provision_default_agents(code) == expected
    assert _profile_names(root) == DEFAULTS.keys()
    assert set(root.parent.iterdir()) == {root, code}
    assert json.loads(receipt.read_bytes())["directories"][str(root)] == _identity(root)
    if published:
        assert _identity(root) == original_identity
        assert settings.read_text(encoding="utf-8") == "model: user-choice\n"


@pytest.mark.parametrize("enrolled", [False, True])
@pytest.mark.parametrize("user_profile", [False, True])
def test_conservative_setup_preserves_existing_roots(package, enrolled, user_profile):
    code, root, receipt, record = package
    root.mkdir(mode=0o700)
    if user_profile:
        (root / "profiles" / "personal").mkdir(parents=True)
        (root / "profiles/personal/config.yaml").write_text("# user settings\n", encoding="utf-8")
    if enrolled:
        record["directories"][str(root)] = _identity(root)
        _store_receipt(code, record)
    paths = set(root.rglob("*"))
    prior_receipt = receipt.read_bytes()
    if enrolled:
        assert elnox_provision.provision_default_agents(code) == "existing-installation"
    else:
        with pytest.raises(BootstrapRefusal, match="no verified installation owner"):
            elnox_provision.provision_default_agents(code)
    assert set(root.rglob("*")) == paths
    assert receipt.read_bytes() == prior_receipt
    if user_profile:
        assert (root / "profiles/personal/config.yaml").read_text(encoding="utf-8") == "# user settings\n"


def test_provisioning_refuses_missing_ownership_evidence(package):
    code, root, receipt, record = package
    receipt.unlink()
    with pytest.raises(FileNotFoundError):
        elnox_provision.provision_default_agents(code)
    assert not root.exists()
    root.mkdir(mode=0o700)
    record["directories"][str(root)] = _identity(root)
    _store_receipt(code, record)
    root.rmdir()
    with pytest.raises(BootstrapRefusal, match="enrolled data root is missing"):
        elnox_provision.provision_default_agents(code)
    assert set(root.parent.iterdir()) == {code}


def test_provisioning_refuses_redirected_root_and_foreign_collision(package):
    code, root, receipt, record = package
    other = root.parent / "other-installation"
    other.mkdir()
    user_file = other / "user-data"
    user_file.write_text("peer contents\n", encoding="utf-8")
    root.symlink_to(other, target_is_directory=True)
    with pytest.raises(BootstrapRefusal):
        elnox_provision.provision_default_agents(code)
    assert root.is_symlink()
    root.unlink()
    record["foreign_roots"].append(str(root))
    _store_receipt(code, record)
    with pytest.raises(BootstrapRefusal, match="overlaps a foreign root"):
        elnox_provision.provision_default_agents(code)
    assert not root.exists()
    assert set(other.iterdir()) == {user_file}
    assert user_file.read_text(encoding="utf-8") == "peer contents\n"
    assert json.loads(receipt.read_bytes()) == record


def test_publication_preserves_an_empty_directory_created_during_setup(package, monkeypatch):
    code, root, receipt, record = package
    publish = elnox_provision._publish
    competing_identity = []

    def create_competing_directory(*args):
        root.mkdir(mode=0o700)
        competing_identity.extend(_identity(root))
        publish(*args)

    monkeypatch.setattr(elnox_provision, "_publish", create_competing_directory)
    with pytest.raises(BootstrapRefusal, match="data root appeared"):
        elnox_provision.provision_default_agents(code)
    assert _identity(root) == competing_identity
    assert not any(root.iterdir())
    assert set(root.parent.iterdir()) == {root, code}
    assert json.loads(receipt.read_bytes()) == record
