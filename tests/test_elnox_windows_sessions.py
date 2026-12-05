"""Exercise the private Windows session verbs against the actual SQLite repositories."""

import asyncio
from contextlib import closing, contextmanager
from dataclasses import replace
from io import BytesIO
import json
import multiprocessing
import sqlite3
from threading import Event
from unittest.mock import patch

import pytest

from docs.internal.fixtures.windows_canonical_store import (
    _append_fixture_transcript, _LOCAL_PRINCIPAL, _seed_recovery, _verify_recovery, _verify_successor_claim,
    seed_local_receipt,
)
from docs.internal.fixtures.verify_windows_admission import _canonical_provider_reply
from elnox_windows_epoch import EpochOffer
from elnox_windows_provider import ProviderCancelled, ProviderStream, _Frame, _HEADER
from elnox_windows_session_owner import SessionOwner, recover_storage
from elnox_windows_session_wire import (
    HEADER, REQUEST, RESPONSE, RESPONSE_LIMIT, Operation, Refusal, SessionPipeError, TrustedSessions, receive, send,
)
from persistence.authority.admissions import CompletedTextTurn
from persistence.conversation.messages import NewMessage
from persistence.conversation.sessions import NewSession
from persistence.core.errors import AuthorityRefusal, PermanentStoreError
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

    recovery = recover_storage(store, epoch.epoch, routing_scope=str(database.parent / "sessions"))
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


def test_recovery_clears_only_unknown_fenko_markers_in_the_owned_scope(enrolled_store):
    store, epoch, database = enrolled_store
    scope = str(database.parent / "sessions")
    session_ids = {name: SessionId(name) for name in ("interrupted", "queued")}
    for name, sid in session_ids.items():
        store.sessions.create(NewSession(sid, "local", profile_name="fenko"))
        store.admissions.admit(epoch=epoch.epoch, principal_id="fixture", session_id=sid,
                               request_id=name, payload={"text": name})
    assert store.admissions.claim(epoch=epoch.epoch, session_id=session_ids["interrupted"]).status == "started"
    for name, sid in session_ids.items():
        route = f"agent:main:local:{name}"
        original = json.dumps({"session_id": sid, "session_key": route, "active_turn_token": "original",
                               "active_turn_started_at": "2026-01-01T00:00:00+00:00", "custom": 7})
        store.routing.upsert_routing_entry(route, original, routing_scope=scope)
        store.routing.upsert_routing_entry(route, original, routing_scope="foreign")
    next_epoch = store.runtime.begin_epoch(instance_id="recovery")
    assert store.admissions.recover(epoch=next_epoch) == 1
    assert recover_storage(store, next_epoch, routing_scope=scope)["interrupted_markers"] == 1
    owned = store.routing.load_routing_entries(routing_scope=scope)
    foreign = store.routing.load_routing_entries(routing_scope="foreign")
    interrupted = "agent:main:local:interrupted"
    queued = "agent:main:local:queued"
    assert json.loads(owned[interrupted]) == dict(json.loads(foreign[interrupted]), active_turn_token=None,
                                                 active_turn_started_at=None)
    assert owned[queued] == foreign[queued]
    assert json.loads(foreign[interrupted])["active_turn_token"] == "original"


def test_recovery_adopts_owned_local_receipts_and_preserves_invalid_ones(enrolled_store):
    store, epoch, database = enrolled_store
    home = database.parent
    sid, child = seed_local_receipt(store, epoch.epoch, home)
    refused, _ = seed_local_receipt(store, epoch.epoch, home, request_id="invalid", valid=False)
    original = store.bindings.receipt(refused)
    next_epoch = store.runtime.begin_epoch(instance_id="restart")
    verdict = recover_storage(store, next_epoch, routing_scope=str(home / "sessions"))
    assert (verdict["local_receipts_recovered"], verdict["local_receipts_refused"],
            verdict["local_compressions_adopted"]) == (1, 1, 1)
    assert store.bindings.receipt(sid).lineage == (sid, child)
    assert store.bindings.receipt(refused) == original
    assert recover_storage(store, next_epoch, routing_scope=str(home / "sessions"))["local_compressions_adopted"] == 0


def test_recovery_releases_a_handed_off_receipt_for_an_enrolled_lane(enrolled_store):
    store, epoch, database = enrolled_store
    home = database.parent
    known, _ = seed_local_receipt(store, epoch.epoch, home, request_id="telegram")
    unknown, _ = seed_local_receipt(store, epoch.epoch, home, request_id="third-party")
    with closing(sqlite3.connect(database)) as connection, connection:
        for sid, lane in ((known, "telegram"), (unknown, "third-party")):
            connection.execute("UPDATE sessions SET source = ?, session_key = ?, chat_id = ? WHERE id = ?",
                               (lane, f"agent:main:{lane}:dm:42", "42", sid))
    next_epoch = store.runtime.begin_epoch(instance_id="restart")
    verdict = recover_storage(store, next_epoch, routing_scope=str(home / "sessions"))
    assert verdict["handed_off_receipts"] == 1
    with pytest.raises(AuthorityRefusal, match="storage_unavailable"):
        store.bindings.receipt(known)
    assert store.sessions.get(known).source == "telegram"
    assert store.bindings.receipt(unknown).session_id == unknown


def test_live_authority_publishes_only_its_enrolled_recovered_bindings(enrolled_store):
    store, old, database = enrolled_store
    home = database.parent
    scope = str(home / "sessions")
    sid, child = seed_local_receipt(store, old.epoch, home, subject="owned")
    foreign, _ = seed_local_receipt(store, old.epoch, home, request_id="foreign", subject="other")
    invalid, _ = seed_local_receipt(store, old.epoch, home, request_id="invalid", subject="owned", valid=False)
    instance = "f" * 32
    offer = replace(old, generation="e" * 32, instance=instance, epoch=store.runtime.begin_epoch(instance_id=instance))
    owner = SessionOwner(store, offer, recover_storage(store, offer.epoch, routing_scope=scope))
    owner.publish_recovered("owned", routing_scope=scope)
    live = owner._authority.sessions[sid]
    owner.publish_recovered("owned", routing_scope=scope)
    assert owner._authority.sessions[sid] is live

    binding = offer.encode()
    frames = _request_bytes(((1, Operation.RECOVERY, b"", None), (2, Operation.RECOVERED, b"", None),
                             (3, Operation.RESOLVE, sid.encode(), None),
                             (4, Operation.RESOLVE, foreign.encode(), None),
                             (5, Operation.RESOLVE, invalid.encode(), None),
                             (6, Operation.RESOLVE, b"../state.db", None)), binding)
    output = BytesIO()
    owner.serve(frames, output)
    output.seek(0)
    replies = list(iter(lambda: receive(output, RESPONSE, RESPONSE_LIMIT), None))
    assert [entry[1] for entry in replies] == [0, 0, 0, Refusal.MISSING, Refusal.MISSING, Refusal.INPUT]
    assert json.loads(replies[1][3])["bindings"] == [
        {"session_id": sid, "route": live.route, "target": child, "lineage": [sid, child]}]
    handle = json.loads(replies[2][3])
    assert handle["ref"] == {"profile_id": "fenko", "session_id": sid}
    assert (handle["instance_id"], handle["authority_epoch"], handle["execution_state"]) == (
        instance, offer.epoch, "idle")
    assert str(home).encode() not in output.getvalue()
    store.runtime.begin_epoch(instance_id="successor")
    with pytest.raises(ValueError, match="subject and epoch"):
        owner.publish_recovered("owned", routing_scope=scope)


def test_live_authority_preserves_fifo_until_explicit_discard(enrolled_store):
    store, first, database = enrolled_store
    home = database.parent
    scope = str(home / "sessions")
    sid, _ = seed_local_receipt(store, first.epoch, home, compressed=False)
    original = SessionOwner(store, first, {})
    original.publish_recovered(_LOCAL_PRINCIPAL, routing_scope=scope)
    _seed_recovery(original, sid, scope)

    instance = "e" * 32
    epoch = store.runtime.begin_epoch(instance_id=instance)
    recovered = store.admissions.recover(epoch=epoch)
    successor = replace(first, generation="f" * 32, instance=instance, epoch=epoch, recovered=recovered)
    owner = SessionOwner(store, successor, recover_storage(store, epoch, routing_scope=scope))
    owner.publish_recovered(_LOCAL_PRINCIPAL, routing_scope=scope)
    _verify_recovery(owner, sid, scope)
    head, follower, later = store.admissions.list(session_id=sid)
    route = sid.encode()
    selection = route + b"\0" + head.admission_id.encode() + b"\0"
    cancel = route + b"\0" + later.admission_id.encode()
    binding = successor.encode()
    requests = _request_bytes((
        (1, Operation.RECOVERY, b"", None), (2, Operation.PENDING, route, None),
        (3, Operation.DISCARD, selection + b"2", None), (4, Operation.CANCEL, cancel, None),
        (5, Operation.PENDING, route, None), (6, Operation.DISCARD, selection + b"1", first.encode()),
        (6, Operation.DISCARD, selection + b"1", None), (7, Operation.DISCARD, selection + b"1", None),
        (8, Operation.PENDING, route, None),
    ), binding)
    output = BytesIO()
    owner.serve(requests, output)
    output.seek(0)
    replies = list(iter(lambda: receive(output, RESPONSE, RESPONSE_LIMIT), None))
    assert [item[1] for item in replies] == [0, 0, Refusal.STALE_CLAIM, 0, 0, Refusal.BINDING, 0, 0, 0]
    assert [row["admission_id"] for row in json.loads(replies[4][3])["pending"]] == [head.admission_id, follower.admission_id]
    assert replies[6][3] == replies[7][3]
    assert [row["admission_id"] for row in json.loads(replies[8][3])["pending"]] == [follower.admission_id]
    _verify_successor_claim(owner, sid)


def test_closed_compressed_session_lists_and_resumes_in_next_epoch(enrolled_store):
    store, first, database = enrolled_store
    home = database.parent
    scope = str(home / "sessions")
    sid, child = seed_local_receipt(store, first.epoch, home)
    _append_fixture_transcript(store, child)
    foreign = SessionId("another-owner-history")
    store.sessions.create(NewSession(foreign, "local", profile_name="fenko", user_id="another-owner"))
    owner = SessionOwner(store, first, recover_storage(store, first.epoch, routing_scope=scope))
    owner.publish_recovered(_LOCAL_PRINCIPAL, routing_scope=scope)
    binding = first.encode()
    output = BytesIO()
    owner.serve(_request_bytes(((1, Operation.RECOVERY, b"", None), (2, Operation.END_IDLE, sid.encode(), None),
                                (3, Operation.END_IDLE, sid.encode(), None)), binding), output)
    output.seek(0)
    frames = list(iter(lambda: receive(output, RESPONSE, RESPONSE_LIMIT), None))
    assert frames[1][3] == frames[2][3]
    assert json.loads(frames[1][3])["end_reason"] == "desktop_close"

    instance = "f" * 32
    offer = replace(first, generation="e" * 32, instance=instance, epoch=store.runtime.begin_epoch(instance_id=instance))
    successor = SessionOwner(store, offer, recover_storage(store, offer.epoch, routing_scope=scope))
    successor.publish_recovered(_LOCAL_PRINCIPAL, routing_scope=scope)
    output = BytesIO()
    successor.serve(_request_bytes(((1, Operation.RECOVERY, b"", None), (2, Operation.LIST, b"", None),
                                    (3, Operation.RESUME, sid.encode(), None),
                                    (4, Operation.RESUME, foreign.encode(), None)), offer.encode()), output)
    output.seek(0)
    frames = list(iter(lambda: receive(output, RESPONSE, RESPONSE_LIMIT), None))
    assert frames[3][1] == Refusal.MISSING
    listed = json.loads(frames[1][3])["sessions"]
    assert [(row["session_id"], row["lineage_root"], row["end_reason"]) for row in listed] == [
        (child, sid, "desktop_close")]
    retained = json.loads(frames[2][3])
    assert retained["target"] == child
    canonical = store.messages.read_resume_conversations(child)
    for view in ("model", "display"):
        assert [item["role"] for item in retained[view]] == ["user", "assistant"]
        assert retained[view] == [row.as_openai_message() for row in getattr(canonical, view)]


@contextmanager
def _deterministic_stream(nonce, requests):
    output = BytesIO()

    class Request(BytesIO):
        def flush(self):
            raw = self.getvalue()
            version, kind, size, generation = _HEADER.unpack(raw[:_HEADER.size])
            assert (version, kind, generation) == (1, _Frame.BEGIN, nonce.encode())
            body = raw[_HEADER.size:]
            assert len(body) == size
            context = json.loads(body)
            requests.append(context)
            for chunk in _canonical_provider_reply(context):
                output.write(_HEADER.pack(version, _Frame.CHUNK, len(chunk), generation) + chunk)
            output.write(_HEADER.pack(version, _Frame.END, 0, generation))
            output.seek(0)

    yield ProviderStream(Request(), output, nonce)


def _bound_owner(store, offer, home, sid, open_stream):
    scope = str(home / "sessions")
    owner = SessionOwner(store, offer, recover_storage(store, offer.epoch, routing_scope=scope))
    owner.publish_recovered(_LOCAL_PRINCIPAL, routing_scope=scope)
    owner.bind_text_provider(sid, "approved fixture", open_stream)
    return owner


def test_bound_provider_turn_replays_receipt_and_uses_retained_context(enrolled_store):
    store, first, database = enrolled_store
    home = database.parent
    sid, _ = seed_local_receipt(store, first.epoch, home, compressed=False)
    requests = []
    grants = []

    def open_stream(nonce):
        grants.append(nonce)
        return _deterministic_stream(nonce, requests)

    def run_turn(offer, request):
        owner = _bound_owner(store, offer, home, sid, open_stream)
        frames = ((1, Operation.RECOVERY, b"", None), (2, Operation.TURN, request, None),
                  (3, Operation.TURN, request, None), (4, Operation.RESUME, sid.encode(), None))
        replies = BytesIO()
        owner.serve(_request_bytes(frames, offer.encode()), replies)
        replies.seek(0)
        responses = list(iter(lambda: receive(replies, RESPONSE, RESPONSE_LIMIT), None))
        assert [frame[1] for frame in responses] == [0] * 4
        assert responses[1][3] == responses[2][3]
        assert json.loads(responses[1][3])["admission"]["outcome"] == "completed"
        return json.loads(responses[3][3])

    before = run_turn(first, b"first\0Name?")
    instance = "f" * 32
    next_epoch = store.runtime.begin_epoch(instance_id=instance)
    offer = replace(first, epoch=next_epoch, instance=instance, generation="b" * 32)
    after = run_turn(offer, b"second\0Again?")
    assert len(requests) == len(set(grants)) == 2
    for view in ("model", "display"):
        assert after[view][:2] == before[view]
        assert [row["content"] for row in after[view]] == ["Name?", "Fenko", "Again?", "Fenko again"]


def _pause_canonical_turn(home, offer, sid, stage, signal):
    requests = []
    with signal, open_persistence(profile_scope(home=home), eager=True) as store:
        owner = _bound_owner(store, offer, home, sid, lambda nonce: _deterministic_stream(nonce, requests))

        def pause(*_args, **_kwargs):
            store.admissions.admit(epoch=offer.epoch, principal_id=_LOCAL_PRINCIPAL, session_id=sid,
                                   request_id="follower", payload={"text": "Again?"})
            signal.send(requests)
            signal.recv()
            raise RuntimeError("fixture parent did not terminate the storage owner")

        hooks = {
            "claimed": patch.object(owner, "_provider_grant", side_effect=pause),
            "provider-complete": patch("gateway.session_results.finish_result", side_effect=pause),
            "committed": patch("gateway.session_settlement_recovery.publish_terminal", side_effect=pause),
        }
        frames = ((1, Operation.RECOVERY, b"", None), (2, Operation.TURN, b"crash\0Name?", None))
        with hooks[stage]:
            owner.serve(_request_bytes(frames, offer.encode()), BytesIO())


@pytest.mark.parametrize("stage", ["claimed", "provider-complete", "committed"])
def test_canonical_turn_survives_owner_death_at_durable_boundaries(enrolled_store, stage):
    store, first, database = enrolled_store
    home = database.parent
    sid, _ = seed_local_receipt(store, first.epoch, home, compressed=False)
    store.close()

    process_context = multiprocessing.get_context("spawn")
    receiver, sender = process_context.Pipe()
    with receiver, sender:
        child = process_context.Process(target=_pause_canonical_turn, args=(home, first, sid, stage, sender))
        child.start()
        try:
            assert receiver.poll(20), f"storage owner did not reach {stage}, exit={child.exitcode}"
            expected_requests = [] if stage == "claimed" else [[["user", "Name?"]]]
            assert receiver.recv() == expected_requests
        finally:
            if child.is_alive():
                child.kill()
            child.join(timeout=10)
            assert not child.is_alive()
            child.close()

    complete = stage == "committed"
    expected = [("user", "Name?"), ("assistant", "Fenko")] if complete else []
    provider_requests = []
    with open_persistence(profile_scope(home=home), eager=True) as reopened:
        instance = "d" * 32
        epoch = reopened.runtime.begin_epoch(instance_id=instance)
        recovered = reopened.admissions.recover(epoch=epoch)
        assert recovered == (0 if complete else 1)
        head, follower = reopened.admissions.list(session_id=sid, pending_only=False)
        assert (head.status, head.outcome) == (("terminal", "completed") if complete else ("unknown", None))
        assert (follower.request_id, follower.status) == ("follower", "queued")
        successor = replace(first, epoch=epoch, instance=instance, generation="e" * 32, recovered=recovered)
        owner = _bound_owner(reopened, successor, home, sid, lambda nonce: _deterministic_stream(nonce, provider_requests))
        history = reopened.messages.read_resume_conversations(sid)
        for projection in (history.model, history.display):
            assert [(row.role, row.content) for row in projection] == expected
        if complete:
            replay = asyncio.run(owner._run_text_turn("crash", "Name?", streaming=False))
            assert (replay["admission"]["admission_id"], replay["response"]) == (head.admission_id, "Fenko")
            assert not provider_requests
            followup = asyncio.run(owner._run_text_turn("follower", "Again?", streaming=False))
            assert (followup["admission"]["admission_id"], followup["response"]) == (follower.admission_id, "Fenko again")
            assert provider_requests == [[list(row) for row in (*expected, ("user", "Again?"))]]
            expected += [("user", "Again?"), ("assistant", "Fenko again")]
        else:
            for request, prompt in (("crash", "Name?"), ("follower", "Again?")):
                with pytest.raises(AuthorityRefusal, match="unknown_execution"):
                    asyncio.run(owner._run_text_turn(request, prompt, streaming=False))
            assert not provider_requests
        settled_history = reopened.messages.read_resume_conversations(sid)

    with open_persistence(profile_scope(home=home), eager=True) as final_store:
        final_epoch = final_store.runtime.begin_epoch(instance_id="f" * 32)
        assert final_epoch == epoch + 1
        assert final_store.admissions.recover(epoch=final_epoch) == 0
        history = final_store.messages.read_resume_conversations(sid)
        assert history == settled_history
        for projection in (history.model, history.display):
            assert [(row.role, row.content) for row in projection] == expected


def test_provider_settlement_rolls_back_transcript_and_result_on_terminal_write_failure(enrolled_store):
    store, offer, database = enrolled_store
    sid = SessionId("atomic-fenko-turn")
    store.sessions.create(NewSession(sid, "local", profile_name="fenko"))
    admissions = store.admissions
    admitted, _ = admissions.admit(epoch=offer.epoch, principal_id="fixture", session_id=sid,
                                  request_id="atomic", payload={"text": "Name?"})
    claim = admissions.claim(epoch=offer.epoch, session_id=sid)
    kwargs = dict(epoch=offer.epoch, admission_id=admitted.admission_id, generation=claim.generation,
                  outcome="completed", result={"result": {"final_response": "Fenko", "messages": []}},
                  completion=CompletedTextTurn(sid, claim.transcript_mark, "Fenko"))
    with closing(sqlite3.connect(database)) as connection:
        connection.execute("CREATE TRIGGER lose_terminal_receipt BEFORE UPDATE OF status ON session_admissions "
                           "WHEN NEW.status = 'terminal' BEGIN SELECT RAISE(ABORT, 'fixture interruption'); END")
        with pytest.raises(PermanentStoreError, match="fixture interruption"):
            admissions.settle(**kwargs)
        assert admissions.list(session_id=sid)[0].status == "started"
        assert admissions.settled_result(admission_id=admitted.admission_id) is None
        assert not store.messages.read_resume_conversations(sid).model
        assert not store.messages.read_resume_conversations(sid).display
        connection.execute("DROP TRIGGER lose_terminal_receipt")

    assert admissions.settle(**kwargs).outcome == "completed"
    with pytest.raises(AuthorityRefusal, match="stale_generation"):
        admissions.settle(**kwargs)
    history = store.messages.read_resume_conversations(sid)
    for projection in (history.model, history.display):
        assert [(row.role, row.content) for row in projection] == [("user", "Name?"), ("assistant", "Fenko")]


@pytest.mark.asyncio
async def test_trusted_owner_cancels_claim_while_provider_is_opening(enrolled_store):
    store, offer, database = enrolled_store
    scope = str(database.parent / "sessions")
    sid, _ = seed_local_receipt(store, offer.epoch, database.parent, compressed=False)
    entered, ready = Event(), Event()

    @contextmanager
    def open_stream(_nonce):
        entered.set()
        assert ready.wait(3)
        yield None  # A pre-dispatch cancel must skip stream.start().

    owner = SessionOwner(store, offer, recover_storage(store, offer.epoch, routing_scope=scope))
    owner.publish_recovered(_LOCAL_PRINCIPAL, routing_scope=scope)
    owner.bind_text_provider(sid, "approved fixture", open_stream)
    started = await owner._run_text_turn("stop-before-dispatch", "Name?", streaming=True)
    admission = started["admission"]
    control = f"{admission['admission_id']}\0{admission['execution_generation']}".encode()
    try:
        assert await asyncio.to_thread(entered.wait, 3)
        assert await owner._turn_control(Operation.INTERRUPT_TURN, control) == (0, {"status": "requested"})
    finally:
        ready.set()
    result = await asyncio.wait_for(owner._exchange.task, 3)
    assert (result["admission"]["outcome"], result["response"]) == ("interrupted", "")
    assert not store.messages.read_resume_conversations(sid).model


def test_client_pipe_eof_interrupts_the_active_canonical_claim(enrolled_store):
    store, offer, database = enrolled_store
    scope = str(database.parent / "sessions")
    sid, _ = seed_local_receipt(store, offer.epoch, database.parent, compressed=False)
    streaming, cancelled = Event(), Event()

    class ClientPipe(BytesIO):
        def read(self, size=-1):
            data = super().read(size)
            if not data:
                assert streaming.wait(3)
            return data

    class Stream:
        def start(self, payload):
            assert json.loads(payload) == [["user", "Name?"]]

        def chunks(self):
            yield b"partial"
            streaming.set()
            assert cancelled.wait(3)
            raise ProviderCancelled("fixture provider acknowledged cancellation")

        def cancel(self):
            cancelled.set()

    @contextmanager
    def open_stream(_nonce):
        yield Stream()

    owner = SessionOwner(store, offer, recover_storage(store, offer.epoch, routing_scope=scope))
    owner.publish_recovered(_LOCAL_PRINCIPAL, routing_scope=scope)
    owner.bind_text_provider(sid, "approved fixture", open_stream)
    frames = ((1, Operation.RECOVERY, b"", None), (2, Operation.START_TURN, b"closed-pipe\0Name?", None))
    owner.serve(ClientPipe(_request_bytes(frames, offer.encode()).getvalue()), BytesIO())
    receipt, = store.admissions.list(session_id=sid, pending_only=False)
    assert (receipt.status, receipt.outcome) == ("terminal", "interrupted")
    assert not store.messages.read_resume_conversations(sid).model
