"""Check fixture wire compatibility using the current registered Hermes contracts."""
from collections import Counter
from pathlib import Path
import json
import re

from jsonschema import Draft202012Validator
from pydantic import BaseModel, ConfigDict
import pytest

from gateway.session_events import SessionEvents
from gateway.session_tool_events import MAX_TOOL_EVENT_CHARS, bounded_result
from tui_gateway.contracts import CANONICAL_METHODS, EVENTS, METHODS, SERVER_REQUESTS

ROOT = Path(__file__).resolve().parents[2]
LIBRARY = ROOT / "tests/fixtures/chat_response_surface"
INVENTORY = ROOT / "docs/internal/CHAT_RESPONSE_SURFACE_INVENTORY.json"
FIXTURES = [
    fixture
    for path in sorted(LIBRARY.glob("*.json"))
    if path.name != "schema.json"
    for fixture in json.loads(path.read_text())
]
BY_ID = {fixture["id"]: fixture for fixture in FIXTURES}

# These active authority projections have no corresponding entry in EVENTS.
# The fixtures explicitly check the fields emitted by PendingControls and SessionEvents.


class CanonicalPrompt(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: str
    prompt_id: str
    execution_generation: int
    choices: list[str]
    timeout_s: float | None = None


class ApprovalPrompt(CanonicalPrompt):
    command: str
    description: str


class ClarifyPrompt(CanonicalPrompt):
    question: str
    multi_select: bool


class ControlSettled(BaseModel):
    model_config = ConfigDict(extra="forbid")
    prompt_id: str
    execution_generation: int


class ReplayGap(BaseModel):
    model_config = ConfigDict(extra="forbid")
    replay_epoch: str
    latest_seq: int


EXTENSIONS = {
    "approval.request": ApprovalPrompt,
    "clarify.request": ClarifyPrompt,
    "approval.settled": ControlSettled,
    "clarify.settled": ControlSettled,
    "session.replay_gap": ReplayGap,
}


def check_event(event, transport):
    name, payload = event["type"], event["payload"]
    if name in EXTENSIONS:
        assert transport == "canonical"
        EXTENSIONS[name].model_validate(payload)
        if name.endswith(".request"):
            assert payload["kind"] == name.split(".")[0]
        return
    contract = EVENTS[name]
    if not contract.payload:
        assert not payload
        return
    if transport == "canonical" and name in {"tool.start", "tool.complete"}:
        payload = payload.copy()
        assert payload.pop("tool_call_id") == payload["tool_id"]
        assert payload.pop("tool_name") == payload["name"]
        if name == "tool.complete":
            assert isinstance(payload.pop("context"), str)
            assert type(payload.pop("is_error")) is bool
            assert isinstance(payload["result"], str)
    contract.payload.model_validate(payload)


def test_collection_schema_and_inventory_joins():
    schema = json.loads((LIBRARY / "schema.json").read_text())
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(FIXTURES)
    assert len(BY_ID) == len(FIXTURES)
    inventory = json.loads(INVENTORY.read_text())
    rows = {row["id"]: row for row in inventory["responses"]}
    assert len(rows) == len(inventory["responses"])
    assert all(fixture["inventoryIds"] and set(fixture["inventoryIds"]) <= rows.keys() for fixture in FIXTURES)
    assert set(inventory["interactiveResponseIds"]) <= rows.keys()
    assert Counter(row["family"] for row in rows.values()).keys() >= {
        "Assistant prose", "Reasoning", "Tool activity", "Clarification", "Permission", "Delegation", "Background work",
    }


SENSITIVE_KEY = re.compile(r"^(api[_-]?key|authorization|password|access[_-]?token|refresh[_-]?token|client[_-]?secret|credential)$", re.I)
SENSITIVE_VALUE = re.compile(r"\b(bearer [a-z0-9._-]{12,}|sk-[a-z0-9_-]{16,}|gh[pousr]_[a-z0-9]{20,})\b|/(?:home|Users)/", re.I)


def check_examples(data):
    if isinstance(data, dict):
        for key, value in data.items():
            assert not SENSITIVE_KEY.search(key)
            check_examples(value)
    elif isinstance(data, list):
        for item in data:
            check_examples(item)
    elif isinstance(data, str):
        assert not SENSITIVE_VALUE.search(data)
        if data.startswith(("{", "[")):
            try:
                parsed = json.loads(data)
            except json.JSONDecodeError:
                return
            check_examples(parsed)


@pytest.mark.parametrize("fixture", FIXTURES, ids=BY_ID)
def test_wire_shapes_order_and_request_correlation(fixture):
    check_examples(fixture)
    seen_rpcs = {}
    open_questions = {}
    known_controls = {}
    open_tools = {}
    timestamp = 0
    sequence = 0
    transport = fixture["transport"]
    session = fixture["initial"]["sessionId"]

    for step in fixture["sequence"]:
        assert step["at"] > timestamp
        timestamp = step["at"]
        kind = step["kind"]
        if kind == "disconnect":
            continue
        frame = step["frame"]
        if kind == "event":
            event = frame["params"]
            check_event(event, transport)
            if event["type"] == "cron.changed":
                assert event["session_id"] == "" and "seq" not in event
            else:
                assert event["session_id"] == session
            if "seq" in event:
                assert event["seq"] == sequence + 1
                sequence = event["seq"]
            payload = event["payload"]
            if event["type"] == "tool.start":
                assert payload["tool_id"] not in open_tools
                open_tools[payload["tool_id"]] = payload["name"]
            elif event["type"] == "tool.complete":
                starting_name = open_tools.pop(payload["tool_id"], None)
                assert starting_name == payload["name"] or fixture["id"] in {
                    "tool.missing-start", "ask.reconnect-locks",
                }
            elif event["type"] in {"approval.request", "clarify.request"}:
                assert payload["prompt_id"] not in known_controls
                known_controls[payload["prompt_id"]] = (payload["kind"], payload["execution_generation"])
            elif event["type"] in {"approval.settled", "clarify.settled"}:
                assert known_controls.pop(payload["prompt_id"]) == (
                    event["type"].split(".")[0], payload["execution_generation"])
            elif event["type"] == "request.cancel":
                assert open_questions.pop(payload["id"])[0] == payload["method"]
        elif kind in {"rpc", "server_request"}:
            method = frame["method"]
            if kind == "server_request":
                contract = SERVER_REQUESTS[method]
                open_questions[frame["id"]] = (method, frame["params"])
            else:
                contract = (CANONICAL_METHODS.get(method) if transport == "canonical" else None) or METHODS[method]
                assert frame["id"] not in seen_rpcs
                seen_rpcs[frame["id"]] = contract
                if method == "clarify.lock":
                    _name, original = open_questions[frame["params"]["request_id"]]
                    assert frame["params"]["question_id"] in {q["qid"] for q in original["questions"]}
                if method in {"approval.respond", "clarify.respond"}:
                    assert known_controls[frame["params"]["prompt_id"]] == (
                        method.split(".")[0], frame["params"]["execution_generation"])
            contract.params.model_validate(frame["params"])
        elif kind == "server_answer":
            method, _ = open_questions.pop(frame["id"])
            SERVER_REQUESTS[method].result.model_validate(frame["result"])
            if method in {"sudo", "secret", "display.install.sudo", "vault.code"}:
                assert frame["result"]["value"] == ""
        else:
            contract = seen_rpcs.pop(frame["id"])
            contract.result.model_validate(frame["result"])
            if contract.name == "session.events.since":
                for replayed in frame["result"]["events"]:
                    assert replayed["seq"] == sequence + 1
                    sequence = replayed["seq"]
                    assert replayed["session_id"] == session
                    check_event(replayed, transport)
    assert not seen_rpcs and not known_controls and not open_questions
    unfinished = {"tool.missing-result", "tool.interrupted", "ask.interrupted"}
    expected_open_tools = {"call-1"} if fixture["id"] in unfinished else set()
    assert set(open_tools) == expected_open_tools


def test_reconnect_fixture_replays_only_the_missing_suffix():
    fixture = BY_ID["replay.reconnect-buffer"]["sequence"]
    start = fixture[0]["frame"]["params"]
    cursor = fixture[2]["frame"]["params"]["last_sequence"]
    replay = fixture[3]["frame"]["result"]["events"]
    pair = [start, *replay]
    stream = SessionEvents()
    stream.epoch = start["replay_epoch"]
    for frame in pair:
        stamp = {k: frame[k] for k in ("authority_epoch", "execution_generation", "admission_id")}
        stream.publish(frame["session_id"], frame["payload"], event_type=frame["type"], execution=stamp)
    try:
        response = stream.since(stream.epoch, cursor)
        assert response["events"] == replay
        assert stream.since("older-epoch", cursor)["snapshot_required"]
    finally:
        stream.release()


def test_large_result_fixture_matches_current_wire_bounding():
    fixture = BY_ID["tool.large-result"]["sequence"]
    recorded = fixture[-2]["frame"]["params"]["payload"]["result"]
    assert bounded_result("x" * (MAX_TOOL_EVENT_CHARS + 1), False) == recorded
