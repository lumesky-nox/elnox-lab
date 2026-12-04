"""Disposable Linux text sessions entered only from the elnox receipt gate."""

import asyncio
from contextlib import asynccontextmanager
import fcntl
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile


# Linux UAPI constants from linux/fcntl.h. Some packaged Python builds expose
# memfd_create in os without exporting the seal constants in fcntl.
_F_ADD_SEALS = getattr(fcntl, "F_ADD_SEALS", 1033)
_PERMANENT_READ_ONLY_SEALS = 0x000F  # SEAL, SHRINK, GROW, WRITE


# Only disposable text interactions may reach the canonical authority.
_SESSION_PARAMS = {
    "gateway.ping": (),
    "runtime.describe": (),
    "setup.status": (),
    "session.create": ("source", "request_id", "client", "cols"),
    "session.info": ("session_id",),
    "session.list": ("limit", "cursor"),
    "session.resume": ("session_id", "cols"),
    "session.detach": ("session_id", "subscription_id", "end_reason"),
    "session.interrupt": ("session_id", "execution_generation"),
    "prompt.cancel": ("session_id", "admission_id"),
    "prompt.receipt": ("session_id", "admission_id"),
    "session.events.since": ("session_id", "last_seen", "last_sequence", "replay_epoch"),
    "prompt.submit": ("session_id", "text", "queued", "submission_id", "input_id", "clarify_batch"),
}


def _session_env(home):
    return {
        "TERM": os.environ.get("TERM", "xterm-256color"), "LANG": "C.UTF-8", "TZ": "UTC", "PATH": "",
        "HOME": str(home), "HERMES_HOME": str(home), "HERMES_RUNTIME_DIR": str(home / "run"),
        "HERMES_SHARED_AUTH_DIR": str(home / "run"), "XDG_CACHE_HOME": str(home / "cache"),
        "XDG_CONFIG_HOME": str(home / "config"), "XDG_RUNTIME_DIR": str(home / "run"),
        "TMPDIR": str(home / "tmp"), "HERMES_DISABLE_LAZY_INSTALLS": "1", "HERMES_SKIP_PIP": "1",
    }


def _configure(home, provider_port, model, soul):
    for directory in ("cache", "tmp", "run", "config"):
        (home / directory).mkdir(mode=0o700)
    if soul is not None:
        (home / "SOUL.md").write_bytes(soul)
    origin = f"http://127.0.0.1:{provider_port}"
    config = {
        "model": {"provider": "custom", "base_url": origin + "/v1", "default": model,
                  "key_env": "ELNOX_FIXTURE_PROVIDER_KEY", "context_length": 128000},
        "platform_toolsets": {"cli": [], "acp": []},
        "gateway": {"multiplex_profiles": False, "managed_workers": False},
        "mcp_servers": {},
        "agent": {"api_max_retries": 1, "coding_context": "off", "disabled_toolsets": ["project", "x_search"]},
        "updates": {"check": False},
        "model_catalog": {"enabled": False},
        "models_dev": {"url": origin + "/models-dev-offline"},
        "compression": {"enabled": False},
        "auxiliary": {"title_generation": {"enabled": False}},
        "onboarding": {"profile_build": "off"},
    }
    (home / "config.yaml").write_text(json.dumps(config), encoding="utf-8")
    environment = _session_env(home)
    environment["ELNOX_FIXTURE_PROVIDER_KEY"] = "elnox-disposable"
    os.environ.clear()
    os.environ.update(environment)
    tempfile.tempdir = str(home / "tmp")


def _fence(home, code, provider_port):
    """Fence inherited Python side effects in this disposable process."""
    readable = (
        home, code, Path(sys.base_prefix).resolve(), Path("/etc/ssl"), Path("/sys/fs/cgroup"),
        Path("/etc/os-release").resolve(), Path(f"/proc/{os.getpid()}"),
        Path("/proc/sys"), Path("/proc/meminfo"), Path("/dev/null"),
    )
    mutations = {
        "os.chmod": 2, "os.chown": 3, "os.mkdir": 2, "os.remove": 1, "os.rmdir": 1, "os.utime": 3,
        "os.truncate": None, "os.setxattr": None, "os.removexattr": None,
    }

    def check_path(value, fd=-1):
        if isinstance(value, int):
            return
        candidate = Path(os.fsdecode(value))
        if not candidate.is_absolute() and fd not in (None, -1):
            candidate = Path(f"/proc/self/fd/{fd}").resolve(strict=True) / candidate
        if not candidate.resolve().is_relative_to(home):
            raise PermissionError("disposable elnox write outside scratch directory")

    def guard(event, args):
        if event in ("socket.connect", "socket.sendto"):
            address = args[1]
            if not isinstance(address, tuple) or address[0] != "127.0.0.1" or address[1] != provider_port:
                raise PermissionError("disposable elnox accepts only its enrolled loopback endpoints")
        elif event == "socket.getaddrinfo" and (args[0] != "127.0.0.1" or args[1] != provider_port):
            raise PermissionError("disposable elnox does not resolve remote endpoints")
        elif event == "socket.bind" and args[1] != "gateway.sock":
            raise PermissionError("disposable elnox may only bind its private control socket")
        elif event in {"socket.gethostbyname", "socket.gethostbyaddr"}:
            raise PermissionError("disposable elnox uses numeric endpoints")
        elif event == "subprocess.Popen":
            raise PermissionError("disposable elnox does not spawn inherited helpers")
        elif event in {"os.exec", "os.fork", "os.forkpty", "os.posix_spawn", "os.system", "pty.spawn",
                       "os.link", "os.symlink", "os.kill", "os.killpg"}:
            raise PermissionError(f"disposable elnox blocked {event}")
        elif event == "open":
            path, _, flags = args
            if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
                check_path(path)
            elif not isinstance(path, int):
                candidate = Path(os.fsdecode(path)).resolve()
                if not any(candidate.is_relative_to(root) for root in readable):
                    raise PermissionError("disposable elnox read outside the staged runtime")
        elif event == "sqlite3.connect" and args[0] != ":memory:":
            check_path(args[0])
        elif event in mutations:
            offset = mutations[event]
            check_path(args[0], args[offset] if offset is not None else -1)
        elif event == "os.rename":
            check_path(args[0], args[2])
            check_path(args[1], args[3])

    sys.addaudithook(guard)


def _limit_requests(application):
    from agent.context_references import parse_context_references

    def allowed(method, params):
        fields = _SESSION_PARAMS.get(method) if isinstance(method, str) else None
        if fields is None or not isinstance(params, dict) or params.keys() - set(fields):
            return -32601, "Unavailable in a disposable elnox text session"
        if method == "prompt.submit":
            text = params.get("text")
            if not isinstance(text, str) or not text.strip() or len(text) > 32768:
                return -32602, "Supply 1 to 32768 characters of text"
            if parse_context_references(text, plugins=False):
                return -32602, "Context references are unavailable in a disposable elnox session"
        if method == "session.create" and params.get("source") not in ("cli", "tui", "acp"):
            return -32602, "Select a disposable text client"
        return None

    async def restricted(scope, receive, send):
        async def receive_text():
            while True:
                message = await receive()
                if message["type"] != "websocket.receive":
                    return message
                try:
                    request = json.loads(message.get("text") or "null")
                except ValueError:
                    request = None
                if not isinstance(request, dict):
                    return {"type": "websocket.disconnect", "code": 1003}
                error = allowed(request.get("method"), request.get("params", {}))
                if error is None:
                    return message
                code, detail = error
                await send({"type": "websocket.send", "text": json.dumps({
                    "jsonrpc": "2.0", "id": request.get("id"), "error": {"code": code, "message": detail},
                })})

        await application(scope, receive_text, send)

    return restricted


class TextConnection:
    def __init__(self, wire):
        self.wire = wire
        self.serial = 0

    async def request(self, method, *, admission=None, **params):
        self.serial += 1
        rid = self.serial
        await self.wire.send(json.dumps({"jsonrpc": "2.0", "id": rid, "method": method, "params": params}))
        turn = method == "prompt.submit"
        reply = completed = None
        async with asyncio.timeout(90 if turn else 30):
            while reply is None or (turn and completed is None):
                frame = json.loads(await self.wire.recv())
                if frame.get("id") == rid:
                    if "error" in frame:
                        raise ValueError(frame["error"]["message"])
                    reply = frame
                    if admission is not None:
                        admission.set_result(frame["result"]["admission_id"])
                event = frame.get("params", {})
                if (turn and frame.get("method") == "event" and event.get("type") == "message.complete"
                        and event.get("session_id") == params["session_id"]):
                    completed = event["payload"]
        return completed if turn else reply["result"]


async def _chat(connection, prompt, output):
    session = await connection.request("session.create", source="cli", request_id=secrets.token_hex(16))
    session_id = session["session_id"]
    payload = await connection.request("prompt.submit", session_id=session_id, text=prompt,
                                       submission_id=secrets.token_hex(16))
    if payload.get("status") != "complete":
        raise ValueError(payload.get("text") or "disposable text turn failed")
    print(payload["text"], file=output)
    await connection.request("session.detach", session_id=session_id, subscription_id=session["subscription_id"],
                             end_reason="cli_close")


async def _acp(connection, gateway, profile):
    import acp
    from acp.exceptions import RequestError
    from acp.schema import Implementation, InitializeResponse, NewSessionResponse, PromptResponse, TextContentBlock

    rpc_lock = asyncio.Lock()
    sessions = set()
    admissions = {}

    class Agent:
        def on_connect(self, client):
            self.client = client

        async def initialize(self, **_params):
            return InitializeResponse(protocol_version=acp.PROTOCOL_VERSION, auth_methods=[],
                                      agent_info=Implementation(name="elnox", version="0.0.0"))

        async def new_session(self, cwd, mcp_servers=None, **_params):
            if cwd != profile or mcp_servers:
                raise RequestError(-32602, "Use the admitted profile directory and omit editor MCP servers")
            async with rpc_lock:
                result = await connection.request("session.create", source="acp", request_id=secrets.token_hex(16))
                session_id = result["session_id"]
                sessions.add(session_id)
            return NewSessionResponse(session_id=session_id)

        async def prompt(self, prompt, session_id, **_params):
            if session_id not in sessions:
                raise RequestError(-32602, "Unknown disposable elnox session")
            if not isinstance(prompt, list) or not all(isinstance(part, TextContentBlock) for part in prompt):
                raise RequestError(-32602, "Only text prompts are supported")
            text = "\n".join(part.text for part in prompt)
            if not text.strip() or len(text) > 32768:
                raise RequestError(-32602, "Supply 1 to 32768 characters of text")
            async with rpc_lock:
                admission = asyncio.get_running_loop().create_future()
                admissions[session_id] = admission
                try:
                    result = await connection.request("prompt.submit", session_id=session_id, text=text,
                                                      submission_id=secrets.token_hex(16), admission=admission)
                finally:
                    admissions.pop(session_id)
                    if not admission.done():
                        admission.set_result(None)
            cancelled = result.get("status") == "interrupted" or result.get("outcome") == "cancelled"
            if result.get("status") != "complete" and not cancelled:
                raise RequestError(-32603, result.get("text") or "Disposable text turn failed")
            if result.get("text"):
                await self.client.session_update(session_id, acp.update_agent_message_text(result["text"]))
            return PromptResponse(stop_reason="cancelled" if cancelled else "end_turn")

        async def cancel(self, session_id, **_params):
            pending = admissions.get(session_id)
            if pending is None or (admission_id := await asyncio.shield(pending)) is None:
                return
            async with _connect(gateway) as control:
                target = {"session_id": session_id, "admission_id": admission_id}
                try:
                    await control.request("prompt.cancel", **target)
                except ValueError as exc:
                    # Completion can win the race. Resolve the same admission;
                    # interrupting the session's latest generation could stop its successor.
                    if str(exc) != "stale_generation" or (
                        await control.request("prompt.receipt", **target)
                    )["status"] != "terminal":
                        raise

    await acp.run_agent(Agent(), stdio_buffer_limit_bytes=262144)


@asynccontextmanager
async def _connect(gateway):
    from websockets.asyncio.client import connect
    from websockets.exceptions import WebSocketException
    from elnox_gateway import GatewayRefusal, PROTOCOL

    grant = gateway.grant()
    try:
        async with connect(grant["url"], subprotocols=grant["protocols"], proxy=None, open_timeout=10) as wire:
            if wire.subprotocol != PROTOCOL:
                raise GatewayRefusal("gateway did not negotiate the canonical session protocol")
            connection = TextConnection(wire)
            described = await connection.request("runtime.describe")
            if (described.get("profile_id") != str(gateway.home)
                    or (described.get("instance_id"), described.get("authority_epoch")) != gateway.identity):
                raise GatewayRefusal("canonical session authority differs from the verified gateway")
            yield connection
    except (TimeoutError, WebSocketException) as exc:
        raise GatewayRefusal("verified canonical gateway disconnected or did not answer") from exc


async def _text_client(gateway, operation, prompt, profile):
    async with _connect(gateway) as connection:
        if operation == "acp":
            await _acp(connection, gateway, profile)
        else:
            await _chat(connection, prompt, sys.stdout)


def _tui(gateway, worker_root, home):
    from elnox_gateway import GatewayRefusal

    fd = os.memfd_create("elnox-canonical-grant", os.MFD_CLOEXEC | os.MFD_ALLOW_SEALING)
    try:
        os.write(fd, json.dumps(gateway.grant()).encode())
        os.lseek(fd, 0, os.SEEK_SET)
        fcntl.fcntl(fd, _F_ADD_SEALS, _PERMANENT_READ_ONLY_SEALS)
        command = [str(worker_root / "node"), str(worker_root / "tui" / "entry.mjs")]
        environment = dict(_session_env(home), ELNOX_TUI_GRANT_FD=str(fd))
        with subprocess.Popen(command, cwd=home, env=environment, pass_fds=(fd,)) as tui:
            try:
                while gateway.process.poll() is None:
                    try:
                        tui.wait(timeout=0.25)
                        break
                    except subprocess.TimeoutExpired:
                        continue
                else:
                    tui.terminate()
            except KeyboardInterrupt:
                pass  # The controlling terminal sends the same interrupt to Ink.
            try:
                result = tui.wait(timeout=5)
            except subprocess.TimeoutExpired:
                tui.kill()
                result = tui.wait(timeout=5)
        if gateway.process.poll() is not None:
            raise GatewayRefusal("owned canonical gateway exited during the terminal session")
        return result
    finally:
        os.close(fd)


def run_gateway_child(code, worker_root, root_fd, home_fd, listener_fd, lifetime_fd, generation,
                      provider_port, model, soul, installation):
    from elnox_gateway import GatewayRefusal, child_home, serve, supervisor_pid

    home = child_home(home_fd, root_fd, generation, installation)
    with socket.socket(fileno=listener_fd) as listener, socket.socket(fileno=lifetime_fd) as lifetime:
        parent = supervisor_pid(lifetime)
        if listener.family != socket.AF_INET or listener.getsockname()[0] != "127.0.0.1" or not listener.getsockopt(socket.SOL_SOCKET, socket.SO_ACCEPTCONN):
            raise GatewayRefusal("gateway did not inherit a listening numeric loopback socket")
        _configure(home, provider_port, model, soul)
        os.fchdir(home_fd)
        # Lazy upstream imports must not reparse the receipt command's --profile
        # against the already-selected scratch home.
        sys.argv[1:] = []
        _fence(home, code, provider_port)
        sys.path[:0] = [str(code), str(worker_root / "dependencies")]
        asyncio.run(serve(home, listener, lifetime, generation, parent, _limit_requests))
    return 0


def run(code, worker_root, root_fd, operation, prompt, profile, *, surface, profile_name, installation):
    from elnox_gateway import launch, scratch_generation

    if operation == "tui" and not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise ValueError("the disposable TUI requires an interactive terminal")
    with (scratch_generation(root_fd, installation) as (home, fd),
          launch(code, surface, profile_name, home, fd) as gateway):
        if operation == "tui":
            return _tui(gateway, worker_root, home)
        sys.path.insert(0, str(worker_root / "dependencies"))
        asyncio.run(_text_client(gateway, operation, prompt, profile))
        return 0
