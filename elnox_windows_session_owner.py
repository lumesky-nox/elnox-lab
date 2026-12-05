"""Trusted Windows session operations over the enrolled canonical repositories."""

import asyncio
import codecs
from collections.abc import Mapping
from dataclasses import asdict, dataclass, field
from hashlib import sha256
import json
import re
from threading import Lock
from types import SimpleNamespace
from uuid import uuid4

from elnox_windows_session_wire import (
    COMMAND_LIMIT, REQUEST, REQUEST_LIMIT, RESPONSE, RESPONSE_LIMIT, Operation, Refusal, receive, send,
)
from elnox_windows_provider import PROVIDER_REQUEST_LIMIT, ProviderCancelled, ProviderFailed, ProviderRefusal
from persistence.authority.admissions import CompletedTextTurn
from persistence.conversation.messages import ResumeTooLarge
from persistence.conversation.sessions import NewSession, SessionOrder, SessionQuery, SessionWindow
from persistence.core.errors import AuthorityRefusal
from persistence.core.identity import SessionId


_SESSION_ID = re.compile(rb"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
_ADMISSION_ID = re.compile(rb"[a-f0-9]{32}")
_CLAIM_GENERATION = re.compile(rb"[1-9][0-9]{0,18}")
_TRANSCRIPT_ROWS = 256
_RECOVERY_BINDINGS = 64
_PENDING_RECEIPTS = 64
_LIST_ROWS = 64


@dataclass
class _ProviderExchange:
    claim: dict
    changed: asyncio.Event = field(default_factory=asyncio.Event)
    chunks: list[str] = field(default_factory=list)
    lock: Lock = field(default_factory=Lock)
    stream: object | None = None
    cancel_requested: bool = False
    finished: bool = False
    task: asyncio.Task | None = None

    def cancel(self):
        with self.lock:
            if self.finished:
                return False
            if not self.cancel_requested and self.stream is not None:
                try:
                    self.stream.cancel()
                except (ProviderRefusal, OSError):
                    return False
            self.cancel_requested = True
            return True


def _owned_local_lineage(store, binding):
    return all((row := store.sessions.get(member)) is not None and row.profile_name == "fenko"
               for member in binding.lineage)


def _recover_local_receipts(store, epoch):
    from gateway.session import build_session_key
    from gateway.session_local_recovery import check_local_receipt, standalone_local_source
    from gateway.session_policy import restore_policy

    restored = refused = adopted = 0
    for sid in store.bindings.boot_session_ids():
        try:
            receipt = store.bindings.receipt(sid)
            check_local_receipt(store, sid, receipt, standalone_local_source, build_session_key)
            restore_policy(receipt.policy)
            target = store.bindings.restorable(receipt)
            if not _owned_local_lineage(store, target):
                raise ValueError("Windows local receipt crosses profiles")
            if target != receipt:
                check_local_receipt(store, sid, target, standalone_local_source, build_session_key)
        except (ValueError, KeyError, TypeError, AttributeError):
            # Preserve invalid receipts and never publish their routes or policy.
            refused += 1
            continue
        if target != receipt:
            store.bindings.adopt_untracked_compression(epoch=epoch, session_id=sid, expected=receipt)
            if store.bindings.receipt(sid) != target:
                raise RuntimeError("Windows local receipt did not retain its adopted target")
            adopted += 1
        restored += 1
    return restored, refused, adopted


def _release_interrupted_markers(store, routing_scope):
    from gateway.session_authorities import stored_admission_owner

    unknown = store.admissions.pending_targets(statuses=frozenset({"unknown"}))
    if not unknown:
        return 0
    released = 0
    for route, raw in store.routing.load_routing_entries(routing_scope=routing_scope).items():
        try:
            entry = json.loads(raw)
        except (ValueError, TypeError, RecursionError):
            continue
        if not isinstance(entry, dict) or not entry.get("active_turn_token"):
            continue
        sid = entry.get("session_id")
        if not isinstance(sid, str) or entry.get("session_key") != route:
            continue
        row = store.sessions.get(SessionId(sid))
        if row is None or row.profile_name != "fenko" or stored_admission_owner(store, row.session_id) not in unknown:
            continue
        if store.routing.route_retired(route, raw):
            continue
        # The epoch has sole custody and publishes the repository only after recovery.
        # Preserve the routing row and all metadata besides the interrupted marker pair.
        entry.update(active_turn_token=None, active_turn_started_at=None)
        store.routing.upsert_routing_entry(route, json.dumps(entry), routing_scope=routing_scope)
        released += 1
    return released


def recover_storage(store, epoch, *, routing_scope):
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
    local, refused, adopted = _recover_local_receipts(store, epoch)
    markers = _release_interrupted_markers(store, routing_scope)
    return {"owners_backfilled": owners, "compression_sources_backfilled": compression,
            "handed_off_receipts": len(handed_off), "local_receipts_recovered": local,
            "local_receipts_refused": refused, "local_compressions_adopted": adopted,
            "interrupted_markers": markers}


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
        self._authority = self._actor = None
        self._bound = {}
        self._turn_provider = None
        self._exchange = None

    def bind_text_provider(self, session_id, identity, open_stream):
        """Install one trusted launch's text-only provider route before readiness."""
        if self._turn_provider is not None or session_id not in self._bound or not identity:
            raise ValueError("text provider requires one enrolled live session")
        self._turn_provider = (session_id, identity, open_stream)

    def publish_recovered(self, subject, *, routing_scope):
        """Publish the admitted subject's recovered bindings under the current trusted lease."""
        from gateway.config import GatewayConfig
        from gateway.session import SessionStore
        from gateway.session_authority import SessionAuthority
        from gateway.session_contract import SessionActor
        from gateway.session_local_recovery import prepare_local_session

        if not subject or self.store.runtime.current_epoch() != self.epoch.epoch:
            raise ValueError("Windows authority publication requires the admitted subject and epoch")
        if self._authority is not None:
            if self._actor.subject != subject:
                raise ValueError("Windows live authority already has an enrolled subject")
            return
        profile = self.store.scope.profile_dir
        sessions_dir = profile / "sessions"
        if routing_scope != str(sessions_dir):
            raise ValueError("Windows authority routing scope differs from the enrolled profile")
        config = GatewayConfig(sessions_dir=sessions_dir, multiplex_profiles=False, write_sessions_json=False)
        routes = SessionStore(sessions_dir, config, persistence=self.store)
        # The trusted launch admits only SQLite-backed routes. A legacy JSON mirror may
        # contain a foreign route or an unverified path and is outside this boundary.
        routes._loaded = routes._routing_db_loaded = True
        runner = SimpleNamespace(session_store=routes, config=config, adapters={}, _draining=False)
        authority = SessionAuthority(runner, profile_id=str(profile), instance_id=self.epoch.instance,
                                     epoch=self.epoch.epoch, persistence=self.store, schedule_execution=False)
        entries = self.store.routing.load_routing_entries(routing_scope=routing_scope)
        published = {}
        for sid in self.store.bindings.boot_session_ids():
            if not _SESSION_ID.fullmatch(sid.encode("utf-8")):
                continue
            try:
                binding = self.store.bindings.receipt(sid)
                if (binding.principal_id != subject or len(binding.lineage) > _TRANSCRIPT_ROWS
                        or any(not _SESSION_ID.fullmatch(member.encode("utf-8")) for member in binding.lineage)
                        or not _owned_local_lineage(self.store, binding)):
                    continue
                item = prepare_local_session(authority, sid, catch_up=False)
                _, _, route, _, _ = item
                self._publish_binding(authority, sid, binding, item, entries.get(route))
            except (ValueError, TypeError, KeyError, AttributeError):
                continue  # Incompatible bindings remain durable and unavailable in this generation.
            published[sid] = {"session_id": sid, "route": route, "target": binding.current_target,
                              "lineage": list(binding.lineage)}
            if len(published) > _RECOVERY_BINDINGS:
                raise ValueError("Windows live recovery exceeded the admitted binding budget")
        if self.store.runtime.current_epoch() != self.epoch.epoch:
            raise ValueError("Windows live recovery lost its authority epoch")
        self._authority = authority
        capabilities = frozenset({"session:read", "session:submit", "session:control"})
        self._actor = SessionActor(subject, authority.profile_id, capabilities, self.epoch.generation)
        self._bound = published

    @staticmethod
    def _publish_binding(authority, sid, binding, item, raw):
        from gateway.session_local_recovery import publish_local_session

        routes = authority.runner.session_store
        route = binding.route
        if authority.persistence.routing.route_retired(route, json.dumps({"session_id": binding.current_target})):
            raise ValueError("Windows local binding no longer owns its route")
        with routes._lock:
            if raw is not None:
                current = routes._routing_entry_from_json(route, raw)
                if current is None or current.session_key != route or current.session_id != binding.current_target:
                    raise ValueError("Windows local binding conflicts with the durable route")
                routes._entries[route] = current
            try:
                publish_local_session(authority, sid, item, route_proof=(None, False))
            except AuthorityRefusal:
                routes._entries.pop(route, None)
                raise

    def _bound_ref(self, raw):
        from gateway.session_contract import SessionRef

        if not _SESSION_ID.fullmatch(raw):
            return Refusal.INPUT, None
        sid = raw.decode("ascii")
        if sid not in self._bound:
            return Refusal.MISSING, None
        return 0, SessionRef(self._authority.profile_id, sid)

    def _project(self, record):
        result = asdict(record)
        result["ref"]["profile_id"] = self.epoch.profile
        return result

    async def _inspect(self, tag, raw):
        refusal, ref = self._bound_ref(raw)
        if refusal:
            return refusal, None
        authority = self._authority
        try:
            if tag == Operation.RESOLVE:
                return 0, self._project(await authority.resolve(self._actor, ref))
            authority.authorize(self._actor, ref, "session:read")
            pending = authority._pending_rows(ref)
            if len(pending) > _PENDING_RECEIPTS:
                return Refusal.LIMIT, None
            return 0, {"pending": [self._project(authority._receipt(row)) for row in pending
                                   if row["principal_id"] == self._actor.subject]}
        except AuthorityRefusal:
            return Refusal.AUTHORITY, None

    async def _settle_admission(self, ref, admission_id, generation):
        from gateway.session_runtime_workers import mutation_tasks

        authority = self._authority
        if generation is None:
            receipt = await authority.cancel_queued(self._actor, ref, admission_id)
        else:
            receipt = await authority.resolve_unknown(self._actor, ref, admission_id, generation)
        while tasks := mutation_tasks(authority):
            await asyncio.gather(*tasks)
        return self._project(receipt)

    async def _mutate_admission(self, tag, raw):
        fields = raw.split(b"\0")
        discard = tag == Operation.DISCARD
        if len(fields) != (3 if discard else 2) or not _ADMISSION_ID.fullmatch(fields[1]):
            return Refusal.INPUT, None
        if discard and not _CLAIM_GENERATION.fullmatch(fields[2]):
            return Refusal.INPUT, None
        refusal, ref = self._bound_ref(fields[0])
        if refusal:
            return refusal, None
        aid = fields[1].decode("ascii")
        row = self.store.admissions.get(admission_id=aid)
        if row is None or row.target_session_id != ref.session_id or row.principal_id != self._actor.subject:
            return Refusal.MISSING, None
        # Only a previous owner's unknown viewer input may be explicitly discarded over
        # this diagnostic channel. The canonical authority checks and commits the generation.
        generation = int(fields[2]) if discard else None
        if discard:
            from gateway.session_authority import admission_row
            from gateway.session_operator import is_viewer_input

            if row.owner_epoch == self.epoch.epoch or not is_viewer_input(admission_row(row)):
                return Refusal.AUTHORITY, None
        try:
            return 0, await self._settle_admission(ref, aid, generation)
        except AuthorityRefusal as exc:
            return (Refusal.STALE_CLAIM if exc.reason == "stale_generation" else Refusal.AUTHORITY), None

    def _owns_row(self, row):
        return (row is not None and row.profile_name == self.epoch.profile
                and (self._actor is None or row.user_id == self._actor.subject))

    def _list_sessions(self):
        from gateway.session_policy import STORED_AS_LOCAL, SURFACES

        local_sources = {"local", *STORED_AS_LOCAL, *(SURFACES[source] for source in STORED_AS_LOCAL)}
        query = SessionQuery(sources=tuple(sorted(local_sources)), order=SessionOrder.LAST_ACTIVE)
        entries = self.store.sessions.list_sessions(query, SessionWindow(limit=_LIST_ROWS), compact_rows=True)
        sessions = []
        for entry in entries:
            lineage = entry.lineage_ids
            if not self._owns_row(entry.session) or not all(
                    self._owns_row(self.store.sessions.get(sid)) for sid in lineage):
                continue
            sessions.append({**_session_metadata(entry.session), "last_active": entry.last_active,
                             "lineage_root": entry.lineage_root_id, "lineage": list(lineage)})
        return 0, {"sessions": sessions}

    def _end_idle(self, raw):
        refusal, ref = self._bound_ref(raw)
        if refusal:
            return refusal, None
        try:
            self._authority.authorize(self._actor, ref, "session:control")
            target = self._bound[ref.session_id]["target"]
            self.store.bindings.end_idle(epoch=self.epoch.epoch, session_id=ref.session_id,
                                         target_id=target, reason="desktop_close")
        except AuthorityRefusal:
            return Refusal.AUTHORITY, None
        return 0, _session_metadata(self.store.sessions.get(target))

    def _model_payload(self, target, text):
        self.store.messages.assert_resume_safe(target, max_messages=_TRANSCRIPT_ROWS)
        context = self.store.messages.read_resume_conversations(target).model
        messages = [(row.role, row.content) for row in context]
        if any(role not in {"user", "assistant"} or not isinstance(content, str) for role, content in messages):
            raise AuthorityRefusal("invalid_params")
        body = json.dumps([*messages, ("user", text)], separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        if len(body) > PROVIDER_REQUEST_LIMIT:
            raise AuthorityRefusal("invalid_params")
        return body

    def _provider_grant(self, ref, claim, identity):
        row = self.store.admissions.get(admission_id=claim["admission_id"])
        if (self.store.runtime.current_epoch() != self.epoch.epoch or row is None
                or (row.owner_epoch, row.target_session_id, row.generation, row.status) !=
                (self.epoch.epoch, ref.session_id, claim["generation"], "started")):
            raise AuthorityRefusal("stale_generation")
        scope = json.dumps((ref.session_id, row.admission_id, row.generation, identity), separators=(",", ":"))
        return sha256(self._binding + scope.encode("utf-8")).hexdigest()[:32]

    def _text_delta(self, ref, exchange, text):
        if self._authority.executing.get(ref.session_id) != exchange.claim["generation"]:
            return
        self._authority.publish_execution(ref.session_id, exchange.claim["generation"], "message.delta", {"text": text})
        exchange.chunks.append(text)
        exchange.changed.set()

    def _stream_text(self, exchange, nonce, body, open_stream, emit):
        decoder = codecs.getincrementaldecoder("utf-8")()
        chunks = []
        try:
            with exchange.lock:
                if exchange.cancel_requested:
                    raise ProviderCancelled("turn stopped before provider dispatch")
            with open_stream(nonce) as stream:
                with exchange.lock:
                    if exchange.cancel_requested:
                        raise ProviderCancelled("turn stopped before provider dispatch")
                    stream.start(body)
                    exchange.stream = stream
                for data in stream.chunks():
                    if text := decoder.decode(data):
                        emit(text)
                        chunks.append(text)
                decoder.decode(b"", final=True)
        finally:
            with exchange.lock:
                exchange.finished = True
                exchange.stream = None
        if exchange.cancel_requested:
            raise ProviderRefusal("terminal response raced requested cancellation")
        if not chunks:
            raise ProviderFailed("provider completed without text")
        return "".join(chunks)

    async def _execute_text(self, ref, exchange, target, identity, open_stream):
        from gateway.session_authority import admission_row
        from gateway.session_results import finish_result
        from gateway.session_settlement_recovery import _mark_unknown, publish_terminal

        claim = exchange.claim
        loop = asyncio.get_running_loop()
        response, completion = "", None
        try:
            try:
                body = self._model_payload(target, claim["payload"]["text"])
            except (AuthorityRefusal, ResumeTooLarge, UnicodeError) as exc:
                raise ProviderFailed("claimed text exceeds the admitted context contract") from exc
            nonce = self._provider_grant(ref, claim, identity)
            def emit(text):
                loop.call_soon_threadsafe(self._text_delta, ref, exchange, text)
            response = await asyncio.to_thread(self._stream_text, exchange, nonce, body, open_stream, emit)
            completion = CompletedTextTurn(target, claim["transcript_mark"], response)
            outcome = "completed"
        except ProviderCancelled:
            outcome = "interrupted"
        except (ProviderFailed, UnicodeError):
            outcome = "failed"
        except (ProviderRefusal, OSError):
            _mark_unknown(self._authority, claim)
            current = self.store.admissions.get(admission_id=claim["admission_id"])
            return {"admission": self._project(self._authority._receipt(admission_row(current))), "response": ""}
        finally:
            self._authority.executing.pop(ref.session_id, None)
        settled, response = finish_result(self.store, epoch=self.epoch.epoch, row=claim, response=response,
                                          outcome=outcome, completion=completion)
        publish_terminal(self._authority, ref, claim, settled, response, None)
        return {"admission": self._project(self._authority._receipt(settled)), "response": response}

    async def _run_text_turn(self, request_id, text, *, streaming):
        from gateway.session_contract import SessionRef, Submission
        from gateway.session_results import admission_result

        session_id, identity, open_stream = self._turn_provider
        authority = self._authority
        ref = SessionRef(authority.profile_id, session_id)
        target = self._bound[session_id]["target"]
        receipt = await authority.submit(self._actor, Submission(request_id, ref, {"text": text}, "queue"))
        if receipt.status == "terminal":
            result = admission_result(self.store, receipt.admission_id)
            response = result["result"]["final_response"] if result else ""
            return {"admission": self._project(receipt), "response": response}
        if self._exchange is not None and not self._exchange.task.done():
            return {"admission": self._project(receipt), "response": ""}
        pending = self.store.admissions.list(session_id=session_id)
        if not pending or pending[0].admission_id != receipt.admission_id or pending[0].status != "queued":
            raise AuthorityRefusal("unknown_execution")
        claim, _ = await authority._claim_next(ref, authority.sessions[session_id])
        if not isinstance(claim, dict) or claim["admission_id"] != receipt.admission_id:
            raise AuthorityRefusal("admission_conflict")
        exchange = _ProviderExchange(claim)
        self._exchange = exchange
        exchange.task = asyncio.create_task(self._execute_text(ref, exchange, target, identity, open_stream))
        exchange.task.add_done_callback(lambda _: exchange.changed.set())
        if streaming:
            return {"admission": self._project(authority._receipt(claim)), "response": ""}
        return await exchange.task

    async def _turn(self, raw, *, streaming):
        request_id, _, prompt = raw.partition(b"\0")
        if not _SESSION_ID.fullmatch(request_id) or not prompt or b"\0" in prompt:
            return Refusal.INPUT, None
        try:
            return 0, await self._run_text_turn(request_id.decode("ascii"), prompt.decode("utf-8"), streaming=streaming)
        except (UnicodeError, ResumeTooLarge):
            return Refusal.INPUT, None
        except AuthorityRefusal:
            return Refusal.AUTHORITY, None

    async def _turn_control(self, tag, raw):
        fields = raw.split(b"\0")
        poll = tag == Operation.TURN_EVENTS
        if len(fields) != (3 if poll else 2) or not _ADMISSION_ID.fullmatch(fields[0]) or not _CLAIM_GENERATION.fullmatch(fields[1]):
            return Refusal.INPUT, None
        exchange = self._exchange
        if exchange is None or (exchange.claim["admission_id"], exchange.claim["generation"]) != (
                fields[0].decode("ascii"), int(fields[1])):
            return Refusal.STALE_CLAIM, None
        if not poll:
            return (0, {"status": "requested"}) if exchange.cancel() else (Refusal.STALE_CLAIM, None)
        if not re.fullmatch(rb"[0-9]{1,2}", fields[2]):
            return Refusal.INPUT, None
        if len(exchange.chunks) <= int(fields[2]) and not exchange.task.done():
            exchange.changed.clear()
            try:
                await asyncio.wait_for(exchange.changed.wait(), timeout=0.25)
            except TimeoutError:
                pass
        result = exchange.task.result() if exchange.task.done() else None
        return 0, {"chunks": exchange.chunks, "result": result}

    def _resume(self, raw):
        if not _SESSION_ID.fullmatch(raw):
            return Refusal.INPUT, None
        session_id = SessionId(raw.decode("ascii"))
        row = self.store.sessions.get(session_id)
        if not self._owns_row(row):
            return Refusal.MISSING, None
        target = session_id
        if self._actor is not None and self.store.bindings.binding_marks(session_id).policy:
            try:
                receipt = self.store.bindings.receipt(session_id)
                if (receipt.principal_id != self._actor.subject or len(receipt.lineage) > _TRANSCRIPT_ROWS
                        or not _owned_local_lineage(self.store, receipt)):
                    return Refusal.MISSING, None
                target = self.store.bindings.validate_lineage(receipt)
            except AuthorityRefusal:
                return Refusal.MISSING, None
        # Both projections can contain rows from the compression lineage. Validate the
        # complete lineage before projecting either view, including imported legacy rows.
        lineage = self.store.lineage.resume_lineage_ids(target)
        if len(lineage) > _TRANSCRIPT_ROWS:
            return Refusal.LIMIT, None
        for member in lineage:
            segment = self.store.sessions.get(member)
            if not self._owns_row(segment):
                return Refusal.MISSING, None
        try:
            self.store.messages.assert_resume_safe(target, max_messages=_TRANSCRIPT_ROWS)
        except ResumeTooLarge:
            return Refusal.LIMIT, None
        history = self.store.messages.read_resume_conversations(target)
        reply = {"session": _session_metadata(row), "model": [item.as_openai_message() for item in history.model],
                 "display": [item.as_openai_message() for item in history.display]}
        if target != session_id:
            reply["target"] = target
        return 0, reply

    def _replay_provider_session(self, raw):
        from gateway.session_contract import SessionRef

        epoch, separator, sequence = raw.partition(b"\0")
        if not separator or not re.fullmatch(rb"[A-Za-z0-9_.:-]{0,80}", epoch) or not re.fullmatch(rb"[0-9]{1,10}", sequence):
            return Refusal.INPUT, None
        session_id = self._turn_provider[0]
        ref = SessionRef(self._authority.profile_id, session_id)
        try:
            self._authority.authorize(self._actor, ref, "session:read")
        except AuthorityRefusal:
            return Refusal.AUTHORITY, None
        result = self._authority.sessions[session_id].event_stream.since(epoch.decode("ascii") or None, int(sequence))
        return 0, {**result, "open_requests": []}

    def _snapshot_provider_session(self, raw):
        from gateway.session_contract import SessionRef

        session_id = self._turn_provider[0]
        if raw != session_id.encode("ascii"):
            return Refusal.MISSING, None
        ref = SessionRef(self._authority.profile_id, session_id)
        try:
            self._authority.authorize(self._actor, ref, "session:read")
        except AuthorityRefusal:
            return Refusal.AUTHORITY, None
        stream = self._authority.sessions[session_id].event_stream
        # Canonical settlement and event publication belong to this same owner's event
        # loop. Serve history and the replay watermark in a single synchronous operation.
        with stream.lock:
            code, history = self._resume(raw)
            if code:
                return code, None
            pending = self._authority._pending_rows(ref)
            if len(pending) > _PENDING_RECEIPTS:
                return Refusal.LIMIT, None
            replay_epoch, sequence = stream.watermark()
            return 0, {**history, "handle": self._project(self._authority._handle(ref)), "replay_epoch": replay_epoch,
                       "last_sequence": sequence, "pending": [self._project(self._authority._receipt(row)) for row in pending
                                                              if row["principal_id"] == self._actor.subject]}

    async def _dispatch(self, tag, body):
        if tag == Operation.RECOVERY and not body and not self._initialized:
            self._initialized = True
            result = {"epoch": self.epoch.epoch, "profile": self.epoch.profile, "recovery": self.recovery}
            if self._turn_provider is not None:
                result["text_session"] = self._turn_provider[0]
            return 0, result
        if not self._initialized:
            return Refusal.OPERATION, None
        if tag == Operation.CREATE and not body:
            sid = SessionId(uuid4().hex)
            subject = self._actor.subject if self._actor is not None else None
            self.store.sessions.create(NewSession(sid, "local", profile_name=self.epoch.profile, user_id=subject))
            return 0, _session_metadata(self.store.sessions.get(sid))
        if tag == Operation.RESUME:
            return self._resume(body)
        if self._turn_provider is not None:
            if tag in {Operation.TURN, Operation.START_TURN}:
                return await self._turn(body, streaming=tag == Operation.START_TURN)
            if tag in {Operation.TURN_EVENTS, Operation.INTERRUPT_TURN}:
                return await self._turn_control(tag, body)
            if tag == Operation.SESSION_REPLAY:
                return self._replay_provider_session(body)
            if tag == Operation.SESSION_SNAPSHOT:
                return self._snapshot_provider_session(body)
        if tag == Operation.RECOVERED and not body and self._authority is not None:
            return 0, {"bindings": list(self._bound.values())}
        if self._authority is not None:
            if tag == Operation.LIST and not body:
                return self._list_sessions()
            if tag == Operation.END_IDLE:
                return self._end_idle(body)
            if tag in {Operation.RESOLVE, Operation.PENDING}:
                return await self._inspect(tag, body)
            if tag in {Operation.DISCARD, Operation.CANCEL}:
                return await self._mutate_admission(tag, body)
        return Refusal.OPERATION, None

    async def _step(self, sequence, tag, binding, body):
        if binding != self._binding:
            return Refusal.BINDING, None
        if sequence != self._sequence + 1:
            return Refusal.ORDER, None
        self._sequence = sequence
        if self.store.runtime.current_epoch() != self.epoch.epoch:
            return Refusal.SUPERSEDED, None
        return await self._dispatch(tag, body)

    def serve(self, reader, writer):
        asyncio.run(self._serve(reader, writer))

    async def _serve(self, reader, writer):
        try:
            for _ in range(COMMAND_LIMIT):
                frame = await asyncio.to_thread(receive, reader, REQUEST, REQUEST_LIMIT)
                if frame is None:
                    return
                code, result = await self._step(*frame)
                raw = b"" if result is None else json.dumps(result, separators=(",", ":"), allow_nan=False).encode("utf-8")
                if len(raw) > RESPONSE_LIMIT:
                    code, raw = Refusal.LIMIT, b""
                send(writer, RESPONSE, frame[0], code, self._binding, raw)
        finally:
            if self._exchange is not None:
                if not self._exchange.task.done():
                    self._exchange.cancel()
                await self._exchange.task
