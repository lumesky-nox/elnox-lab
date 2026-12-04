"""Disposable Linux text sessions entered only from the elnox receipt gate."""

import asyncio
import atexit
from contextlib import redirect_stdout
import hmac
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
from threading import Event, Thread, get_ident
import time


# Keep the same session and prompt handlers as Ink. This worker never exposes
# the stock setup, command dispatch, plugin, workspace or maintenance methods.
_SESSION_PARAMS = {
    "gateway.ping": (),
    "session.create": ("cols", "idempotency_key"),
    "session.list": ("limit",),
    "session.resume": ("session_id", "cols"),
    "session.close": ("session_id",),
    "session.interrupt": ("session_id",),
    "terminal.resize": ("session_id", "cols"),
    "prompt.submit": ("session_id", "text", "queued", "submission_id"),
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
        "platform_toolsets": {"cli": []},
        "mcp_servers": {},
        "agent": {"api_max_retries": 1},
        "updates": {"check": False},
        "model_catalog": {"enabled": False},
        "models_dev": {"url": origin + "/models-dev-offline"},
        "compression": {"enabled": False},
        "auxiliary": {"title_generation": {"enabled": False}},
        "onboarding": {"profile_build": "off"},
    }
    (home / "config.yaml").write_text(json.dumps(config), encoding="utf-8")
    terminal = os.environ.get("TERM", "xterm-256color")
    os.environ.clear()
    os.environ.update({
        "TERM": terminal, "LANG": "C.UTF-8", "TZ": "UTC", "PATH": "",
        "HOME": str(home), "HERMES_HOME": str(home), "HERMES_RUNTIME_DIR": str(home / "run"),
        "HERMES_SHARED_AUTH_DIR": str(home / "run"), "XDG_CACHE_HOME": str(home / "cache"),
        "XDG_CONFIG_HOME": str(home / "config"), "XDG_RUNTIME_DIR": str(home / "run"),
        "TMPDIR": str(home / "tmp"), "HERMES_DISABLE_LAZY_INSTALLS": "1", "HERMES_SKIP_PIP": "1",
        "ELNOX_FIXTURE_PROVIDER_KEY": "elnox-disposable",
    })
    tempfile.tempdir = str(home / "tmp")


def _fence(home, code, ports, node_command):
    """Fence inherited Python side effects in this disposable process."""
    closing = Event()
    owner_thread = get_ident()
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
        if closing.is_set() and get_ident() != owner_thread:
            raise PermissionError("disposable elnox session is closing")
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
            if not isinstance(address, tuple) or address[0] != "127.0.0.1" or address[1] not in ports:
                raise PermissionError("disposable elnox accepts only its enrolled loopback endpoints")
        elif event == "socket.getaddrinfo" and (args[0] != "127.0.0.1" or args[1] not in ports):
            raise PermissionError("disposable elnox does not resolve remote endpoints")
        elif event in {"socket.bind", "socket.gethostbyname", "socket.gethostbyaddr"}:
            raise PermissionError("disposable elnox uses its already bound listener and numeric endpoints")
        elif event == "subprocess.Popen":
            if node_command is None or args[0] != node_command[0] or args[1] != node_command:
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
    return closing


def _app(token):
    from starlette.applications import Starlette
    from starlette.routing import WebSocketRoute
    from starlette.websockets import WebSocket
    from agent.context_references import parse_context_references
    from tui_gateway import server
    from tui_gateway.ws import handle_ws

    server._stdio_transport = server._detached_ws_transport

    class TextSessionSocket(WebSocket):
        async def receive_text(self):
            while True:
                data = await super().receive_text()
                try:
                    request = json.loads(data)
                except ValueError:
                    return data  # Use the inherited JSON-RPC parse error.
                if not isinstance(request, dict):
                    return data
                method, rid = request.get("method"), request.get("id")
                if method == "setup.status":
                    await self.send_json({"jsonrpc": "2.0", "id": rid,
                                          "result": {"provider_configured": True}})
                    continue
                fields = _SESSION_PARAMS.get(method) if isinstance(method, str) else None
                params = request.get("params", {})
                if fields is None or not isinstance(params, dict) or params.keys() - set(fields):
                    await self.send_json({"jsonrpc": "2.0", "id": rid, "error": {
                        "code": -32601, "message": "Unavailable in a disposable elnox text session"}})
                    continue
                if method == "prompt.submit":
                    text = params.get("text")
                    if not isinstance(text, str) or not text.strip() or len(text) > 32768:
                        await self.send_json({"jsonrpc": "2.0", "id": rid, "error": {
                            "code": -32602, "message": "Supply 1 to 32768 characters of text"}})
                        continue
                    if parse_context_references(text, plugins=False):
                        await self.send_json({"jsonrpc": "2.0", "id": rid, "error": {
                            "code": -32602, "message": "Context references are unavailable in a disposable elnox session"}})
                        continue
                return data

    async def session(ws):
        if not hmac.compare_digest(ws.query_params.get("token", "").encode(), token.encode()):
            await ws.close(code=4401)
            return
        await handle_ws(TextSessionSocket(ws.scope, ws.receive, ws.send))

    return Starlette(routes=[WebSocketRoute("/session", session)])


class TextConnection:
    def __init__(self, wire):
        self.wire = wire
        self.serial = 0

    async def request(self, method, **params):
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
                event = frame.get("params", {})
                if (turn and frame.get("method") == "event" and event.get("type") == "message.complete"
                        and event.get("session_id") == params["session_id"]):
                    completed = event["payload"]
        return completed if turn else reply["result"]


async def _chat(connection, prompt, output):
    session = await connection.request("session.create")
    session_id = session["session_id"]
    payload = await connection.request("prompt.submit", session_id=session_id, text=prompt)
    if payload.get("status") != "complete":
        raise ValueError(payload.get("text") or "disposable text turn failed")
    print(payload["text"], file=output)
    await connection.request("session.close", session_id=session_id)


async def _acp(connection, url, profile, output):
    import acp
    from acp.exceptions import RequestError
    from acp.schema import Implementation, InitializeResponse, NewSessionResponse, PromptResponse, TextContentBlock
    from acp.stdio import stdio_streams
    from websockets.asyncio.client import connect

    rpc_lock = asyncio.Lock()
    sessions = set()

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
                result = await connection.request("session.create")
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
                result = await connection.request("prompt.submit", session_id=session_id, text=text)
            if result["status"] not in ("complete", "interrupted"):
                raise RequestError(-32603, result.get("text") or "Disposable text turn failed")
            if result.get("text"):
                await self.client.session_update(session_id, acp.update_agent_message_text(result["text"]))
            return PromptResponse(stop_reason="cancelled" if result["status"] == "interrupted" else "end_turn")

        async def cancel(self, session_id, **_params):
            if session_id in sessions:
                async with connect(url, proxy=None, open_timeout=10) as wire:
                    await TextConnection(wire).request("session.interrupt", session_id=session_id)

    with redirect_stdout(output):
        reader, writer = await stdio_streams(limit=262144)
    try:
        await acp.run_agent(Agent(), input_stream=writer, output_stream=reader)
    finally:
        writer.close()


async def _text_client(url, operation, prompt, profile, output):
    from websockets.asyncio.client import connect

    async with connect(url, proxy=None, open_timeout=10) as wire:
        connection = TextConnection(wire)
        if operation == "acp":
            await _acp(connection, url, profile, output)
        else:
            await _chat(connection, prompt, output)


def _serve(listener, application, url, node_command, operation, prompt, profile, output):
    import uvicorn

    server = uvicorn.Server(uvicorn.Config(application, log_config=None, access_log=False,
                                           lifespan="off", ws_max_size=262144, timeout_graceful_shutdown=3))
    thread = Thread(  # health: allow HX012 -- The isolated worker serves a single process-wide scratch profile.
        target=server.run, kwargs={"sockets": [listener]}, daemon=True,
    )
    thread.start()
    try:
        if node_command is None:
            asyncio.run(_text_client(url, operation, prompt, profile, output))
            return 0
        # The worker already replaced the entire environment with its scratch selectors.
        node_env = dict(os.environ, HERMES_TUI_GATEWAY_URL=url)
        node_env.pop("ELNOX_FIXTURE_PROVIDER_KEY")
        with subprocess.Popen(node_command, env=node_env) as tui:
            try:
                return tui.wait()  # health: allow HX006 -- The foreground terminal stays open until the user exits.
            except KeyboardInterrupt:
                # The controlling terminal sends the same interrupt to Ink.
                return tui.wait(timeout=8)
    finally:
        server.should_exit = True
        thread.join(timeout=8)


def run(code, worker_root, root_fd, provider_port, model, soul, operation, prompt, profile):
    """Start the admitted runtime after projecting only disposable selectors."""
    if operation == "tui" and not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise ValueError("the disposable TUI requires an interactive terminal")
    output = sys.stdout
    home = Path(tempfile.mkdtemp(prefix="elnox-session-", dir=f"/proc/self/fd/{root_fd}")).resolve(strict=True)
    # Inherited atexit handlers close session records and may open scratch DBs.
    # Register first so the directory is removed after those handlers finish.
    atexit.register(shutil.rmtree, home)
    _configure(home, provider_port, model, soul)
    os.chdir(home)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        port = listener.getsockname()[1]
        token = secrets.token_urlsafe(32)
        url = f"ws://127.0.0.1:{port}/session?token={token}"
        node = [str(worker_root / "node"), str(worker_root / "tui" / "entry.mjs")] if operation == "tui" else None
        closing = _fence(home, code, {provider_port, port}, node)
        sys.path[:0] = [str(code), str(worker_root / "dependencies")]
        try:
            return _serve(listener, _app(token), url, node, operation, prompt, profile, output)
        finally:
            closing.set()
