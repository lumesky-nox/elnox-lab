"""Policy checks for the disposable Linux runtime verifier."""

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest


_FIXTURE = Path(__file__).resolve().parent.parent / "docs/internal/fixtures/runtime_verification.py"


@pytest.fixture
def harness():
    spec = importlib.util.spec_from_file_location("elnox_runtime_fixture", _FIXTURE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("change", ["file", "mode", "add", "remove", "inventory"])
def test_staged_package_integrity(harness, tmp_path, change):
    original = tmp_path / "source.py"
    original.write_text("fixture only", encoding="utf-8")
    raw = json.dumps(harness._inventory(tmp_path)).encode()
    inventory = tmp_path / harness.MANIFEST
    inventory.write_bytes(raw)
    digest = hashlib.sha256(raw).hexdigest()
    harness._verify_inventory(tmp_path, digest)
    mutations = {
        "file": lambda: original.write_text("changed fixture", encoding="utf-8"),
        "mode": lambda: original.chmod(original.stat().st_mode ^ 0o100),
        "add": (tmp_path / "unexpected").touch,
        "remove": original.unlink,
        "inventory": lambda: inventory.write_bytes(raw + b" "),
    }
    mutations[change]()
    with pytest.raises(harness.VerificationError, match="inventory"):
        harness._verify_inventory(tmp_path, digest)


@pytest.mark.platforms("linux")
def test_staged_package_refuses_escaping_link(harness, tmp_path):
    root = tmp_path / "package"
    root.mkdir()
    (tmp_path / "foreign").touch()
    (root / "link").symlink_to("../foreign")
    with pytest.raises(harness.VerificationError, match="escapes"):
        harness._inventory(root)


@pytest.mark.parametrize("event,args", [
    ("open", ("fixture", None, os.O_WRONLY)), ("sqlite3.connect", ("state.db",)),
    ("socket.connect", ()), ("socket.getaddrinfo", ()), ("subprocess.Popen", ()),
    ("os.system", ()), ("os.exec", ()), ("os.posix_spawn", ()),
])
def test_python_audit_refuses_mutating_or_external_operations(harness, event, args):
    with pytest.raises(PermissionError, match="runtime verification blocked"):
        harness._deny_side_effects(event, args)


@pytest.mark.platforms("linux")
def test_worker_refuses_host_namespaces_before_app_import(harness, tmp_path):
    entry = tmp_path / "verification.py"
    entry.write_bytes(_FIXTURE.read_bytes())
    # Missing inventory and application files make a later refusal distinguishable.
    result = subprocess.run(
        [sys.executable, "-I", "-S", "-B", str(entry), "cli", "--worker",
         "missing-inventory", harness._namespace_identity()],
        capture_output=True, text=True, check=False, timeout=10,
    )
    assert result.returncode == 1
    assert "must use private mount, PID and network namespaces" in result.stderr
    assert "admitted" not in result.stdout


@pytest.mark.platforms("linux")
def test_only_desktop_gets_disposable_writable_mounts(harness, tmp_path):
    package = tmp_path / "package"
    state = tmp_path / "state"
    python = harness._sandbox_command(package, [])
    desktop = harness._sandbox_command(package, [], desktop_state=state)

    assert "--disable-userns" in python and "--disable-userns" not in desktop
    assert "--bind" not in python and "--tmpfs" not in python
    binding = desktop.index("--bind")
    assert desktop[binding + 1:binding + 3] == [str(state), str(package / "desktop-state")]
    assert desktop.count("--bind") == 1
    scratch_paths = [desktop[i + 1] for i, word in enumerate(desktop) if word == "--tmpfs"]
    assert scratch_paths == ["/proc/sys", "/proc/irq", "/proc/bus", "/tmp", "/dev/shm"]
    for path in scratch_paths[:3]:
        mask = desktop.index(path)
        assert desktop[mask + 1:mask + 3] == ["--remount-ro", path]
    sysrq = desktop.index("/proc/sysrq-trigger")
    assert desktop[sysrq - 2:sysrq] == ["--ro-bind", "/dev/null"]
    package_mount = desktop.index(str(package))
    assert desktop[package_mount - 1:package_mount + 2] == ["--ro-bind", str(package), str(package)]
    assert desktop.index("/tmp") < package_mount
