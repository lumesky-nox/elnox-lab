"""Run the real canonical profile-read route on an admitted Windows listener."""

import asyncio
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import re
from secrets import token_urlsafe
import sys
import tempfile
from time import perf_counter
from types import SimpleNamespace
from uuid import uuid4

from starlette.applications import Starlette
from starlette.responses import JSONResponse
import uvicorn

from elnox_gateway import _desktop_routes
from gateway.run_api import GatewayRuntimeAPI
from gateway.runtime_bootstrap import TicketStore
from gateway.session_authorities import SessionAuthorities
from windows_diagnostic_socket import DiagnosticSocket, FRAME_LIMIT
from windows_iocp_probe import run


_PROFILE_ROUTE = "/api/profiles/active"
_HEADER_LIMIT = 4096
_SOCKET_EPOCHS = frozenset({1, 2, 4})


class ReadinessProbe:
    """Scope the actual HTTP route to a diagnostic authority in scratch."""

    def __init__(self, port, generation, installation, epoch=None, storage=None):
        if not re.fullmatch(r"[0-9a-f]{32}", installation):
            raise ValueError("Windows ASGI probe requires an enrolled installation")
        self.installation = installation
        self.generation = generation
        self.instance = epoch.instance if epoch is not None else uuid4().hex
        self.epoch = epoch
        self.completions = 0
        self.complete = asyncio.Event()
        home = Path.cwd()
        authorities = SessionAuthorities(home)
        authorities.add(home, SimpleNamespace(instance_id=self.instance, profile_id=str(home)))
        self.store = TicketStore(self.instance, frozenset({str(home)}))
        descriptor = {"state": "starting", "instance_id": self.instance,
                      "served_profiles": [{"profile_id": str(home), "home": str(home)}]}
        self.runner = SimpleNamespace(_draining=False) if epoch is None else _construct_admitted_runner(home)
        if epoch is not None:
            if storage is None:
                raise RuntimeError("admitted runner requires a trusted session channel")
            self.transcript_digest = _verify_trusted_sessions(self.runner, epoch, storage)
            descriptor["authority_epoch"] = epoch.epoch
        self.runner.session_authorities = authorities
        self.runner.session_ticket_store = self.store
        self.runner.session_runtime_descriptor = descriptor
        self.home = home
        self.host = f"127.0.0.1:{port}"
        self.socket = (DiagnosticSocket(self.host, epoch, self.runner.admitted_sessions)
                       if epoch is not None and epoch.epoch in _SOCKET_EPOCHS else None)
        routes = _desktop_routes(self.runner, self.host, home, "fenko", installation)
        app = Starlette(routes=[route for route in routes if route.path == _PROFILE_ROUTE])
        app.router.redirect_slashes = False
        app.state.gateway_runner = self.runner
        self.canonical = GatewayRuntimeAPI(app, self.runner, SimpleNamespace(state=app.state))

    def mark_ready(self) -> tuple[str, ...]:
        # The native ticket gate requires ready here. This descriptor belongs only to the
        # single profile GET projection. The confined runtime has no ordinary start path.
        self.runner.session_runtime_descriptor["state"] = "ready"
        def mint(purpose):
            return self.store.mint(profile_id=str(self.home), subject=f"fixture:{self.generation}", purpose=purpose)

        if self.socket is not None:
            return mint("native-http"), mint("native-http"), self.socket.mint(), self.socket.mint()
        unexpected = mint("interactive") if self.epoch is None else token_urlsafe(32)
        return mint("native-http"), mint("native-http"), unexpected, mint("native-http")

    def drain(self) -> None:
        self.runner.session_runtime_descriptor["state"] = "draining"
        self.runner._draining = True
        self.store.revoke()
        if self.socket is not None:
            self.socket.tickets.revoke()

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            if scope["type"] == "websocket":
                if self.socket is None:
                    await send({"type": "websocket.close", "code": 1008})
                else:
                    await self.socket(scope, receive, send)
            return
        if scope.get("raw_path") != _PROFILE_ROUTE.encode("ascii"):
            await JSONResponse({"detail": "Not Found"}, status_code=404)(scope, receive, send)
            return
        headers = scope["headers"]
        if sum(len(key) + len(value) + 4 for key, value in headers) > _HEADER_LIMIT:
            await JSONResponse({"detail": "Request headers too large"}, status_code=431)(scope, receive, send)
            return
        if any(key == b"forwarded" or key.startswith(b"x-forwarded-") for key, _ in headers):
            await JSONResponse({"detail": "Unauthorized"}, status_code=401)(scope, receive, send)
            return
        authorized = False

        async def report(message):
            nonlocal authorized
            if message["type"] == "http.response.start" and message["status"] == 200:
                authorized = True
                message["headers"].extend((
                    (b"x-elnox-installation", self.installation.encode("ascii")),
                    (b"x-elnox-generation", self.generation.encode("ascii")),
                    (b"x-elnox-scope", b"confined-readiness-probe" if self.epoch is None else b"confined-runner-profile-probe"),
                ))
                if self.epoch is not None:
                    message["headers"].append((b"x-elnox-authority-epoch", str(self.epoch.epoch).encode("ascii")))
            await send(message)
            if authorized and message["type"] == "http.response.body" and not message.get("more_body"):
                self.completions += 1
                if self.completions == 2:
                    self.complete.set()

        await self.canonical(scope, receive, report)


def _construct_admitted_runner(home):
    search = tuple(sys.path)
    from gateway.run import GatewayRunner
    from gateway.config import GatewayConfig

    runner = GatewayRunner(GatewayConfig(sessions_dir=home / "sessions", multiplex_profiles=False,
                                         write_sessions_json=False, stt_enabled=False))
    if tuple(sys.path) != search or "site" in sys.modules or "hermes_bootstrap" in sys.modules:
        raise RuntimeError("GatewayRunner changed the admitted interpreter startup path")
    return runner


def _require_storage_refusal(storage, sequence, operation, binding, expected, body=b""):
    from elnox_windows_session_wire import REQUEST, RESPONSE, RESPONSE_LIMIT, receive, send

    reader, writer = storage
    send(writer, REQUEST, sequence, operation, binding, body)
    response = receive(reader, RESPONSE, RESPONSE_LIMIT)
    if response is None or response[:2] != (sequence, expected) or response[3]:
        raise RuntimeError(f"trusted session owner did not refuse operation with {expected.name}")


def _expect_repository_refusal(repository, operation, expected, body=b""):
    from elnox_windows_session_wire import SessionPipeRefused

    try:
        repository._request(operation, body)
    except SessionPipeRefused as exc:
        if exc.code is expected:
            return
    raise RuntimeError(f"trusted session repository did not refuse operation with {expected.name}")


def _verify_trusted_sessions(runner, epoch, storage):
    from elnox_windows_session_wire import Operation, Refusal, TrustedSessions

    binding = epoch.encode()
    foreign_profile = binding[:100] + b"scout" + binding[105:]
    _require_storage_refusal(storage, 1, Operation.CREATE, foreign_profile, Refusal.BINDING)
    if epoch.epoch > 1:
        stale = replace(epoch, epoch=epoch.epoch - 1).encode()
        _require_storage_refusal(storage, 1, Operation.CREATE, stale, Refusal.BINDING)
    runner._attach_admitted_sessions(TrustedSessions(*storage, epoch))
    repository = runner.admitted_sessions
    created = repository.create()
    if (created["profile"] != epoch.profile or created["source"] != "local"
            or not re.fullmatch(r"[a-f0-9]{32}", created["session_id"])):
        raise RuntimeError("trusted repository created the wrong canonical session")
    restored = repository.resume(created["session_id"])
    if restored != {"session": created, "model": [], "display": []}:
        raise RuntimeError("trusted repository did not commit its new session")
    retained_id = f"elnox-runtime-transcript-{epoch.installation}"
    retained = repository.resume(retained_id)
    expected = (("user", "Fenko Windows storage fixture"), ("assistant", "Retained canonical reply"))
    if retained["session"]["session_id"] != retained_id or retained["session"]["end_reason"] != "desktop_close":
        raise RuntimeError("trusted repository returned the wrong retained session")
    for view in ("model", "display"):
        if (tuple((row["role"], row["content"]) for row in retained[view]) != expected
                or any(not row.get("_row_id") for row in retained[view])):
            raise RuntimeError("trusted repository changed the canonical transcript projection")
    listed = repository.list_sessions()["sessions"]
    listed_ids = {row["session_id"] for row in listed}
    another_owner = f"elnox-runtime-other-owner-{epoch.installation}"
    if not {created["session_id"], retained_id} <= listed_ids or another_owner in listed_ids:
        raise RuntimeError("canonical Windows listing omitted its owned session rows")
    _verify_live_authority(repository, epoch, listed)
    if repository.text_session is not None:
        runner.text_turn_digests = _verify_canonical_turns(repository, epoch)
    _require_storage_refusal(storage, 2, Operation.CREATE, binding, Refusal.ORDER)
    _expect_repository_refusal(repository, 255, Refusal.OPERATION)
    _expect_repository_refusal(repository, Operation.RESUME, Refusal.INPUT, b"../state.db")
    foreign_id = f"elnox-runtime-foreign-{epoch.installation}".encode("ascii")
    _expect_repository_refusal(repository, Operation.RESUME, Refusal.MISSING, foreign_id)
    _expect_repository_refusal(repository, Operation.RESOLVE, Refusal.MISSING, foreign_id)
    _expect_repository_refusal(repository, Operation.RESUME, Refusal.MISSING, another_owner.encode())
    return hashlib.sha256(json.dumps(retained, sort_keys=True).encode()).hexdigest()


def _verify_live_authority(repository, epoch, listed):
    bindings = [item for item in repository.recovered()["bindings"] if item["session_id"] != repository.text_session]
    if len(bindings) != {1: 0, 3: 2}.get(epoch.epoch, 1):
        raise RuntimeError("unexpected canonical authority recovery publication")
    states = set()
    for local in bindings:
        sid, target = local["session_id"], local["target"]
        lineage = [sid] if sid == target else [sid, f"{sid}-child"]
        if (local != {"session_id": sid, "route": f"agent:main:local:dm:{sid}",
                      "target": lineage[-1], "lineage": lineage}
                or not re.fullmatch(r"local-[0-9a-f]{64}", sid)):
            raise RuntimeError("trusted authority changed the recovered canonical route or lineage")
        handle = repository.resolve(sid)
        if (handle["ref"] != {"profile_id": "fenko", "session_id": sid}
                or handle["instance_id"] != epoch.instance or handle["authority_epoch"] != epoch.epoch):
            raise RuntimeError("canonical authority resolved the wrong recovered session")
        state = handle["execution_state"]
        states.add(state)
        if state in {"running", "unknown"}:
            _verify_live_fifo(repository, sid, state)
        if epoch.epoch == 3 and target != sid:
            _verify_compressed_history(repository, sid)
            closed = repository.end_idle(sid)
            if (closed["session_id"], closed["end_reason"]) != (target, "desktop_close"):
                raise RuntimeError("Windows idle close did not select the compressed session tip")
            if repository.end_idle(sid) != closed:
                raise RuntimeError("Windows idle close changed its receipt on exact retry")
    if states != {1: set(), 2: {"running"}, 3: {"unknown", "idle"}}.get(epoch.epoch, {"idle"}):
        raise RuntimeError("canonical authority did not reflect the interrupted claim")
    if epoch.epoch >= 4:
        closed = [row for row in listed if row["lineage_root"] and row["end_reason"] == "desktop_close"]
        if len(closed) != 1:
            raise RuntimeError("Windows listing did not restore the closed compression lineage")
        _verify_compressed_history(repository, closed[0]["lineage_root"])


def _turn_history(repository, expected):
    history = repository.resume(repository.text_session)
    views = (history["model"], history["display"])
    for view in views:
        if (tuple((row["role"], row["content"]) for row in view) != expected
                or len({row["_row_id"] for row in view}) != len(expected)):
            raise RuntimeError("canonical provider reply changed its transcript ordering or message identities")
    return hashlib.sha256(json.dumps(views, sort_keys=True).encode()).hexdigest()


def _terminal_provider_receipt(repository):
    settled = repository.start_turn("turn-two", "Again?")
    receipt = settled["admission"]
    if (receipt["status"], receipt["outcome"], settled["response"]) != ("terminal", "completed", "Fenko again"):
        raise RuntimeError("fresh authority did not replay the previous epoch's successful settlement")
    return hashlib.sha256(json.dumps(receipt, sort_keys=True).encode()).hexdigest()


def _verify_canonical_turns(repository, epoch):
    first = (("user", "Name?"), ("assistant", "Fenko"))
    full = (*first, ("user", "Again?"), ("assistant", "Fenko again"))
    recovered = (*full, ("user", "Next?"), ("assistant", "Fenko again"))
    if epoch.epoch == 1:
        return {}  # The native WebSocket client runs this turn after listener admission.
    if epoch.epoch in {2, 3}:
        if epoch.epoch == 3:
            _exercise_interrupted_provider(repository, cancel=False)
        return {"first": _turn_history(repository, first)}
    if epoch.epoch == 4:
        return {"first": _turn_history(repository, first)}
    receipt = {"terminal-receipt": _terminal_provider_receipt(repository)}
    if epoch.epoch == 5:
        return {"both": _turn_history(repository, full), **receipt}
    if epoch.epoch == 6:
        _leave_provider_claim_started(repository)
        return {"both": _turn_history(repository, full), **receipt}
    if epoch.epoch == 7:
        both = _turn_history(repository, full)
        _settle_lost_provider_claim(repository, epoch)
        return {"both": both, **receipt,
                "after-recovery": _exercise_turn(repository, "after-crash", "Next?", "Fenko again", recovered)}
    if epoch.epoch == 8:
        return {"after-recovery": _turn_history(repository, recovered), **receipt}
    return {}


def _exercise_turn(repository, request_id, prompt, answer, history):
    start = repository.start_turn(request_id, prompt)["admission"]
    result, chunks = _read_turn_events(repository, start)
    receipt = result["admission"]
    if (result["response"], receipt["status"], receipt["outcome"], receipt["ref"]["session_id"]) != (
            answer, "terminal", "completed", repository.text_session):
        raise RuntimeError("canonical text executor did not settle the broker's result")
    if repository.turn(request_id, prompt) != result:
        raise RuntimeError("provider turn retry did not replay its terminal admission")
    if len(chunks) < 2 or "".join(chunks) != answer:
        raise RuntimeError("canonical provider stream changed its ordered output")
    return _turn_history(repository, history)


def _read_turn_events(repository, start, *, on_chunk=None):
    aid, generation = start["admission_id"], start["execution_generation"]
    chunks = []
    for _ in range(14):
        frame = repository.turn_events(aid, generation, len(chunks))
        if frame["chunks"][:len(chunks)] != chunks:
            raise RuntimeError("canonical provider changed a published chunk")
        if on_chunk and not chunks and frame["chunks"]:
            on_chunk(aid, generation)
        chunks = frame["chunks"]
        if frame["result"] is not None:
            return frame["result"], chunks
    raise RuntimeError("canonical provider did not reach its bounded terminal state")


def _exercise_interrupted_provider(repository, *, cancel):
    from elnox_windows_session_wire import Refusal, SessionPipeRefused

    def cancel_active(aid, generation):
        try:
            repository.interrupt_turn(aid, generation + 1)
        except SessionPipeRefused as exc:
            if exc.code != Refusal.STALE_CLAIM:
                raise
        else:
            raise RuntimeError("provider accepted an interrupt for a different claim generation")
        if repository.interrupt_turn(aid, generation)["status"] != "requested":
            raise RuntimeError("canonical provider did not accept the active interrupt")

    start = repository.start_turn("cancel" if cancel else "disconnect", "Stop?" if cancel else "Drop?")["admission"]
    result, chunks = _read_turn_events(repository, start, on_chunk=cancel_active if cancel else None)
    outcome, partial = ("interrupted", "Partial") if cancel else ("failed", "Incomplete")
    if (result["admission"]["outcome"], result["response"], chunks) != (outcome, "", [partial]):
        raise RuntimeError("cancelled or disconnected canonical provider committed an invalid result")


def _leave_provider_claim_started(repository):
    advance = repository.start_turn("lost-owner", "Lose?")["admission"]
    aid, generation = advance["admission_id"], advance["execution_generation"]
    for _ in range(8):
        frame = repository.turn_events(aid, generation, 0)
        if frame["result"] is not None:
            break
        if frame["chunks"] == ["Uncommitted"]:
            for key, prompt in (("after-crash", "Next?"), ("cancel-after-crash", "Later?")):
                if repository.start_turn(key, prompt)["admission"]["status"] != "queued":
                    raise RuntimeError("provider claimed a follower while its predecessor was running")
            return
    raise RuntimeError("the trusted owner did not hold a live partially streamed claim for termination")


def _settle_lost_provider_claim(repository, epoch):
    from elnox_windows_session_wire import Refusal, SessionPipeRefused

    sid = repository.text_session
    rows = repository.pending(sid)["pending"]
    if [row["status"] for row in rows] != ["unknown", "queued", "queued"]:
        raise RuntimeError("lost provider claim did not recover ahead of its followers")
    unknown, first, later = rows
    if unknown["authority_epoch"] != epoch.epoch - 1:
        raise RuntimeError("recovered provider claim lost its original epoch identity")
    try:
        repository.start_turn("after-crash", "Next?")
    except SessionPipeRefused as exc:
        if exc.code != Refusal.AUTHORITY:
            raise
    else:
        raise RuntimeError("canonical provider executed behind an unresolved predecessor")
    aid, generation = unknown["admission_id"], unknown["execution_generation"]
    discarded = repository.discard(sid, aid, generation)
    if discarded["outcome"] != "interrupted" or repository.discard(sid, aid, generation) != discarded:
        raise RuntimeError("lost provider claim did not resolve idempotently")
    cancelled = repository.cancel(sid, later["admission_id"])
    if cancelled["outcome"] != "cancelled":
        raise RuntimeError("queued provider follower did not cancel after recovery")
    if repository.start_turn("cancel-after-crash", "Later?") != {"admission": cancelled, "response": ""}:
        raise RuntimeError("cancelled provider follower did not replay its terminal receipt")
    if repository.pending(sid)["pending"] != [first]:
        raise RuntimeError("the wrong FIFO follower survived canonical provider recovery")


def _verify_compressed_history(repository, sid):
    history = repository.resume(sid)
    expected = (("user", "Fenko Windows storage fixture"), ("assistant", "Retained canonical reply"))
    for projection in ("model", "display"):
        if (tuple((row["role"], row["content"]) for row in history[projection]) != expected
                or any(not row.get("_row_id") for row in history[projection])):
            raise RuntimeError("Windows restore changed the compressed transcript")


def _verify_interactive_grant_binding(epoch, home):
    """Exercise the canonical ticket store inside the diagnostic without mounting RPC."""
    profile = str(home)
    binding = epoch.encode()
    store = TicketStore(epoch.instance, frozenset({profile}), runtime_binding=binding)
    ticket = store.mint(profile_id=profile, subject="diagnostic", purpose="interactive")
    foreign_install = "0" * 32 if epoch.installation != "0" * 32 else "1" * 32
    other_worker = "0" * 32 if epoch.generation != "0" * 32 else "1" * 32
    other_instance = "0" * 32 if epoch.instance != "0" * 32 else "1" * 32
    for wrong_profile, wrong_purpose, wrong_binding in (
            (profile, "native-http", binding), ("scout", "interactive", binding),
            (profile, "interactive", replace(epoch, installation=foreign_install).encode()),
            (profile, "interactive", replace(epoch, generation=other_worker).encode()),
            (profile, "interactive", replace(epoch, instance=other_instance).encode()),
            (profile, "interactive", None),
            (profile, "interactive", replace(epoch, epoch=epoch.epoch + 1).encode())):
        _require_grant_refusal(store, ticket, wrong_profile, wrong_purpose, wrong_binding)
    grant = store.redeem(ticket, profile_id=profile, purpose="interactive", runtime_binding=binding)
    if (grant["instance_id"], grant["profile_id"], grant["scope"]) != (epoch.instance, profile, "profile"):
        raise RuntimeError("Windows diagnostic grant changed its admitted scope")
    _require_grant_refusal(store, ticket, profile, "interactive", binding)
    store.TTL_SECONDS = 0
    expired = store.mint(profile_id=profile, subject="diagnostic", purpose="interactive")
    _require_grant_refusal(store, expired, profile, "interactive", binding)


def _require_grant_refusal(store, ticket, profile, purpose, binding):
    try:
        store.redeem(ticket, profile_id=profile, purpose=purpose, runtime_binding=binding)
    except PermissionError:
        return
    raise RuntimeError("Windows diagnostic redeemed a replayed or foreign gateway grant")


def _verify_live_fifo(repository, sid, state):
    from elnox_windows_session_wire import Refusal, SessionPipeRefused

    rows = repository.pending(sid)["pending"]
    head_state = "unknown" if state == "unknown" else "started"
    if [row["status"] for row in rows] != [head_state, "queued", "queued"]:
        raise RuntimeError("canonical live authority changed FIFO admission order")
    if repository.end_idle(sid)["ended_at"] is not None:
        raise RuntimeError("Windows idle close advanced a live or unknown FIFO")
    if state != "unknown":
        return
    head, follower, later = rows
    aid, generation = head["admission_id"], head["execution_generation"]
    try:
        repository.discard(sid, aid, generation + 1)
    except SessionPipeRefused as exc:
        if exc.code != Refusal.STALE_CLAIM:
            raise
    else:
        raise RuntimeError("canonical authority accepted a stale execution generation")
    cancelled = repository.cancel(sid, later["admission_id"])
    if (cancelled["status"], cancelled["outcome"]) != ("terminal", "cancelled"):
        raise RuntimeError("canonical authority did not cancel the selected queued admission")
    if repository.pending(sid)["pending"] != [head, follower]:
        raise RuntimeError("canonical authority advanced the unresolved FIFO head")
    settled = repository.discard(sid, aid, generation)
    if (settled["status"], settled["outcome"], settled["admission_id"]) != ("terminal", "interrupted", aid):
        raise RuntimeError("canonical authority did not durably discard the interrupted head")
    if repository.discard(sid, aid, generation) != settled or repository.pending(sid)["pending"] != [follower]:
        raise RuntimeError("canonical authority duplicated settlement or advanced an unexecuted follower")


async def _wait_for_fixture_completion(probe, overlap_hold):
    await probe.complete.wait()
    if overlap_hold is not None:
        # The supervisor removes its marker after the repeated stock restart.
        # The two original one-use HTTP grants have already been verified.
        while overlap_hold.exists():
            await asyncio.sleep(0.05)


async def _serve(listener, acknowledge, generation, installation, record, epoch, storage):
    started = perf_counter()
    probe = ReadinessProbe(listener.getsockname()[1], generation, installation, epoch, storage)
    if epoch is not None:
        _verify_interactive_grant_binding(epoch, probe.home)
        record(f"trusted canonical transcript digest {probe.transcript_digest}")
        for stage, digest in getattr(probe.runner, "text_turn_digests", {}).items():
            record(f"trusted canonical provider history {stage} {digest}")
        record(f"real GatewayRunner profile construction completed in {round((perf_counter() - started) * 1000)} ms")
    config = uvicorn.Config(probe, http="h11", ws="websockets-sansio" if probe.socket else "none",
                            ws_max_size=FRAME_LIMIT, ws_max_queue=2, ws_per_message_deflate=False,
                            lifespan="off", log_config=None,
                            proxy_headers=False, access_log=False, h11_max_incomplete_event_size=_HEADER_LIMIT,
                            timeout_graceful_shutdown=2)
    server = uvicorn.Server(config)
    config.load()
    server.lifespan = config.lifespan_class(config)
    await server.startup(sockets=[listener])
    if not server.started or server.should_exit:
        raise RuntimeError("canonical ASGI profile listener did not start")
    try:
        acknowledge(probe.mark_ready())
        record("canonical authenticated profile route ready over the original Windows socket")
        marker = Path.cwd() / "coexistence-hold"
        overlap_hold = marker if epoch is not None and epoch.epoch == 4 and marker.is_file() else None
        timeout = 90 if overlap_hold is not None else 18 if probe.socket else 8
        await asyncio.wait_for(_wait_for_fixture_completion(probe, overlap_hold), timeout=timeout)
        if probe.socket is not None:
            history = (("user", "Name?"), ("assistant", "Fenko"))
            if epoch.epoch == 4:
                history += (("user", "Again?"), ("assistant", "Fenko again"))
                receipt = _terminal_provider_receipt(probe.runner.admitted_sessions)
                record(f"trusted canonical provider history terminal-receipt {receipt}")
            digest = _turn_history(probe.runner.admitted_sessions, history)
            stage = "first" if epoch.epoch == 1 else "both"
            record(f"trusted canonical provider history {stage} {digest}")
    finally:
        probe.drain()
        await server.shutdown(sockets=[listener])
    record("canonical ASGI readiness probe revoked grants and withdrew the listener")


def verify(listener, acknowledge, generation, installation, record, *, epoch=None, storage=None):
    # Reuse the canonical read path against a scratch-only, one-profile authority.
    # The worker receives no persistent profile directory or database handle.
    scratch = Path.cwd()
    root = str(scratch)
    os.environ.update(HERMES_HOME=root, HERMES_RUNTIME_DIR=root, HERMES_SHARED_AUTH_DIR=root,
                      HERMES_DISABLE_LAZY_INSTALLS="1", TEMP=root, TMP=root, TMPDIR=root)
    if epoch is not None:
        # CPython's Windows Path.home uses USERPROFILE. Bind both path conventions
        # before canonical imports, including stdlib discovery inside dependencies.
        os.environ.update(USERPROFILE=root, HOME=root, APPDATA=str(scratch / "Roaming"),
                          LOCALAPPDATA=str(scratch / "Local"))
        tempfile.tempdir = root
        if Path.home() != scratch or Path(tempfile.gettempdir()) != scratch:
            raise RuntimeError("confined profile imports require the admitted scratch home")
    run(lambda _idle: _serve(listener, acknowledge, generation, installation, record, epoch, storage))
