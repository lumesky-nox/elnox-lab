"""Exercise the installed desktop admission launcher before any Electron startup."""

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import socket
import subprocess
import sys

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


def _enroll(installed):
    prefix, peer = installed
    return subprocess.run(
        [sys.executable, "-I", "-S", "-B", SOURCE / "scripts/install_elnox.py", "--prefix", prefix,
         "--enroll-desktop-state", "--foreign-root", peer],
        cwd=peer, env={"HOME": str(peer)}, text=True, capture_output=True, check=False, timeout=20,
    )


def _lease(installed, fd, operation="--lease-desktop-state", control=None):
    prefix, peer = installed
    return subprocess.run(
        [sys.executable, "-I", "-S", "-B", prefix / "code/elnox_bootstrap.py", "desktop",
         operation, str(fd)],
        cwd=peer, env={}, pass_fds=(fd,), stdin=control, text=True, capture_output=True, check=False, timeout=20,
    )


def test_repeated_desktop_admission_uses_only_installation_paths(installed):
    prefix, peer = installed
    before = set(prefix.rglob("*"))
    for _ in range(2):
        result = _launch(installed)
        assert result.returncode == 0, result.stderr
        context = json.loads(result.stdout)
        assert context["profile"] == "fenko"
        assert context["data_root"] == str(prefix / ".elnox")
        assert context["runtime_root"] == str(prefix / "runtime")
        assert context["desktop_user_data"] == str(prefix / "desktop-state")
        assert context["shared_auth_dir"] == str(prefix / ".elnox" / "shared")
    assert set(prefix.rglob("*")) == before
    assert (peer / "config.yaml").read_text() == "fixture: keep\n"


def test_desktop_launch_config_returns_only_flags_from_the_explicit_admitted_profile(installed):
    prefix, peer = installed
    profile = prefix / ".elnox/profiles/scout"
    config = """desktop:
  ssh_path: unrelated-ssh-setting
  electron_flags: [--ozone-platform=x11]
  renderer_accessibility: yes
model: unrelated-model-setting
"""
    (profile / "config.yaml").write_text(config, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-I", "-S", "-B", prefix / "code/elnox_bootstrap.py", "desktop",
         "--read-desktop-launch-config", "--profile", "scout"],
        cwd=peer, env={"HOME": str(peer), "HERMES_HOME": str(peer), "HERMES_PROFILE": "echo"},
        text=True, capture_output=True, check=False, timeout=20,
    )
    assert result.returncode == 0, result.stderr
    admitted = json.loads(result.stdout)
    assert admitted["profile"] == "scout"
    assert admitted["desktop_launch_yaml"] == "desktop:\n  electron_flags: [--ozone-platform=x11]"
    assert not (prefix / "desktop-state").exists()
    assert (profile / "config.yaml").read_text(encoding="utf-8") == config
    assert (peer / "config.yaml").read_text(encoding="utf-8") == "fixture: keep\n"


def test_published_state_is_enrolled_once_and_preserves_owned_and_peer_files(installed):
    prefix, peer = installed
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(_enroll, (installed, installed)))
    assert all(result.returncode == 0 for result in results), [result.stderr for result in results]
    assert {result.stdout.split()[-1] for result in results} == {
        "(desktop-state-enrolled)", "(desktop-state-already-enrolled)",
    }
    state = prefix / "desktop-state"
    profile_file = state / "Preferences"
    profile_file.write_text("owned preference\n")
    receipt = prefix / "code/.elnox-install.json"
    contents = receipt.read_bytes()
    info = state.stat()
    assert json.loads(contents)["directories"][str(state)] == [info.st_dev, info.st_ino]
    assert info.st_mode & 0o077 == 0
    assert _enroll(installed).returncode == 0
    assert receipt.read_bytes() == contents
    assert profile_file.read_text() == "owned preference\n"
    assert (peer / "config.yaml").read_text() == "fixture: keep\n"


def test_enrollment_recovers_only_its_own_published_state(installed):
    prefix, peer = installed
    code = """
import os, runpy, sys
sys.path.insert(0, sys.argv[1])
import elnox_provision
elnox_provision._enroll = lambda *args: os._exit(73)
sys.argv = sys.argv[2:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""
    stopped = subprocess.run(
        [sys.executable, "-I", "-S", "-B", "-c", code, SOURCE, SOURCE / "scripts/install_elnox.py",
         "--prefix", prefix, "--enroll-desktop-state", "--foreign-root", peer],
        cwd=peer, env={}, text=True, capture_output=True, check=False, timeout=20,
    )
    assert stopped.returncode == 73, stopped.stderr
    state = prefix / "desktop-state"
    inode = state.stat().st_ino
    assert _launch(installed).returncode == 1
    recovered = _enroll(installed)
    assert recovered.returncode == 0, recovered.stderr
    assert state.stat().st_ino == inode
    assert _launch(installed).returncode == 0


def test_refuses_to_adopt_existing_desktop_storage(installed):
    prefix, peer = installed
    state = prefix / "desktop-state"
    state.mkdir(mode=0o700)
    config = state / "Preferences"
    config.write_text("unenrolled state\n")
    receipt = prefix / "code/.elnox-install.json"
    contents = receipt.read_bytes()
    assert _enroll(installed).returncode == 1
    assert receipt.read_bytes() == contents
    assert config.read_text() == "unenrolled state\n"
    assert (peer / "config.yaml").read_text() == "fixture: keep\n"


def test_desktop_enrollment_keeps_an_installation_receipt_with_no_room(installed):
    prefix, _ = installed
    receipt = prefix / "code/.elnox-install.json"
    record = {**json.loads(receipt.read_bytes()), "fixture_padding": ""}
    size = len((json.dumps(record, indent=2) + "\n").encode())
    record["fixture_padding"] = "x" * (64 * 1024 - size)
    contents = (json.dumps(record, indent=2) + "\n").encode()
    receipt.write_bytes(contents)
    result = _enroll(installed)
    assert result.returncode == 1 and "no room to enroll desktop state" in result.stderr
    assert receipt.read_bytes() == contents
    assert not (prefix / "desktop-state").exists()


def test_desktop_lease_stays_with_parent_descriptor_until_close(installed):
    import fcntl

    prefix, _ = installed
    result = _enroll(installed)
    assert result.returncode == 0, result.stderr
    state = prefix / "desktop-state"
    desktop = os.open(state, os.O_RDONLY | os.O_DIRECTORY)
    other = os.open(state, os.O_RDONLY | os.O_DIRECTORY)
    try:
        result = _lease(installed, desktop)
        assert result.returncode == 0, result.stderr
        context = json.loads(result.stdout)
        assert context["home_agent"] == context["profile"] == "fenko"
        assert context["desktop_user_data"] == str(state)
        rejected = _lease(installed, other)
        assert rejected.returncode == 1 and "already leased" in rejected.stderr
        with pytest.raises(BlockingIOError):
            fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)
    finally:
        os.close(desktop)
        os.close(other)
    reopened = os.open(state, os.O_RDONLY | os.O_DIRECTORY)
    try:
        result = _lease(installed, reopened)
        assert result.returncode == 0, result.stderr
    finally:
        os.close(reopened)


def test_window_broker_requires_inherited_lease_and_live_parent_singleton(installed):
    prefix, _ = installed
    assert _enroll(installed).returncode == 0
    state = prefix / "desktop-state"
    operation = "--hold-desktop-window-backend"
    desktop = os.open(state, os.O_RDONLY | os.O_DIRECTORY)
    other = os.open(state, os.O_RDONLY | os.O_DIRECTORY)
    try:
        result = _lease(installed, desktop, operation)
        assert result.returncode == 1 and "did not retain" in result.stderr
        assert _lease(installed, desktop).returncode == 0
        result = _lease(installed, other, operation)
        assert result.returncode == 1 and "already leased" in result.stderr
        result = _lease(installed, desktop, operation)
        assert result.returncode == 1 and "expected owned singleton" in result.stderr
        lock = state / "SingletonLock"
        wrong_parent = f"{socket.gethostname()}-{os.getpid() + 1}"
        lock.symlink_to(wrong_parent)
        (state / "SingletonCookie").symlink_to("preserve-cookie")
        (state / "SingletonSocket").symlink_to("preserve-socket")
        result = _lease(installed, desktop, operation)
        assert result.returncode == 1 and "live parent" in result.stderr
        assert os.readlink(lock) == wrong_parent
        lock.unlink()
        lock.symlink_to(f"{socket.gethostname()}-{os.getpid()}")
        result = _lease(installed, desktop, operation, subprocess.DEVNULL)
        assert result.returncode == 1 and "private supervisor socket" in result.stderr
        supervisor, child = socket.socketpair()
        with supervisor, child:
            result = _lease(installed, desktop, operation, child)
            assert result.returncode == 1 and "no enrolled disposable session runtime" in result.stderr
    finally:
        os.close(other)
        os.close(desktop)


@pytest.mark.parametrize("case", ("foreign-fd", "replaced-root", "symlink", "hardlink", "singleton", "world-readable"))
def test_desktop_lease_refuses_ambiguous_storage(installed, case):
    prefix, peer = installed
    result = _enroll(installed)
    assert result.returncode == 0, result.stderr
    state = prefix / "desktop-state"
    if case == "replaced-root":
        state.rename(prefix / "original-desktop")
        state.mkdir(mode=0o700)
    if case == "symlink":
        (state / "Partitions").symlink_to(peer, target_is_directory=True)
    if case == "hardlink":
        os.link(peer / "config.yaml", state / "Preferences")
    if case == "singleton":
        (state / "SingletonLock").symlink_to("unverified-123")
    if case == "world-readable":
        state.chmod(0o755)
    before = set(state.iterdir())
    fd = os.open(peer if case == "foreign-fd" else state, os.O_RDONLY | os.O_DIRECTORY)
    try:
        denied = _lease(installed, fd)
        assert denied.returncode == 1 and not denied.stdout
        assert set(state.iterdir()) == before
    finally:
        os.close(fd)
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
