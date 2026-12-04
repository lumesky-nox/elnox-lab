"""Exercise the retained SQLite boundary with actual installed profile directories."""

from contextlib import closing, contextmanager
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from types import SimpleNamespace

import pytest

import elnox_bootstrap as bootstrap
from elnox_session_store import inspect_store, open_store
from hermes_state import SessionDB


pytestmark = pytest.mark.platforms("linux")
SOURCE = Path(__file__).resolve().parents[1]


class Installation:
    def __init__(self, prefix, peer):
        self.prefix = prefix
        self.peer = peer
        self.code = prefix / "code"
        self.data = prefix / ".elnox"
        self.api = SimpleNamespace(
            admit=lambda name: bootstrap._admit(self.code, "cli", name),
            lease_profile=lambda context: bootstrap._leased_profile(self.code, context, "cli"),
            refusal=bootstrap.BootstrapRefusal,
            entry_stat=bootstrap._entry_stat,
            file_id=bootstrap._file_id,
            read_record=bootstrap._read_record,
            unique_record=bootstrap._unique_record,
            rename_exclusive=bootstrap._rename_exclusive,
        )

    def profile(self, name):
        return self.data / "profiles" / name

    def inspect(self, name):
        return inspect_store(self.api.admit(name), self.api)["storage"]

    @contextmanager
    def store(self, name, *, create=False):
        with open_store(self.api.admit(name), self.api, create=create) as path:
            yield path

    def command(self, *args, check=True):
        result = subprocess.run([str(self.prefix / "bin" / "elnox"), *args], cwd=self.peer,
                                env={"HOME": str(self.peer), "HERMES_HOME": str(self.peer)},
                                check=False, capture_output=True, text=True, timeout=15)
        if check:
            assert result.returncode == 0, result.stderr
        return result


@pytest.fixture
def installation(tmp_path, monkeypatch):
    peer = tmp_path / "hermes"
    peer.mkdir(mode=0o700)
    package = Installation(tmp_path / "installed", peer)
    result = subprocess.run([str(SOURCE / "scripts" / "install-elnox"), "--prefix", str(package.prefix),
                             "--foreign-root", str(peer)], cwd=SOURCE, env={**os.environ, "HOME": str(peer)},
                            check=False, capture_output=True,
                            text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    monkeypatch.setenv("HERMES_HOME", str(package.data))
    return package


def _turn(db, session_id, prompt, response):
    db.append_message(session_id, "user", prompt)
    db.append_message(session_id, "assistant", response)


def _contents(db, session_id):
    return [row["content"] for row in db.get_messages(session_id)]


def test_installed_store_reopens_inherited_transcripts_and_isolates_profile_and_peer(installation):
    package = installation
    assert package.inspect("morphy") == "absent"
    assert list(package.profile("morphy").glob(".elnox-session*")) == []
    with closing(SessionDB(package.peer / "state.db")) as peer:
        peer.create_session("hermes", "cli")
        _turn(peer, "hermes", "Hermes prompt", "Hermes response")
        with package.store("morphy", create=True) as likely_home, package.store("echo", create=True) as echo_home:
            with closing(SessionDB(likely_home)) as morphy, closing(SessionDB(echo_home)) as echo:
                morphy.create_session("main", "cli")
                morphy.create_session("parallel", "cli")
                echo.create_session("secondary", "cli")
                _turn(morphy, "main", "First prompt", "First response")
                _turn(echo, "secondary", "Secondary prompt", "Secondary response")
                _turn(morphy, "parallel", "Parallel prompt", "Parallel response")
                assert echo.get_session("main") is None and morphy.get_session("secondary") is None
                assert morphy.get_session("hermes") is None and peer.get_session("main") is None
            with pytest.raises(bootstrap.BootstrapRefusal, match="in use"), package.store("morphy"):
                pytest.fail("concurrent ownership of the same store")
        assert package.inspect("morphy") == "ready"
        with package.store("morphy") as database, closing(SessionDB(database)) as reopened:
            assert _contents(reopened, "main") == ["First prompt", "First response"]
            reopened.reopen_session("main")
            _turn(reopened, "main", "Second prompt", "Second response")
            assert _contents(reopened, "main") == ["First prompt", "First response", "Second prompt", "Second response"]
            assert _contents(reopened, "parallel") == ["Parallel prompt", "Parallel response"]
        assert _contents(peer, "hermes") == ["Hermes prompt", "Hermes response"]


def test_agent_rename_retains_storage_and_disable_delete_do_not_grant_reopen(installation):
    package = installation
    with package.store("echo", create=True) as database, closing(SessionDB(database)) as store:
        store.create_session("review", "cli")
        _turn(store, "review", "Review prompt", "Review response")
        result = package.command("agent", "rename", "echo", "reviewer", check=False)
        assert result.returncode == 1 and "active session" in result.stderr
    package.command("agent", "rename", "echo", "reviewer")
    assert package.inspect("reviewer") == "ready"
    with package.store("reviewer") as database, closing(SessionDB(database)) as store:
        store.reopen_session("review")
        assert _contents(store, "review") == ["Review prompt", "Review response"]
    package.command("agent", "duplicate", "reviewer", "review-copy")
    assert package.inspect("review-copy") == "absent"
    package.command("agent", "disable", "reviewer")
    assert database.is_file()
    with pytest.raises(bootstrap.BootstrapRefusal, match="disabled"), package.store("reviewer"):
        pytest.fail("disabled profile opened its retained sessions")
    package.command("agent", "enable", "reviewer")
    assert package.inspect("reviewer") == "ready"
    retired = json.loads(package.command("agent", "delete", "reviewer").stdout)["retained_directory"]
    assert (package.profile(retired) / "state.db").is_file()
    stale_launch = package.command("chat", "-p", "reviewer", "--prompt", "text", check=False)
    assert stale_launch.returncode == 1 and "required directory is missing" in stale_launch.stderr
    package.command("agent", "create", "reviewer")
    assert package.inspect("reviewer") == "absent"


def test_interrupted_enrollment_reopens_the_published_identity(installation, monkeypatch):
    package = installation
    publish = package.api.rename_exclusive

    def interrupt_database_publication(parent, source, target):
        if target == "state.db":
            raise InterruptedError("simulated failure after publishing ownership")
        return publish(parent, source, target)

    with monkeypatch.context() as patch:
        patch.setattr(package.api, "rename_exclusive", interrupt_database_publication)
        with pytest.raises(InterruptedError, match="after publishing ownership"), package.store("scout", create=True):
            pytest.fail("interrupted operation published a database")
    home = package.profile("scout")
    stage = next(home.glob(".elnox-session-db-*"))
    identity = stage.stat().st_ino
    assert package.inspect("scout") == "pending"
    assert stage.is_file() and not (home / "state.db").exists()
    with package.store("scout") as database:
        assert database.stat().st_ino == identity
    assert package.inspect("scout") == "ready"


def test_crashed_sqlite_writer_replays_committed_wal_and_discards_incomplete_transaction(installation):
    package = installation
    with package.store("forge", create=True) as database:
        script = """
import os, sqlite3, sys
db = sqlite3.connect(sys.argv[1])
assert db.execute('PRAGMA journal_mode=WAL').fetchone() == ('wal',)
db.execute('CREATE TABLE crash_probe (value TEXT)')
db.execute("INSERT INTO crash_probe VALUES ('committed')")
db.commit()
db.execute("INSERT INTO crash_probe VALUES ('unfinished')")
os._exit(0)
"""
        subprocess.run([sys.executable, "-I", "-S", "-B", "-c", script, str(database)], cwd=package.peer,
                       check=True, timeout=15)
        wal = database.with_name("state.db-wal")
        assert wal.stat().st_size > 32
    assert wal.exists() and package.inspect("forge") == "ready"
    with package.store("forge") as database, closing(sqlite3.connect(database)) as recovered:
        assert recovered.execute("SELECT value FROM crash_probe").fetchall() == [("committed",)]


def test_installed_sessions_status_is_read_only_and_keeps_runtime_gated(installation):
    package = installation
    home = package.profile("echo")
    before = set(home.iterdir())
    initial = package.command("sessions-status", "-p", "echo")
    assert json.loads(initial.stdout) == {"profile": "echo", "storage": "absent"}
    assert set(home.iterdir()) == before

    with package.store("echo", create=True):
        pass
    owned_files = {path: path.read_bytes() for path in home.iterdir() if path.is_file()}
    ready = package.command("sessions-status", "-p", "echo")
    assert json.loads(ready.stdout) == {"profile": "echo", "storage": "ready"}
    launch = package.command("chat", "-p", "echo", "--prompt", "text", check=False)
    assert launch.returncode == 1 and "no enrolled disposable session runtime" in launch.stderr
    assert {path: path.read_bytes() for path in home.iterdir() if path.is_file()} == owned_files

    foreign = package.peer / "state.db"
    foreign.write_bytes(b"peer's database")
    (home / "state.db-wal").symlink_to(foreign)
    refused = package.command("sessions-status", "-p", "echo", check=False)
    assert refused.returncode == 1 and "unsafe retained session file" in refused.stderr
    assert refused.stdout == "" and foreign.read_bytes() == b"peer's database"


def test_installed_status_refuses_unpinned_storage_module(installation):
    module = installation.code / "elnox_session_store.py"
    with module.open("a", encoding="utf-8") as stream:
        stream.write("\nraise AssertionError('unverified storage startup')\n")
    result = installation.command("sessions-status", check=False)
    assert result.returncode == 1 and "differs from the installation receipt" in result.stderr
    assert result.stdout == ""


@pytest.fixture
def retained_database(installation):
    with installation.store("echo", create=True) as database:
        return database


def _assert_store_refused(package, match="retained session"):
    with pytest.raises(bootstrap.BootstrapRefusal, match=match), package.store("echo", create=True):
        pytest.fail("unsafe data was opened")


@pytest.mark.parametrize("replace", [shutil.copyfile, os.link, os.symlink], ids=["copy", "hardlink", "symlink"])
def test_refuses_replaced_or_linked_database(installation, retained_database, replace):
    package, database = installation, retained_database
    foreign = package.peer / "state.db"
    shutil.copyfile(database, foreign)
    foreign.chmod(0o600)
    expected = foreign.read_bytes()
    database.rename(database.with_name("retired"))
    replace(foreign, database)
    if replace is shutil.copyfile:
        database.chmod(0o600)
    _assert_store_refused(package)
    assert foreign.read_bytes() == expected


def test_refuses_linked_sidecar(installation, retained_database):
    foreign = installation.peer / "state.db"
    foreign.write_bytes(b"peer's database")
    retained_database.with_name("state.db-wal").symlink_to(foreign)
    _assert_store_refused(installation, match="unsafe retained session file: state.db-wal")
    assert foreign.read_bytes() == b"peer's database"


def test_refuses_malformed_database(installation, retained_database):
    retained_database.write_bytes(b"not a database")
    _assert_store_refused(installation, match="database header is invalid")
    assert retained_database.read_bytes() == b"not a database"


def test_refuses_replaced_store_lock(installation, retained_database):
    lock = retained_database.with_name(".elnox-session-store.lock")
    lock.rename(lock.with_name("old-lock"))
    lock.touch(mode=0o600)
    _assert_store_refused(installation, match="store lock was removed or replaced")


@pytest.mark.parametrize(("field", "value"), [("installation_id", "stale"), ("product", "hermes"),
                                              ("principal", "uid:999999"), ("version", True)])
def test_refuses_foreign_or_malformed_store_receipt(installation, retained_database, field, value):
    marker = retained_database.with_name(".elnox-session-store.json")
    record = json.loads(marker.read_bytes())
    marker.write_text(json.dumps({**record, field: value}), encoding="utf-8")
    _assert_store_refused(installation, match="ownership record does not match")


def test_refuses_unenrolled_database_and_a_store_moved_to_a_new_profile_inode(installation):
    package = installation
    home = package.profile("echo")
    unknown = home / "state.db"
    unknown.write_bytes(b"an unrelated store")
    unknown.chmod(0o600)
    with pytest.raises(bootstrap.BootstrapRefusal, match="no ownership record"), package.store("echo", create=True):
        pytest.fail("unowned data was adopted")
    assert unknown.read_bytes() == b"an unrelated store"
    assert not (home / ".elnox-session-store.lock").exists()
    unknown.unlink()
    with package.store("echo", create=True):
        pass
    original = home.rename(home.with_name("original"))
    home.mkdir(mode=0o700)
    for name in ("state.db", ".elnox-session-store.json", ".elnox-session-store.lock"):
        (original / name).rename(home / name)
    with pytest.raises(bootstrap.BootstrapRefusal, match="does not match the installation and profile"):
        package.inspect("echo")
