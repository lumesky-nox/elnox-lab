"""Exercise the private Windows session verbs against the actual SQLite repositories."""

from contextlib import closing
from dataclasses import replace
from io import BytesIO
import json
import sqlite3

import pytest

from elnox_windows_epoch import EpochOffer
from elnox_windows_session_owner import SessionOwner, recover_storage
from elnox_windows_session_wire import (
    HEADER, REQUEST, RESPONSE, RESPONSE_LIMIT, Operation, Refusal, SessionPipeError, TrustedSessions, receive, send,
)
from persistence.conversation.messages import NewMessage
from persistence.conversation.sessions import NewSession
from persistence.core.identity import SessionId
from persistence_assembly import open_persistence, profile_scope


@pytest.fixture
def enrolled_store(tmp_path, monkeypatch):
    root = tmp_path / ".hermes"
    home = root / "profiles/fenko"
    home.mkdir(parents=True)
    monkeypatch.setenv("HERMES_HOME", str(home))
    with open_persistence(profile_scope(home=home), eager=True) as store:
        instance = "c" * 32
        epoch = EpochOffer("a" * 32, "b" * 32, instance, store.runtime.begin_epoch(instance_id=instance), 0)
        yield store, epoch, home / "state.db"


def _request_bytes(requests, binding):
    pipe = BytesIO()
    for sequence, operation, body, override in requests:
        send(pipe, REQUEST, sequence, operation, override or binding, body)
    pipe.seek(0)
    return pipe


def test_trusted_owner_preserves_canonical_projections_and_refuses_other_scopes(enrolled_store):
    store, epoch, database = enrolled_store
    retained = SessionId("retained-id")
    store.sessions.create(NewSession(retained, "local"))
    store.sessions.create(NewSession(SessionId("foreign-id"), "local", profile_name="scout"))
    store.messages.append_batch(retained, (NewMessage("user", "original"),
                                          NewMessage("assistant", "answer", finish_reason="stop")))
    store.sessions.end(retained, "desktop_close")
    with closing(sqlite3.connect(database)) as connection, connection:
        connection.execute("UPDATE sessions SET profile_name = NULL WHERE id = ?", (retained,))

    recovery = recover_storage(store, epoch.epoch)
    assert recovery["owners_backfilled"] == 1
    assert store.sessions.get(SessionId("foreign-id")).profile_name == "scout"
    binding = epoch.encode()
    requests = _request_bytes((
        (1, Operation.CREATE, b"", replace(epoch, generation="d" * 32).encode()),
        (1, Operation.RECOVERY, b"", None),
        (2, Operation.CREATE, b"", None),
        (2, Operation.CREATE, b"", None),
        (3, Operation.RESUME, b"retained-id", None),
        (4, Operation.RESUME, b"foreign-id", None),
        (5, Operation.RESUME, b"../state.db", None),
        (6, 255, b"", None),
    ), binding)
    replies = BytesIO()
    SessionOwner(store, epoch, recovery).serve(requests, replies)
    replies.seek(0)
    frames = list(iter(lambda: receive(replies, RESPONSE, RESPONSE_LIMIT), None))
    assert [row[1] for row in frames] == [Refusal.BINDING, 0, 0, Refusal.ORDER, 0,
                                           Refusal.MISSING, Refusal.INPUT, Refusal.OPERATION]
    assert all(row[2] == binding for row in frames)
    emission = BytesIO()
    client = TrustedSessions(BytesIO(b"".join(
        HEADER.pack(RESPONSE, sequence, code, len(raw)) + tag + raw for sequence, code, tag, raw in frames[1:3]
    )), emission, epoch)
    assert client.recovery()["epoch"] == epoch.epoch
    created = client.create()
    assert store.sessions.get(SessionId(created["session_id"])).profile_name == "fenko"
    history = json.loads(frames[4][3])
    assert history["session"]["end_reason"] == "desktop_close"
    canonical = store.messages.read_resume_conversations(retained)
    for key in ("model", "display"):
        assert history[key] == [row.as_openai_message() for row in getattr(canonical, key)]


def test_trusted_owner_refuses_a_superseded_durable_epoch(enrolled_store):
    store, epoch, _ = enrolled_store
    owner = SessionOwner(store, epoch, {})
    store.runtime.begin_epoch(instance_id="next")
    binding = epoch.encode()
    output = BytesIO()
    owner.serve(_request_bytes(((1, Operation.CREATE, b"", None),), binding), output)
    output.seek(0)
    assert receive(output, RESPONSE, RESPONSE_LIMIT) == (1, Refusal.SUPERSEDED, binding, b"")


def test_oversize_request_fails_closed(enrolled_store):
    store, epoch, _ = enrolled_store
    input_pipe = BytesIO(HEADER.pack(REQUEST, 1, Operation.CREATE, 129))
    output = BytesIO()
    with pytest.raises(SessionPipeError, match="oversized"):
        SessionOwner(store, epoch, {}).serve(input_pipe, output)
    assert not output.getvalue()
