"""Exercise the installed Linux agent commands with disposable profile data."""

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess

import pytest


pytestmark = pytest.mark.platforms("linux")
SOURCE = Path(__file__).resolve().parents[1]


@pytest.fixture
def package(tmp_path):
    prefix = tmp_path / "elnox"
    peer = tmp_path / "hermes"
    peer.mkdir(mode=0o700)
    (peer / "SOUL.md").write_text("Independent Hermes data\n", encoding="utf-8")
    install = [str(SOURCE / "scripts/install-elnox"), "--prefix", str(prefix), "--foreign-root", str(peer)]
    result = subprocess.run(install, cwd=SOURCE, capture_output=True, text=True, check=False, timeout=30)
    assert result.returncode == 0, result.stderr
    return prefix, peer, install


def _command(package, *args, data=None, check=True, executable="elnox"):
    prefix, peer, _ = package
    result = subprocess.run(
        [str(prefix / "bin" / executable), *args], cwd=peer, env={"HOME": str(peer), "HERMES_HOME": str(peer)},
        input=data, capture_output=True, text=True, check=False, timeout=15,
    )
    if check:
        assert result.returncode == 0, result.stderr
    return result


def _roster(package):
    return {row["name"]: row for row in json.loads(_command(package, "agent", "list").stdout)}


def _selected(package, **options):
    return json.loads(_command(package, "status", **options).stdout)["profile"]


def _write(package, profile, kind, content):
    before = _command(package, "agent", "read", profile, kind)
    _command(package, "agent", "write", profile, kind, "--if-sha256", before.stderr.strip(), data=content)


def test_installed_lifecycle_and_setup_retry_preserve_user_changes(package):
    prefix, peer, install = package
    assert list(_roster(package)) == ["fenko", "scout", "echo", "null"]
    assert _selected(package) == "fenko"

    _command(package, "agent", "create", "research")
    config = "model:\n  provider: test-provider\n  default: test-model\nplatform_toolsets:\n  cli: []\n"
    _write(package, "research", "config", config)
    _write(package, "research", "soul", "User-owned identity\n")
    _command(package, "agent", "rename", "research", "review")
    assert _selected(package, executable="elnox-acp") == "fenko"
    assert json.loads(_command(package, "-p", "review", "status").stdout)["profile"] == "review"

    _command(package, "agent", "disable", "review")
    assert not _roster(package)["review"]["enabled"]
    assert _selected(package) == "fenko"
    refused = _command(package, "status", "-p", "review", check=False)
    assert refused.returncode == 1 and "disabled" in refused.stderr
    _command(package, "agent", "enable", "review")
    assert _selected(package) == "fenko"

    profiles = prefix / ".elnox" / "profiles"
    (profiles / "review" / ".env").write_text("FIXTURE_SECRET=never-copy\n", encoding="utf-8")
    (profiles / "review" / "session-inert").write_text("old session", encoding="utf-8")
    _command(package, "agent", "duplicate", "review", "review-copy")
    assert (profiles / "review-copy" / ".env").read_bytes() == b""
    assert not (profiles / "review-copy" / "session-inert").exists()
    assert _command(package, "agent", "read", "review-copy", "config").stdout == config
    assert _command(package, "agent", "read", "review-copy", "soul").stdout == "User-owned identity\n"

    retired = json.loads(_command(package, "agent", "delete", "review").stdout)
    assert "review" not in _roster(package)
    assert (profiles / retired["retained_directory"] / "session-inert").read_text() == "old session"
    assert _selected(package) == "fenko"
    _command(package, "agent", "rename", "echo", "coder")
    _command(package, "agent", "delete", "null")
    retry = subprocess.run(install, cwd=SOURCE, capture_output=True, text=True, check=False, timeout=30)
    assert retry.returncode == 0, retry.stderr
    assert set(_roster(package)) == {"fenko", "scout", "review-copy", "coder"}
    assert _command(package, "agent", "read", "review-copy", "config").stdout == config
    assert (peer / "SOUL.md").read_text() == "Independent Hermes data\n"


def test_scout_mode_slots_survive_duplicate_and_conflicting_edits(package):
    current = _command(package, "agent", "read", "scout", "config")
    config = json.loads(current.stdout)
    slots = config["elnox"]["research_modes"]
    assert slots == {"quick": {}, "deep": {}}
    config["elnox"]["research_modes"]["deep"] = {"model": "user-choice"}

    with ThreadPoolExecutor(max_workers=2) as pool:
        attempts = [pool.submit(_command, package, "agent", "write", "scout", "config",
                                "--if-sha256", current.stderr.strip(), data=json.dumps({**config, "tag": n}),
                                check=False) for n in (1, 2)]
    results = [task.result() for task in attempts]
    assert sorted(result.returncode for result in results) == [0, 1]
    assert "changed" in next(result.stderr for result in results if result.returncode)
    _command(package, "agent", "duplicate", "scout", "scout-copy")
    copied = json.loads(_command(package, "agent", "read", "scout-copy", "config").stdout)
    assert copied["elnox"]["research_modes"] == {"quick": {}, "deep": {"model": "user-choice"}}


def test_agent_mutations_refuse_busy_profiles_and_unknown_service_state(package):
    import fcntl

    prefix, _, _ = package
    echo = prefix / ".elnox" / "profiles" / "echo"
    fd = os.open(echo, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_SH)
        for args in (("delete", "echo"), ("disable", "echo"), ("rename", "echo", "renamed")):
            result = _command(package, "agent", *args, check=False)
            assert result.returncode == 1 and "active session" in result.stderr
        _command(package, "agent", "create", "independent")
    finally:
        os.close(fd)

    (echo / "gateway.pid").write_text("12345\n")
    refused = _command(package, "agent", "delete", "echo", check=False)
    assert refused.returncode == 1 and "unverified gateway" in refused.stderr
    assert (echo / "gateway.pid").read_text() == "12345\n"
    assert {"echo", "independent"} <= _roster(package).keys()


def test_reserved_names_and_foreign_agent_paths_are_never_mutated(package):
    prefix, peer, _ = package
    profiles = prefix / ".elnox" / "profiles"
    for args in (("delete", "default"), ("create", "echo"), ("rename", "echo", "scout")):
        assert _command(package, "agent", *args, check=False).returncode == 1
    (profiles / "redirected").symlink_to(peer, target_is_directory=True)
    for args in (("enable", "redirected"), ("delete", "redirected"), ("duplicate", "redirected", "new")):
        assert _command(package, "agent", *args, check=False).returncode == 1
    config = profiles / "echo" / "config.yaml"
    config.unlink()
    os.link(peer / "SOUL.md", config)
    refused = _command(package, "agent", "write", "echo", "config", "--if-sha256", "absent",
                        data="{}", check=False)
    assert refused.returncode == 1 and "one link" in refused.stderr
    assert (peer / "SOUL.md").read_text() == "Independent Hermes data\n"


def test_interrupted_edit_preserves_prior_configuration(package):
    prefix, peer, _ = package
    before = _command(package, "agent", "read", "echo", "config")
    argv = [prefix / "bin" / "elnox", "agent", "write", "echo", "config", "--if-sha256", before.stderr.strip()]
    with subprocess.Popen(argv, cwd=peer, env={"HOME": str(peer)}, stdin=subprocess.PIPE,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as edit:
        edit.stdin.write(b'{"model":')
        edit.stdin.flush()
        edit.kill()
        assert edit.wait(timeout=10) < 0
    assert _command(package, "agent", "read", "echo", "config").stdout == before.stdout
    _write(package, "echo", "config", '{"model":{"provider":"fixture","default":"test"}}')


def test_fenko_is_fixed_and_configurable_while_null_is_a_literal_selector(package):
    agents = _roster(package)
    assert [(row["display_name"], row["description"]) for row in agents.values()] == [
        ("Fenko", "Permanent home assistant and orchestrator"),
        ("scout", "Research specialist"),
        ("echo", "Coding, implementation, and debugging"),
        ("null", "Complex reasoning, system architecture, and project planning"),
    ]
    assert agents["fenko"]["main"] and agents["fenko"]["reserved"]
    assert not agents["null"]["main"] and not agents["null"]["reserved"]
    for args in (("delete", "fenko"), ("disable", "fenko"), ("rename", "fenko", "home"), ("select", "null")):
        denied = _command(package, "agent", *args, check=False)
        assert denied.returncode == 1 and "Fenko is the permanent home agent" in denied.stderr
    assert _command(package, "agent", "read", "default", "config", check=False).returncode == 1
    _command(package, "agent", "select", "fenko")
    _write(package, "fenko", "config", '{"model":{"provider":"fixture","default":"custom"}}')
    _write(package, "fenko", "soul", "Owner-defined personality")
    assert _command(package, "agent", "read", "fenko", "soul").stdout == "Owner-defined personality"
    for exe in ("elnox", "elnox-acp"):
        context = json.loads(_command(package, "-p", "null", "status", executable=exe).stdout)
        assert context["profile"] == "null" and context["home_agent"] == "fenko"
    prefix, _, _ = package
    (prefix / ".elnox/active_profile").write_text("null\n")
    assert _selected(package) == "fenko"
    assert _roster(package)["fenko"]["main"]


def test_bound_roster_refuses_missing_metadata_instead_of_exposing_default(package):
    prefix, _, _ = package
    (prefix / ".elnox/.elnox-default-agents.json").unlink()
    for args in (("status",), ("-p", "scout", "status"), ("agent", "list")):
        result = _command(package, *args, check=False)
        assert result.returncode == 1 and "roster record is missing" in result.stderr
