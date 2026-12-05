"""Check the SQLite portion of the Windows maintenance repair contract."""

from contextlib import closing
import sqlite3

import pytest

from persistence.conversation.messages import NewMessage
from persistence.conversation.sessions import NewSession
from persistence.core.identity import SessionId
from persistence.sqlite._state.repair import _strategy_rebuild_fts
from persistence.sqlite.admin._windows_maintenance import _fts_healthy, _fts_writes, _repair_schema
from persistence_assembly import open_persistence, profile_scope


def test_rebuild_fts_from_canonical_content_and_refuse_unknown_schema(tmp_path):
    home = tmp_path / "profiles/fenko"
    home.mkdir(parents=True)
    session_id = SessionId("maintenance")
    with open_persistence(profile_scope(home=home), eager=True) as store:
        store.sessions.create(NewSession(session_id, "local", profile_name="fenko"))
        store.messages.append_batch(session_id, (NewMessage("user", "Fenko canonical history"),))

    with closing(sqlite3.connect(home / "state.db")) as connection, connection:
        connection.execute("INSERT INTO messages_fts(messages_fts) VALUES ('delete-all')")
        _repair_schema(connection, home)
        with _fts_writes(connection):
            assert not _fts_healthy(connection)
            _strategy_rebuild_fts(connection, home)
            assert _fts_healthy(connection)
            with pytest.raises(sqlite3.DatabaseError, match="not authorized"):
                connection.execute("UPDATE messages SET content='unexpected replacement'")
        assert connection.execute("SELECT content FROM messages").fetchall() == [("Fenko canonical history",)]
        assert connection.execute("SELECT count(*) FROM messages_fts WHERE messages_fts MATCH 'Fenko'").fetchone() == (1,)

        connection.execute("UPDATE schema_version SET version=2147483647")
        with pytest.raises(ValueError, match="unsupported Windows maintenance schema version"):
            _repair_schema(connection, home)
        assert connection.execute("SELECT content FROM messages").fetchall() == [("Fenko canonical history",)]
