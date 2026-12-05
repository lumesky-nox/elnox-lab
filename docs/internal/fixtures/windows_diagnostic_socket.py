"""Mount a bounded canonical text-session projection in the Windows diagnostic only."""

import asyncio
import json
import re
from threading import Lock
from uuid import uuid4

from starlette.websockets import WebSocket

from elnox_windows_session_wire import REQUEST_LIMIT, SessionPipeRefused
from gateway.runtime_bootstrap import TicketStore
from gateway.session_contract import CANONICAL_GATEWAY_PROTOCOL
from hermes_cli.web_server_boundary import _gateway_ws_ticket_from_subprotocol


FRAME_LIMIT = 4096
RESPONSE_LIMIT = 64 * 1024
_REQUEST_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,39}")
_REPLAY_EPOCH = re.compile(r"[A-Za-z0-9_.:-]{1,80}")


class _RequestRefused(ValueError):
    pass


def _error(rid, code, reason):
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": code, "message": reason, "data": {"reason": reason}}}


class DiagnosticSocket:
    def __init__(self, host, epoch, repository):
        if not repository.text_session:
            raise ValueError("diagnostic WebSocket requires the admitted Fenko text session")
        self.host = host.encode("ascii")
        self.epoch, self.repository = epoch, repository
        self.tickets = TicketStore(epoch.instance, frozenset({epoch.profile}), runtime_binding=epoch.encode())
        self.pipe = Lock()
        self.turn = None

    def mint(self):
        return self.tickets.mint(profile_id=self.epoch.profile, subject="windows-diagnostic", purpose="interactive")

    def _redeem(self, ws):
        scope = ws.scope
        headers = scope["headers"]
        if (scope.get("path") != "/api/ws" or scope.get("query_string") or not ws.client
                or ws.client.host != "127.0.0.1" or [value for key, value in headers if key == b"host"] != [self.host]
                or sum(len(key) + len(value) + 4 for key, value in headers) > FRAME_LIMIT
                or any(key in {b"origin", b"forwarded"} or key.startswith(b"x-forwarded-") for key, _ in headers)
                or sum(key == b"sec-websocket-protocol" for key, _ in headers) != 1):
            raise PermissionError("unverified diagnostic peer")
        ticket, reason = _gateway_ws_ticket_from_subprotocol(ws)
        if reason != "ok":
            raise PermissionError("missing diagnostic ticket")
        self.tickets.redeem(ticket, profile_id=self.epoch.profile, purpose="interactive", runtime_binding=self.epoch.encode())

    async def __call__(self, scope, receive, send):
        ws = WebSocket(scope, receive, send)
        try:
            self._redeem(ws)
        except PermissionError:
            await ws.close(code=1008)
            return
        await ws.accept(subprotocol=CANONICAL_GATEWAY_PROTOCOL)
        viewer = {"subscription": None}
        send_lock = asyncio.Lock()
        relay = None
        try:
            async for reply in self._requests(ws, viewer):
                async with send_lock:
                    await ws.send_text(reply["encoded"])
                if reply["started"] and (relay is None or relay.done()):
                    relay = asyncio.create_task(self._relay(ws, send_lock, viewer["cursor"]))
                if reply["detached"] and relay is not None:
                    relay.cancel()
        finally:
            if relay is not None:
                relay.cancel()
                await asyncio.gather(relay, return_exceptions=True)

    async def _requests(self, ws, viewer):
        for _ in range(24):
            try:
                frame = await asyncio.wait_for(ws.receive(), timeout=8)
            except TimeoutError:
                await ws.close(code=1001)
                return
            if frame["type"] == "websocket.disconnect":
                return
            raw = frame.get("text")
            if raw is None or len(raw.encode("utf-8")) > FRAME_LIMIT:
                await ws.close(code=1009)
                return
            reply = await asyncio.to_thread(self.request, raw, viewer)
            encoded = json.dumps(reply, separators=(",", ":"), ensure_ascii=True)
            if len(encoded) > RESPONSE_LIMIT:
                await ws.close(code=1009)
                return
            result = reply.get("result", {})
            yield {"encoded": encoded, "started": result.get("status") == "started", "detached": result.get("detached")}
        await ws.close(code=1008)

    def _replay(self, epoch, sequence):
        with self.pipe:
            return self.repository.session_replay(epoch, sequence)

    async def _relay(self, ws, send_lock, cursor):
        epoch, sequence = cursor
        for _ in range(10):
            replay = await asyncio.to_thread(self._replay, epoch, sequence)
            if replay["snapshot_required"]:
                return
            for event in replay["events"]:
                encoded = json.dumps({"jsonrpc": "2.0", "method": "event", "params": event}, ensure_ascii=True)
                if len(encoded) > RESPONSE_LIMIT or event["seq"] <= sequence:
                    return
                async with send_lock:
                    await ws.send_text(encoded)
                sequence = event["seq"]
                if event["type"] == "message.complete":
                    return
            await asyncio.sleep(0.15)

    def request(self, raw, viewer):
        try:
            message = json.loads(raw)
        except (ValueError, RecursionError):
            return _error(None, -32700, "parse_error")
        if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
            return _error(None, -32600, "invalid_request")
        rid, method, params = message.get("id"), message.get("method"), message.get("params", {})
        if not (type(rid) is int or isinstance(rid, str) and len(rid) <= 64) or not isinstance(method, str):
            return _error(None, -32600, "invalid_request")
        if not isinstance(params, dict):
            return _error(rid, -32602, "invalid_params")
        methods = {"runtime.describe": self._describe, "session.list": self._list,
                   "session.resume": self._resume, "session.detach": self._detach,
                   "prompt.submit": self._submit, "session.interrupt": self._interrupt,
                   "session.events.since": self._events}
        if method not in methods:
            return _error(rid, -32601, "unknown_method")
        try:
            with self.pipe:
                result = methods[method](params, viewer)
        except _RequestRefused as exc:
            return _error(rid, 4001, str(exc))
        except SessionPipeRefused:
            return _error(rid, 4001, "authority_refused")
        return {"jsonrpc": "2.0", "id": rid, "result": result}

    def _require_session(self, params, allowed):
        if set(params) - allowed - {"session_id"} or params.get("session_id") != self.repository.text_session:
            raise _RequestRefused("invalid_params")
        return self.repository.text_session

    def _describe(self, params, _viewer):
        if params:
            raise _RequestRefused("invalid_params")
        return {"instance_id": self.epoch.instance, "profile_id": self.epoch.profile,
                "authority_epoch": self.epoch.epoch, "capabilities": [],
                "session_create": {"sources": [], "parameters": []}}

    def _list(self, params, _viewer):
        if set(params) - {"scope"} or params.get("scope", "stored") != "stored":
            raise _RequestRefused("invalid_params")
        rows = self.repository.list_sessions()["sessions"]
        return {"sessions": [row for row in rows if row["session_id"] == self.repository.text_session]}

    def _resume(self, params, viewer):
        sid = self._require_session(params, {"display_projection"})
        if "display_projection" in params and type(params["display_projection"]) is not bool:
            raise _RequestRefused("invalid_params")
        history = self.repository.session_snapshot(sid)
        handle = history["handle"]
        viewer["subscription"] = viewer["subscription"] or uuid4().hex
        viewer["cursor"] = (history["replay_epoch"], history["last_sequence"])
        return {"session_id": sid, "stored_session_id": sid, "subscription_id": viewer["subscription"],
                "messages": history["model"], "display_messages": history["display"],
                "authority_epoch": handle["authority_epoch"], "revision": handle["revision"],
                "execution_generation": handle["execution_generation"],
                "running": handle["execution_state"] == "running", "pending": history["pending"],
                "replay_epoch": history["replay_epoch"], "last_sequence": history["last_sequence"],
                "prompts": [], "open_requests": [], "info": {"desktop_protocol": CANONICAL_GATEWAY_PROTOCOL}}

    def _detach(self, params, viewer):
        sid = self._require_session(params, {"subscription_id"})
        subscription = params.get("subscription_id")
        if not isinstance(subscription, str):
            raise _RequestRefused("invalid_params")
        detached = subscription == viewer["subscription"]
        if detached:
            viewer["subscription"] = None
        return {"session_id": sid, "subscription_id": subscription, "detached": detached}

    def _submit(self, params, viewer):
        self._require_session(params, {"input_id", "text"})
        request_id, text = params.get("input_id"), params.get("text")
        if viewer["subscription"] is None:
            raise _RequestRefused("permission_denied")
        if (not isinstance(request_id, str) or not _REQUEST_ID.fullmatch(request_id) or not isinstance(text, str)
                or not text or "\0" in text):
            raise _RequestRefused("invalid_params")
        try:
            size = len(text.encode("utf-8")) + len(request_id) + 1
        except UnicodeError:
            raise _RequestRefused("invalid_params") from None
        if size > REQUEST_LIMIT:
            raise _RequestRefused("invalid_params")
        receipt = self.repository.start_turn(request_id, text)["admission"]
        if receipt["status"] == "started":
            self.turn = receipt
        return receipt

    def _interrupt(self, params, viewer):
        self._require_session(params, {"execution_generation"})
        generation = params.get("execution_generation")
        if (viewer["subscription"] is None or self.turn is None or type(generation) is not int
                or generation != self.turn["execution_generation"]):
            raise _RequestRefused("stale_generation")
        self.repository.interrupt_turn(self.turn["admission_id"], generation)
        return {"status": "interrupted"}

    def _events(self, params, _viewer):
        self._require_session(params, {"replay_epoch", "last_sequence"})
        epoch, sequence = params.get("replay_epoch"), params.get("last_sequence", 0)
        if (not isinstance(epoch, str) or not _REPLAY_EPOCH.fullmatch(epoch)
                or type(sequence) is not int or not 0 <= sequence < 2**31):
            raise _RequestRefused("invalid_params")
        return self.repository.session_replay(epoch, sequence)
