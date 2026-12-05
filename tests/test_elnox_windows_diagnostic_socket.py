"""Check the diagnostic ticket and RPC boundary through Starlette's WebSocket adapter."""

from dataclasses import replace

import pytest
from starlette.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from docs.internal.fixtures.windows_diagnostic_socket import DiagnosticSocket
from elnox_windows_epoch import EpochOffer
from gateway.session_contract import CANONICAL_GATEWAY_PROTOCOL


class Repository:
    text_session = "retained-fenko"

    def __init__(self):
        self.started = []

    def resume(self, sid):
        assert sid == self.text_session
        return {"model": [], "display": []}

    def resolve(self, sid):
        assert sid == self.text_session
        return {"authority_epoch": 1, "revision": 0, "execution_generation": 0, "execution_state": "idle"}

    def pending(self, sid):
        assert sid == self.text_session
        return {"pending": []}

    def session_replay(self, epoch, sequence):
        return {"replay_epoch": "case", "last_sequence": 1, "snapshot_required": epoch != "case" or sequence > 1}

    def start_turn(self, request_id, text):
        self.started.append((request_id, text))
        return {"admission": {"status": "started", "execution_generation": 1, "admission_id": "a" * 32}}


@pytest.fixture
def diagnostic():
    epoch = EpochOffer("a" * 32, "b" * 32, "c" * 32, 1, 0)
    socket = DiagnosticSocket("127.0.0.1:3300", epoch, Repository())
    client = TestClient(socket, base_url="http://127.0.0.1:3300", client=("127.0.0.1", 41000))
    return socket, client


def _websocket(client, ticket, *, headers=None):
    return client.websocket_connect("ws://127.0.0.1:3300/api/ws", headers=headers or {},
                                    subprotocols=[CANONICAL_GATEWAY_PROTOCOL, f"hermes-gateway-ticket.{ticket}"])


def _request(ws, method, params):
    ws.send_json({"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    result = ws.receive_json()
    assert result["id"] == 1
    return result


def test_native_ticket_requires_exact_host_and_no_origin_and_can_only_be_used_once(diagnostic):
    socket, client = diagnostic
    ticket = socket.mint()
    for headers in ({"host": "unrelated.invalid"}, {"origin": "https://unrelated.invalid"}):
        with pytest.raises(WebSocketDisconnect), _websocket(client, ticket, headers=headers):
            pytest.fail("an untrusted WebSocket upgraded")
    foreign = DiagnosticSocket("127.0.0.1:3300", replace(socket.epoch, generation="d" * 32), socket.repository)
    with pytest.raises(WebSocketDisconnect), _websocket(client, foreign.mint()):
        pytest.fail("a foreign epoch's ticket upgraded")
    with _websocket(client, ticket) as ws:
        assert ws.accepted_subprotocol == CANONICAL_GATEWAY_PROTOCOL
        assert _request(ws, "runtime.describe", {})["result"]["profile_id"] == "fenko"
    with pytest.raises(WebSocketDisconnect), _websocket(client, ticket):
        pytest.fail("a redeemed ticket upgraded again")


def test_viewers_only_admit_after_attachment_and_reconnect_uses_canonical_cursor(diagnostic):
    socket, client = diagnostic
    session = {"session_id": socket.repository.text_session}
    message = {**session, "input_id": "first", "text": "Name?"}
    with _websocket(client, socket.mint()) as ws:
        assert _request(ws, "prompt.submit", message)["error"]["data"]["reason"] == "permission_denied"
        assert _request(ws, "session.resume", {"session_id": "foreign"})["error"]["message"] == "invalid_params"
        mounted = _request(ws, "session.resume", session)["result"]
        assert _request(ws, "prompt.submit", message)["result"]["status"] == "started"
        assert _request(ws, "shell.exec", {})["error"]["code"] == -32601
    with _websocket(client, socket.mint()) as ws:
        cursor = {**session, "replay_epoch": mounted["replay_epoch"], "last_sequence": mounted["last_sequence"]}
        assert not _request(ws, "session.events.since", cursor)["result"]["snapshot_required"]
        assert _request(ws, "prompt.submit", message)["error"]["data"]["reason"] == "permission_denied"
        ws.send_text("x" * 4097)
        with pytest.raises(WebSocketDisconnect) as disconnected:
            ws.receive_text()
        assert disconnected.value.code == 1009
    assert socket.repository.started == [("first", "Name?")]
