"""Verify the offline roster transaction in isolated Linux source prefixes."""

from contextlib import closing
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

import elnox_bootstrap as bootstrap
from elnox_roster_migration import GATE
from tests.waiting import wait_until


pytestmark = pytest.mark.platforms("linux")
SOURCE = Path(__file__).resolve().parents[3]
_PRIOR = "31faeadad44d7b8f07717661026c591983def488"
_SEED = ".elnox-default-agents.json"
_ROLES = {"morphy": "fenko", "scout": "scout", "forge": "echo", "echo": "null"}


def _run(*args):
    return subprocess.run(args, cwd=SOURCE, env={"PATH": os.environ["PATH"]}, text=True,
                          capture_output=True, check=False, timeout=30)


def _migrate(prefix, *flags):
    return _run(SOURCE / "scripts/install-elnox", "--prefix", prefix, "--migrate-roster", *flags)


def _cli(prefix, *args):
    return _run(prefix / "bin/elnox", *args)


def _identity(path):
    info = path.stat()
    return info.st_dev, info.st_ino


def _snapshot(root):
    return {str(item.relative_to(root)): (_identity(item), item.read_bytes() if item.is_file() else None)
            for item in root.rglob("*")}


def legacy_installer(tmp_path):
    predecessor = tmp_path / "legacy-checkout"
    (predecessor / "scripts").mkdir(parents=True)
    for name in ("elnox_bootstrap.py", "elnox_agents.py", "elnox_provision.py", "product_ownership.py",
                 "elnox_session_store.py", "SOUL.md", "LICENSE", "scripts/install_elnox.py"):
        previous = subprocess.run(["git", "show", f"{_PRIOR}:{name}"], cwd=SOURCE, capture_output=True, check=False)
        if previous.returncode:
            pytest.skip("the pinned legacy installer commit is required for migration integration tests")
        (predecessor / name).write_bytes(previous.stdout)
    return predecessor / "scripts/install_elnox.py"


@pytest.fixture
def legacy(tmp_path):
    prefix, peer = tmp_path / "elnox", tmp_path / "hermes"
    (peer / "profiles/null").mkdir(parents=True)
    (peer / "profiles/null/SOUL.md").write_text("Peer persona\n")
    old_install = _run(sys.executable, "-I", "-S", "-B", legacy_installer(tmp_path),
                       "--prefix", prefix, "--foreign-root", peer)
    assert old_install.returncode == 0, old_install.stderr
    return prefix, peer, prefix / ".elnox/profiles"


def _open_store(prefix, profile, *, create=False):
    import elnox_session_store

    code = prefix / "code"
    context = bootstrap._admit(code, "cli", profile)
    return elnox_session_store.open_store(context, bootstrap._session_store_api(code, "cli"), create=create)


def test_legacy_upgrade_preserves_roles_persona_sqlite_and_peer(legacy):
    from hermes_state import SessionDB

    prefix, peer, profiles = legacy
    before_peer = _snapshot(peer)
    config = profiles / "forge/config.yaml"
    config.write_text('model: {"provider":"user-provider", "default":"owned-model"}\n')
    (profiles / "morphy/SOUL.md").write_text("Customized home persona\n")
    (profiles / "echo/SOUL.md").write_text("Customized reasoning persona\n", encoding="utf-8")
    (profiles / "echo/SOUL.md").chmod(0o600)
    (profiles / "morphy/.elnox-disabled").touch(mode=0o600)
    (profiles.parent / "active_profile").write_text("scout\n")
    (profiles / "custom").mkdir(mode=0o700)
    installed_receipt = prefix / "code/.elnox-install.json"
    old_receipt = json.loads(installed_receipt.read_bytes())
    previous = {name: _identity(profiles / name) for name in _ROLES}

    for old in ("forge", "echo"):
        with _open_store(prefix, old, create=True) as state, closing(SessionDB(state)) as database:
            database.create_session(f"session-{old}", "cli")
            database.append_message(f"session-{old}", "user", f"History for {old}")
    session_ids = {old: _identity(profiles / old / "state.db") for old in ("forge", "echo")}

    done = _migrate(prefix)
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip().endswith("(roster-migrated)")
    assert {new: _identity(profiles / new) for new in _ROLES.values()} == {
        new: previous[old] for old, new in _ROLES.items()
    }
    assert (profiles / "fenko/SOUL.md").read_text() == "Customized home persona\n"
    assert (profiles / "null/SOUL.md").read_text() == "Customized reasoning persona\n"
    assert (profiles / "fenko/.elnox-legacy-home-disabled").is_file()
    assert (profiles / "echo/config.yaml").read_text() == 'model: {"provider":"user-provider", "default":"owned-model"}\n'
    assert (profiles / "scout/SOUL.md").read_text().startswith("You are scout,")
    assert [row["name"] for row in json.loads(_cli(prefix, "agent", "list").stdout)] == [
        "fenko", "scout", "echo", "null", "custom",
    ]
    assert json.loads(_cli(prefix, "status").stdout)["profile"] == "fenko"
    assert json.loads(_cli(prefix, "-p", "null", "status").stdout)["profile"] == "null"
    assert (profiles.parent / "active_profile").read_text() == "scout\n"
    for old in ("forge", "echo"):
        profile = _ROLES[old]
        assert _identity(profiles / profile / "state.db") == session_ids[old]
        with _open_store(prefix, profile) as state, closing(SessionDB(state)) as database:
            assert database.get_session(f"session-{old}")["id"] == f"session-{old}"
            assert [row["content"] for row in database.get_messages(f"session-{old}")] == [f"History for {old}"]
    new_receipt = json.loads(installed_receipt.read_bytes())
    assert {key for key in old_receipt if old_receipt[key] != new_receipt[key]} == {
        "soul_sha256", "bootstrap_sha256", "agent_management_sha256",
    }
    assert new_receipt["agent_roster_version"] == 2
    assert _snapshot(peer) == before_peer
    snapshot = _snapshot(prefix)
    again = _migrate(prefix)
    assert again.returncode == 0 and again.stdout.strip().endswith("(roster-already-current)"), again.stderr
    assert _snapshot(prefix) == snapshot


@pytest.mark.parametrize("boundary", ["stage", "publish", "payload", "receipt"])
def test_interrupted_roster_migration_is_resumable(legacy, boundary):
    prefix, peer, profiles = legacy
    before_peer = _snapshot(peer)
    old = {name: _identity(profiles / name) for name in _ROLES}
    script = """
import os, runpy, sys
from pathlib import Path
source, prefix, boundary = sys.argv[1:]
sys.path.insert(0, source)
import elnox_roster_migration as migration
rename = migration._rename_exclusive
replace = migration._replace
def stop_after_rename(fd, previous, name):
    rename(fd, previous, name)
    os.fsync(fd)
    if (boundary == "stage" and previous == "echo") or (boundary == "publish" and name == "echo"):
        os._exit(73)
def stop_after_replace(fd, name, *args, **kwargs):
    replace(fd, name, *args, **kwargs)
    if (boundary == "payload" and name == "elnox_bootstrap.py") or (boundary == "receipt" and name == migration.RECEIPT):
        os._exit(73)
migration._rename_exclusive = stop_after_rename
migration._replace = stop_after_replace
entry = str(Path(source) / "scripts/install_elnox.py")
sys.argv = [entry, "--prefix", prefix, "--migrate-roster"]
runpy.run_path(entry, run_name="__main__")
"""
    stopped = _run(sys.executable, "-I", "-S", "-B", "-c", script, SOURCE, prefix, boundary)
    assert stopped.returncode == 73, stopped.stderr
    assert (prefix / "code" / GATE).exists()
    refused = _cli(prefix, "status")
    assert refused.returncode == 1 and "interrupted archive update" in refused.stderr
    result = _migrate(prefix)
    assert result.returncode == 0, result.stderr
    assert not (prefix / "code" / GATE).exists()
    assert not list(prefix.rglob(".elnox-roster-*"))
    assert {_ROLES[name]: info for name, info in old.items()} == {
        final: _identity(profiles / final) for final in _ROLES.values()
    }
    assert (profiles / "fenko/SOUL.md").read_bytes() == (prefix / "code/SOUL.md").read_bytes()
    assert _snapshot(peer) == before_peer


@pytest.mark.parametrize("problem", [
    "fenko", "null", "custom-echo", "missing-home", "leases", "gateway", "unrelated-gate", "copied-root", "gateway-pin",
])
def test_refuses_ambiguous_or_active_installation_without_writes(legacy, problem):
    prefix, peer, profiles = legacy
    lease = None
    match problem:
        case "fenko" | "null":
            (profiles / problem).mkdir(mode=0o700)
        case "custom-echo":
            (profiles / "echo/profile.yaml").write_text('{"display_name":"Owner echo"}')
        case "missing-home":
            (profiles / "morphy").rename(profiles / "user-home")
        case "leases":
            lease = os.open(profiles / "echo", os.O_RDONLY | os.O_DIRECTORY)
            fcntl.flock(lease, fcntl.LOCK_SH)
        case "gateway":
            (profiles / "forge/gateway.pid").write_text("fixture\n")
        case "gateway-pin":
            receipt = prefix / "code/.elnox-install.json"
            record = json.loads(receipt.read_bytes())
            receipt.write_text(json.dumps({**record, "gateway_profile": "echo"}))
        case "copied-root":
            original = profiles.parent.rename(prefix / "copied-from")
            shutil.copytree(original, profiles.parent)
        case "unrelated-gate":
            gate = prefix / "code" / GATE
            gate.touch(mode=0o600)
            gate.write_text('{"kind":"unrelated recovery"}')
    before, peer_before = _snapshot(prefix), _snapshot(peer)
    try:
        refused = _migrate(prefix)
        assert refused.returncode == 1, refused.stdout
        assert _snapshot(prefix) == before
        assert _snapshot(peer) == peer_before
    finally:
        if lease is not None:
            os.close(lease)


def test_respects_preexisting_specialist_removals_and_renames(legacy):
    prefix, _, profiles = legacy
    (profiles / "scout").rename(profiles / "my-scout")
    shutil.rmtree(profiles / "forge")
    done = _migrate(prefix)
    assert done.returncode == 0, done.stderr
    assert [row["name"] for row in json.loads(_cli(prefix, "agent", "list").stdout)] == ["fenko", "null", "my-scout"]
    assert json.loads((profiles.parent / _SEED).read_bytes())["defaults"] == ["fenko", "scout", "echo", "null"]


def test_migration_refuses_a_legacy_editor_waiting_for_input(legacy):
    prefix, _, _ = legacy
    before = _cli(prefix, "agent", "read", "forge", "soul")
    args = [prefix / "bin/elnox", "agent", "write", "forge", "soul", "--if-sha256", before.stderr.strip()]
    with subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as edit:
        try:
            command = Path(f"/proc/{edit.pid}/cmdline")
            entry = os.fsencode(prefix / "code/elnox_bootstrap.py")
            wait_until(lambda: entry in command.read_bytes().split(b"\0"),
                       timeout=5, what="the legacy editor entry process")
            refused = _migrate(prefix)
            assert refused.returncode == 1 and "launcher is still active" in refused.stderr
            assert not (prefix / "code" / GATE).exists()
        finally:
            edit.terminate()
            edit.wait(timeout=10)
    assert _migrate(prefix).returncode == 0
