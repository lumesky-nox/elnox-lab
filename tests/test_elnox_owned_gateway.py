"""Exercise the owned launcher against small, private Linux control peers."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import socket
from urllib.parse import urlsplit

import pytest

from elnox_gateway import GatewayRefusal, OwnedGateway, _SCRATCH_OWNER, _scratch_receipt, launch, scratch_generation


pytestmark = pytest.mark.platforms("linux")


def test_scratch_cleanup_preserves_live_foreign_and_unproven_directories(tmp_path):
    runtime = tmp_path / "runtime"
    runtime.mkdir(mode=0o700)
    other_runtime = tmp_path / "other-runtime"
    other_runtime.mkdir(mode=0o700)
    peer = tmp_path / "foreign-data"
    peer.mkdir()
    (peer / "data").write_text("foreign data")

    def abandoned(digit, owner, root=runtime):
        home = root / ("elnox-session-" + digit * 32)
        home.mkdir(mode=0o700)
        record = home / _SCRATCH_OWNER
        node = root.stat()
        record.write_bytes(_scratch_receipt(owner, (node.st_dev, node.st_ino), home.name, home.stat()))
        record.chmod(0o600)
        return home

    stale = abandoned("1", "this-install")
    (stale / "foreign-link").symlink_to(peer, target_is_directory=True)
    foreign = abandoned("2", "other-install")
    copied = runtime / ("elnox-session-" + "3" * 32)
    copied.mkdir(mode=0o700)
    (copied / _SCRATCH_OWNER).write_bytes((stale / _SCRATCH_OWNER).read_bytes())
    (copied / _SCRATCH_OWNER).chmod(0o600)
    link = runtime / ("elnox-session-" + "4" * 32)
    link.symlink_to(peer, target_is_directory=True)
    moved = abandoned("5", "this-install", root=other_runtime)
    moved = moved.rename(runtime / moved.name)

    root_fd = os.open(runtime, os.O_RDONLY | os.O_DIRECTORY)
    try:
        with scratch_generation(root_fd, "this-install") as (live, _):
            assert not stale.exists()
            assert foreign.is_dir() and copied.is_dir() and link.is_symlink() and moved.is_dir()
            with scratch_generation(root_fd, "this-install") as (concurrent, _):
                assert live.is_dir() and concurrent != live
            assert live.is_dir() and not concurrent.exists()
    finally:
        os.close(root_fd)
    assert (peer / "data").read_text() == "foreign data"


_CONTROL_CHILD = """\
import json
import os
from pathlib import Path
import signal
import socket
import sys

home_fd, listener_fd, ready_fd = map(int, sys.argv[-4:-1])
generation = sys.argv[-1]
options = json.loads(Path(__file__).with_name("control-options.json").read_text())
home = str(Path.cwd())
assert Path(f"/proc/self/fd/{home_fd}").resolve() == Path(home)
listener = socket.socket(fileno=listener_fd)
origin = f"http://127.0.0.1:{listener.getsockname()[1]}"
instance = "a" * 32

def ready():
    os.write(ready_fd, b"1")
    os.close(ready_fd)

if options.get("use_existing_node"):
    ready()
    signal.pause()
    raise SystemExit("unexpected signal completion")

with socket.socket(socket.AF_UNIX) as control:
    control.bind("gateway.sock")
    os.chmod("gateway.sock", 0o600)
    control.listen()
    control.settimeout(12)
    if options.get("interrupt_startup"):
        raise SystemExit(7)
    if options.get("stall_startup"):
        print("owned gateway startup phase: loading-gateway", file=sys.stderr, flush=True)
        signal.pause()
    ready()
    identifies = 0
    while True:
        connection, _ = control.accept()
        with connection, connection.makefile("rb") as stream:
            connection.settimeout(5)
            request = json.loads(stream.readline(16384))
            with Path("control-requests.jsonl").open("a") as observed:
                observed.write(json.dumps(request) + "\\n")
            if request["verb"] == "identify":
                identifies += 1
                result = {
                    "pid": os.getpid(), "home": home, "generation": generation, "api_origin": origin,
                    "runtime_protocol": 1, "state": "ready", "instance_id": instance, "authority_epoch": 1,
                    "served_profiles": [{"profile_id": home, "home": home}],
                    "capabilities": ["session-authority-v1", "durable-admission-v1", "event-replay-v1"],
                }
                result.update(options.get("identify", {}))
                if identifies > 1:
                    result.update(options.get("after_ready", {}))
            else:
                assert request["verb"] == "session-ticket"
                result = {"instance_id": instance, "runtime_protocol": 1, "profile_id": home, "ticket": "T" * 43}
                result.update(options.get("ticket", {}))
            answer = {"ok": True, "protocol": 1, "id": request["id"], "result": result}
            connection.sendall(json.dumps(answer).encode() + b"\\n")
"""


@pytest.fixture
def staged_child(tmp_path):
    code = tmp_path / "code"
    code.mkdir()
    home = tmp_path / "elnox-session-fixture"
    home.mkdir(mode=0o700)
    (code / "elnox_bootstrap.py").write_text(_CONTROL_CHILD, encoding="utf-8")
    home_fd = os.open(home, os.O_RDONLY | os.O_DIRECTORY)

    @contextmanager
    def start_gateway(**options):
        (code / "control-options.json").write_text(json.dumps(options), encoding="utf-8")
        with launch(code, "cli", "worker", home, home_fd) as gateway:
            yield gateway

    try:
        yield start_gateway, home, Path(f"/proc/self/fd/{home_fd}")
    finally:
        os.close(home_fd)


def _requests(home):
    record = home / "control-requests.jsonl"
    if not record.exists():
        return []
    return [json.loads(line) for line in record.read_text(encoding="utf-8").splitlines()]


def _verbs(home):
    return [frame["verb"] for frame in _requests(home)]


def test_ticket_uses_attested_child_and_profile(staged_child):
    start_gateway, home, _ = staged_child

    with start_gateway() as gateway:
        grant = gateway.grant()
        assert grant == {
            "url": gateway.origin.replace("http:", "ws:", 1) + "/api/ws",
            "protocols": ["hermes-gateway-v1", "hermes-gateway-ticket." + "T" * 43],
            "profile_id": str(home), "instance_id": "a" * 32,
        }
        assert _verbs(home) == ["identify", "identify", "session-ticket"]
        assert _requests(home)[-1]["params"] == {
            "instance_id": "a" * 32, "profile_id": str(home),
            "purpose": "interactive", "scope": "profile", "restart_wait": "refuse",
        }


def test_interrupted_startup_never_requests_a_ticket(staged_child):
    start_gateway, home, _ = staged_child

    with pytest.raises(GatewayRefusal, match="closed its readiness channel"), start_gateway(interrupt_startup=True):
        pytest.fail("an interrupted child must not be published")
    assert (home / "gateway.sock").is_socket()
    assert _requests(home) == []


def test_startup_timeout_reports_last_phase_without_treating_it_as_readiness(staged_child, monkeypatch):
    start_gateway, home, _ = staged_child
    wait_ready = OwnedGateway.wait_ready
    monkeypatch.setattr(OwnedGateway, "wait_ready", lambda gateway, ready: wait_ready(gateway, ready, timeout=1))
    with (pytest.raises(GatewayRefusal, match=r"rendezvous timed out \(last startup phase: loading-gateway\)"),
          start_gateway(stall_startup=True)):
        pytest.fail("a phase marker in child stderr must not authorize a launch")
    assert _requests(home) == []


@pytest.mark.parametrize("identify", [
    {"generation": "f" * 32},
    {"pid": -1},
    {"home": "/foreign/profile"},
    {"api_origin": "http://127.0.0.1:1"},
    {"state": "starting"},
])
def test_bad_startup_proof_refuses_before_authentication(staged_child, identify):
    start_gateway, home, _ = staged_child

    with pytest.raises(GatewayRefusal, match="startup generation or profile binding"), start_gateway(identify=identify):
        pytest.fail("a different launch or profile must never receive an authentication request")
    assert _verbs(home) == ["identify"]


@pytest.mark.parametrize("replacement", [{"authority_epoch": 2}, {"instance_id": "b" * 32}])
def test_generation_change_prevents_ticket_after_readiness(staged_child, replacement):
    start_gateway, home, _ = staged_child

    with start_gateway(after_ready=replacement) as gateway:
        with pytest.raises(GatewayRefusal, match="authority changed"):
            gateway.grant()
        assert _verbs(home) == ["identify", "identify"]


def test_foreign_ticket_cannot_open_a_connection(staged_child):
    start_gateway, home, _ = staged_child

    with start_gateway(ticket={"profile_id": "/foreign/profile"}) as gateway:
        with pytest.raises(GatewayRefusal, match="foreign or invalid attach ticket"):
            gateway.grant()
        assert _verbs(home) == ["identify", "identify", "session-ticket"]


@pytest.mark.parametrize("kind", ["file", "symlink", "dead-socket"])
def test_stale_node_is_refused_and_left_in_place(staged_child, kind):
    start_gateway, home, short_home = staged_child
    node = home / "gateway.sock"
    if kind == "file":
        node.write_text("stale record", encoding="utf-8")
    elif kind == "symlink":
        (home / "foreign").write_text("peer record", encoding="utf-8")
        node.symlink_to("foreign")
    else:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as dead:
            dead.bind(str(short_home / node.name))
        node.chmod(0o600)

    before = node.lstat()
    with pytest.raises((GatewayRefusal, ConnectionRefusedError)), start_gateway(use_existing_node=True):
        pytest.fail("the fixture only admits its own live private rendezvous")
    after = node.lstat()
    assert (after.st_dev, after.st_ino, after.st_mode) == (before.st_dev, before.st_ino, before.st_mode)
    assert _requests(home) == []


def test_same_uid_foreign_process_receives_no_control_request(staged_child):
    start_gateway, home, short_home = staged_child
    path = home / "gateway.sock"

    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as foreign:
        foreign.settimeout(2)
        foreign.bind(str(short_home / path.name))
        foreign.listen()
        path.chmod(0o600)
        with pytest.raises(GatewayRefusal, match="foreign process identity"), start_gateway(use_existing_node=True):
            pytest.fail("same-UID listeners still need the admitted child PID")
        connection, _ = foreign.accept()
        with connection:
            connection.settimeout(2)
            assert connection.recv(1) == b""
        assert _requests(home) == []


def test_replaced_control_inode_refuses_a_second_identify(staged_child):
    start_gateway, home, short_home = staged_child
    path = home / "gateway.sock"

    with start_gateway() as gateway, socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as replacement:
        path.rename(home / "original.sock")
        replacement.bind(str(short_home / path.name))
        replacement.listen()
        replacement.setblocking(False)
        path.chmod(0o600)

        with pytest.raises(GatewayRefusal, match="rendezvous was replaced"):
            gateway.grant()
        with pytest.raises(BlockingIOError):
            replacement.accept()
        assert _verbs(home) == ["identify"]


def test_gateway_crash_keeps_port_owned_and_refuses_recovery(staged_child):
    start_gateway, home, _ = staged_child

    with start_gateway() as gateway:
        address = urlsplit(gateway.origin).port
        gateway.process.kill()
        gateway.process.wait(timeout=5)
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as replacement:
            with pytest.raises(OSError):
                replacement.bind(("127.0.0.1", address))
        with pytest.raises(GatewayRefusal, match="canonical gateway exited"):
            gateway.grant()
        assert _verbs(home) == ["identify"]
