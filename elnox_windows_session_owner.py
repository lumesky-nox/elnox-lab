"""Trusted Windows session operations over the enrolled canonical repositories."""

from collections.abc import Mapping
import json
import re
from uuid import uuid4

from elnox_windows_session_wire import (
    COMMAND_LIMIT, REQUEST, REQUEST_LIMIT, RESPONSE, RESPONSE_LIMIT, Operation, Refusal, receive, send,
)
from persistence.conversation.messages import ResumeTooLarge
from persistence.conversation.sessions import NewSession
from persistence.core.identity import SessionId


_SESSION_ID = re.compile(rb"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
_TRANSCRIPT_ROWS = 256


def recover_storage(store, epoch):
    """Run the durable, adapter-independent recovery steps under the native store lease."""
    from gateway.config import Platform
    from gateway.session_route_recovery import _messaging_platform

    if store.sessions.store_owner() != "fenko" or store.runtime.current_epoch() != epoch:
        raise ValueError("Windows session recovery differs from its durable scope")
    owners = store.sessions.backfill_session_owners(stamp="fenko")
    compression = store.lineage.stamp_legacy_compression_chains()
    # The admitted local runtime enrolls no plugin platforms. Preserve receipts on
    # unknown lanes for later review instead of guessing their ownership contract.
    lanes = frozenset(platform.value for platform in Platform if _messaging_platform(platform.value) is not None)
    handed_off = store.bindings.release_handed_off_receipts(epoch=epoch, lanes=lanes)
    return {"owners_backfilled": owners, "compression_sources_backfilled": compression,
            "handed_off_receipts": len(handed_off)}


def _session_metadata(row):
    return {"session_id": row.session_id, "profile": row.profile_name, "source": row.source,
            "created_source": row.created_source, "title": row.title, "started_at": row.started_at,
            "ended_at": row.ended_at, "end_reason": row.end_reason}


class SessionOwner:
    """One generation of a trusted, already leased and recovered Fenko store."""

    def __init__(self, store, epoch, recovery: Mapping[str, int]):
        if store.sessions.store_owner() != epoch.profile or store.runtime.current_epoch() != epoch.epoch:
            raise ValueError("Windows session owner differs from its durable scope")
        self.store = store
        self.epoch = epoch
        self.recovery = dict(recovery)
        self._binding = epoch.encode()
        self._sequence = 0
        self._initialized = False

    def _resume(self, raw):
        if not _SESSION_ID.fullmatch(raw):
            return Refusal.INPUT, None
        session_id = SessionId(raw.decode("ascii"))
        row = self.store.sessions.get(session_id)
        if row is None or row.profile_name != self.epoch.profile:
            return Refusal.MISSING, None
        # Both projections can contain rows from the compression lineage. Validate the
        # complete lineage before projecting either view, including imported legacy rows.
        lineage = self.store.lineage.resume_lineage_ids(session_id)
        if len(lineage) > _TRANSCRIPT_ROWS:
            return Refusal.LIMIT, None
        for member in lineage:
            segment = self.store.sessions.get(member)
            if segment is None or segment.profile_name != self.epoch.profile:
                return Refusal.MISSING, None
        try:
            self.store.messages.assert_resume_safe(session_id, max_messages=_TRANSCRIPT_ROWS)
        except ResumeTooLarge:
            return Refusal.LIMIT, None
        history = self.store.messages.read_resume_conversations(session_id)
        return 0, {"session": _session_metadata(row),
                   "model": [item.as_openai_message() for item in history.model],
                   "display": [item.as_openai_message() for item in history.display]}

    def _dispatch(self, tag, body):
        if tag == Operation.RECOVERY and not body and not self._initialized:
            self._initialized = True
            return 0, {"epoch": self.epoch.epoch, "profile": self.epoch.profile, "recovery": self.recovery}
        if not self._initialized:
            return Refusal.OPERATION, None
        if tag == Operation.CREATE and not body:
            sid = SessionId(uuid4().hex)
            self.store.sessions.create(NewSession(sid, "local", profile_name=self.epoch.profile))
            return 0, _session_metadata(self.store.sessions.get(sid))
        if tag == Operation.RESUME:
            return self._resume(body)
        return Refusal.OPERATION, None

    def _step(self, sequence, tag, binding, body):
        if binding != self._binding:
            return Refusal.BINDING, None
        if sequence != self._sequence + 1:
            return Refusal.ORDER, None
        self._sequence = sequence
        if self.store.runtime.current_epoch() != self.epoch.epoch:
            return Refusal.SUPERSEDED, None
        return self._dispatch(tag, body)

    def serve(self, reader, writer):
        for _ in range(COMMAND_LIMIT):
            frame = receive(reader, REQUEST, REQUEST_LIMIT)
            if frame is None:
                return
            code, result = self._step(*frame)
            raw = b"" if result is None else json.dumps(result, separators=(",", ":"), allow_nan=False).encode("utf-8")
            if len(raw) > RESPONSE_LIMIT:
                code, raw = Refusal.LIMIT, b""
            send(writer, RESPONSE, frame[0], code, self._binding, raw)
