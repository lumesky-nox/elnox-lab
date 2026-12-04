"""Disposable Linux text sessions entered only from the elnox receipt gate."""

import asyncio
from contextlib import ExitStack, asynccontextmanager, contextmanager, nullcontext
import fcntl
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
from threading import get_ident
from urllib.parse import unquote, urlsplit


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
    "session.list": ("limit", "cursor", "scope", "picker", "query"),
    "session.resume": ("session_id", "cols", "display_projection"),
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


def _configure(home, provider_port, model, soul, workspace=None):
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
    environment = _session_env(home)
    if workspace is not None:
        config["terminal"] = {"cwd": str(workspace)}
        environment["TERMINAL_CWD"] = str(workspace)
    (home / "config.yaml").write_text(json.dumps(config), encoding="utf-8")
    environment["ELNOX_FIXTURE_PROVIDER_KEY"] = "elnox-disposable"
    os.environ.clear()
    os.environ.update(environment)
    tempfile.tempdir = str(home / "tmp")


def _fence(home, code, provider_port, database=None):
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
    stored = {database.with_name(database.name + suffix) for suffix in (
        "", "-wal", "-shm", "-journal", ".quarantine.lock", ".fts_rebuild.lock",
    )} if database is not None else set()
    database_identity = database.stat() if database is not None else None
    checking_receipt = None

    @contextmanager
    def finish_receipt():
        nonlocal checking_receipt
        checking_receipt = get_ident()
        try:
            yield
        finally:
            checking_receipt = None

    def check_path(value, fd=-1):
        if isinstance(value, int):
            return
        candidate = Path(os.fsdecode(value))
        if not candidate.is_absolute() and fd not in (None, -1):
            candidate = Path(f"/proc/self/fd/{fd}").resolve(strict=True) / candidate
        candidate = candidate.resolve()
        if candidate not in stored and not candidate.is_relative_to(home):
            raise PermissionError("disposable elnox write outside scratch directory")

    def check_database(value):
        raw = os.fsdecode(value)
        uri = urlsplit(raw) if raw.startswith("file:") else None
        if uri is not None and uri.netloc:
            raise PermissionError("remote SQLite paths are unavailable")
        path = Path(unquote(uri.path) if uri is not None else raw).resolve()
        if database is not None and path == database:
            if not os.path.samestat(database_identity, path.lstat()):
                raise PermissionError("retained session database changed during access")
        elif not path.is_relative_to(home):
            raise PermissionError("SQLite path is outside the admitted session")

    def guard(event, args):
        if checking_receipt == get_ident():
            return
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
                if candidate not in stored and not any(candidate.is_relative_to(root) for root in readable):
                    raise PermissionError("disposable elnox read outside the staged runtime")
        elif event == "sqlite3.connect" and args[0] != ":memory:":
            check_database(args[0])
        elif event == "os.mkdir" and database is not None and Path(os.fsdecode(args[0])) == database.parent:
            if not database.parent.is_dir():
                raise PermissionError("retained session directory is unavailable")
        elif event in mutations:
            offset = mutations[event]
            check_path(args[0], args[offset] if offset is not None else -1)
        elif event == "os.rename":
            check_path(args[0], args[2])
            check_path(args[1], args[3])

    sys.addaudithook(guard)
    return finish_receipt


def _limit_requests(application):
    from agent.context_references import parse_context_references
    from tui_gateway.contracts.registry import unknown_method_message

    def allowed(method, params):
        fields = _SESSION_PARAMS.get(method) if isinstance(method, str) else None
        if fields is None:
            return -32601, unknown_method_message(method if isinstance(method, str) else "invalid")
        if not isinstance(params, dict) or params.keys() - set(fields):
            return -32602, "Unsupported arguments in an elnox text session"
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


async def _chat(connection, prompt, output, resume):
    if resume is None:
        session = await connection.request("session.create", source="cli", request_id=secrets.token_hex(16))
    else:
        session = await connection.request("session.resume", session_id=resume)
    session_id = session["session_id"]
    payload = await connection.request("prompt.submit", session_id=session_id, text=prompt,
                                       submission_id=secrets.token_hex(16))
    if payload.get("status") != "complete":
        raise ValueError(payload.get("text") or "disposable text turn failed")
    print(payload["text"], file=output)
    await connection.request("session.detach", session_id=session_id, subscription_id=session["subscription_id"],
                             end_reason="cli_close")


async def _acp(connection, gateway, profile, retained):
    import acp
    from acp.exceptions import RequestError
    from acp.schema import (AgentCapabilities, Implementation, InitializeResponse, LoadSessionResponse,
                            NewSessionResponse, PromptResponse, TextContentBlock)

    rpc_lock = asyncio.Lock()
    sessions = {}
    admissions = {}

    class Agent:
        def on_connect(self, client):
            self.client = client

        async def initialize(self, **_params):
            return InitializeResponse(protocol_version=acp.PROTOCOL_VERSION, auth_methods=[],
                                      agent_capabilities=AgentCapabilities(load_session=retained),
                                      agent_info=Implementation(name="elnox", version="0.0.0"))

        async def new_session(self, cwd, mcp_servers=None, **_params):
            if cwd != profile or mcp_servers:
                raise RequestError(-32602, "Use the admitted profile directory and omit editor MCP servers")
            async with rpc_lock:
                result = await connection.request("session.create", source="acp", request_id=secrets.token_hex(16))
                session_id = result["session_id"]
                sessions[session_id] = result["subscription_id"]
            return NewSessionResponse(session_id=session_id)

        async def load_session(self, cwd, session_id, mcp_servers=None, **_params):
            if not retained or cwd != profile or mcp_servers:
                raise RequestError(-32602, "Use the admitted retained profile directory and omit editor MCP servers")
            async with rpc_lock:
                try:
                    snapshot = await connection.request("session.resume", session_id=session_id)
                except ValueError as exc:
                    raise RequestError(-32602, str(exc)) from exc
                if snapshot["session_id"] != session_id:
                    raise RequestError(-32602, "Specify the full retained session ID")
                sessions[session_id] = snapshot["subscription_id"]
                for row in snapshot.get("messages", ()):
                    render = {"user": acp.update_user_message_text, "assistant": acp.update_agent_message_text}.get(row["role"])
                    if render is not None and isinstance(row.get("content"), str):
                        await self.client.session_update(session_id, render(row["content"]))
            return LoadSessionResponse()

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
    if retained:
        async with rpc_lock:
            for session_id, subscription in sessions.items():
                await connection.request("session.detach", session_id=session_id, subscription_id=subscription,
                                         end_reason="acp_disconnect")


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


async def _text_client(gateway, operation, prompt, profile, retained, resume):
    async with _connect(gateway) as connection:
        if operation == "acp":
            await _acp(connection, gateway, profile, retained)
        elif operation == "sessions":
            print(json.dumps(await connection.request("session.list", scope="stored", picker=True)))
        else:
            await _chat(connection, prompt, sys.stdout, resume)


def _tui(gateway, worker_root, home, resume):
    from elnox_gateway import GatewayRefusal

    fd = os.memfd_create("elnox-canonical-grant", os.MFD_CLOEXEC | os.MFD_ALLOW_SEALING)
    try:
        os.write(fd, json.dumps(gateway.grant()).encode())
        os.lseek(fd, 0, os.SEEK_SET)
        fcntl.fcntl(fd, _F_ADD_SEALS, _PERMANENT_READ_ONLY_SEALS)
        command = [str(worker_root / "node"), str(worker_root / "tui" / "entry.mjs")]
        environment = dict(_session_env(home), ELNOX_TUI_GRANT_FD=str(fd))
        if resume is not None:
            environment["HERMES_TUI_RESUME"] = resume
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


def _retained_model(config, fallback):
    if config is None:
        return fallback
    from utils.files import fast_safe_load

    value = fast_safe_load(config.decode("utf-8"))
    model = value.get("model") if isinstance(value, dict) else None
    selected = model.get("default") if isinstance(model, dict) else model
    if selected and (not isinstance(selected, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.:/-]{0,127}", selected)):
        raise ValueError("retained session profile has an invalid model name")
    return selected or fallback


def run_gateway_child(code, worker_root, root_fd, home_fd, listener_fd, lifetime_fd, generation,
                      provider_port, model, soul, installation, storage=None, config=None, desktop_profile=None):
    from elnox_gateway import GatewayRefusal, child_home, report_startup, serve, supervisor_pid

    home = child_home(home_fd, root_fd, generation, installation)
    with socket.socket(fileno=listener_fd) as listener, socket.socket(fileno=lifetime_fd) as lifetime:
        parent = supervisor_pid(lifetime)
        if listener.family != socket.AF_INET or listener.getsockname()[0] != "127.0.0.1" or not listener.getsockopt(socket.SOL_SOCKET, socket.SO_ACCEPTCONN):
            raise GatewayRefusal("gateway did not inherit a listening numeric loopback socket")
        report_startup("admitted")
        os.umask(0o077)
        finish_receipt = nullcontext
        storage_stack = ExitStack()
        try:
            database = storage_stack.enter_context(storage) if storage is not None else None
            if database is not None:
                report_startup("storage-ready")
            os.fchdir(home_fd)
            # Lazy imports must not reparse the bootstrap's --profile against scratch.
            sys.argv[1:] = []
            finish_receipt = _fence(home, code, provider_port, database)
            sys.path[:0] = [str(code), str(worker_root / "dependencies")]
            workspace = Path(f"/proc/self/fd/{root_fd}").resolve() if database is not None else None
            _configure(home, provider_port, _retained_model(config, model), soul, workspace)
            if database is None:
                asyncio.run(serve(home, listener, lifetime, generation, parent, _limit_requests, installation=installation))
            else:
                from persistence_assembly import bind_session_database

                with bind_session_database(home, database):
                    asyncio.run(serve(home, listener, lifetime, generation, parent, _limit_requests,
                                      desktop_profile=desktop_profile, installation=installation))
        finally:
            # The trusted receipt check runs after the listener, executor and stores close.
            with finish_receipt():
                storage_stack.close()
    return 0


def _desktop_backend_probe(gateway, profile, installation):
    from http.client import HTTPConnection
    from contextlib import closing

    def fetch(path, headers):
        with closing(HTTPConnection("127.0.0.1", urlsplit(gateway.origin).port, timeout=5)) as connection:
            connection.request("GET", path, headers=headers)
            response = connection.getresponse()
            data = response.read(16385)
            if response.status != 200 or len(data) > 16384:
                raise ValueError(f"owned Desktop gateway refused {path} ({response.status})")
            payload = json.loads(data)
            if not isinstance(payload, dict):
                raise ValueError(f"owned Desktop gateway returned invalid data for {path}")
            return payload

    health = fetch("/api/health", {})
    active = fetch("/api/profiles/active", {"X-Hermes-Gateway-Ticket": gateway.ticket("native-http")})
    status = fetch("/api/status", {"X-Hermes-Gateway-Ticket": gateway.ticket("native-http")})
    if (health.get("ok") is not True or health.get("auth_required") is not True
            or active.get("active") != profile or active.get("current") != profile
            or active.get("instance_id") != gateway.identity[0]
            or status.get("instance_id") != gateway.identity[0] or status.get("install_id") != installation
            or status.get("profile") != profile or status.get("auth_required") is not True
            or status.get("gateway_running") is not True or status.get("gateway_state") != "running"
            or not isinstance(health.get("version"), str) or status.get("version") != health["version"]):
        raise ValueError("owned Desktop gateway returned a foreign backend identity")
    return {"health": health, "active_profile": active, "status": status}


def _desktop_backend_broker(gateway, profile, installation, *, window=False):
    """Hold one checked backend for the supervisor pipe's lifetime."""
    from select import select

    commands = (b"status\n", b"chat-grant\n") if window else (b"status\n",)
    limit = max(map(len, commands))
    pending = b""
    print(json.dumps(_desktop_backend_probe(gateway, profile, installation)), flush=True)
    while gateway.process.poll() is None:
        if not select([0], [], [], 0.25)[0]:
            continue
        chunk = os.read(0, limit + 1 - len(pending))
        if not chunk:
            return  # The desktop closed its pipe or died.
        pending += chunk
        if pending in commands:
            result = (_desktop_backend_probe(gateway, profile, installation) if pending == b"status\n"
                      else {**gateway.grant(), "authority_epoch": gateway.identity[1]})
            print(json.dumps(result), flush=True)
            pending = b""
        elif not any(command.startswith(pending) for command in commands):
            raise ValueError("unsupported owned desktop backend command")
    raise ValueError("the owned desktop gateway generation exited")


def run(code, worker_root, root_fd, operation, prompt, profile, *, surface, profile_name, installation,
        retained=False, resume=None, bootstrap_source=None):
    from elnox_gateway import launch, scratch_generation

    if operation == "tui" and not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise ValueError("the disposable TUI requires an interactive terminal")
    with (scratch_generation(root_fd, installation) as (home, fd),
          launch(code, surface, profile_name, home, fd, verify_exit=retained, bootstrap_source=bootstrap_source) as gateway):
        if operation == "tui":
            return _tui(gateway, worker_root, home, resume)
        if operation == "desktop-probe":
            print(json.dumps(_desktop_backend_probe(gateway, profile_name, installation)))
            return 0
        if operation in ("desktop-broker", "desktop-window-broker"):
            _desktop_backend_broker(gateway, profile_name, installation, window=operation == "desktop-window-broker")
            return 0
        sys.path.insert(0, str(worker_root / "dependencies"))
        asyncio.run(_text_client(gateway, operation, prompt, profile, retained, resume))
        return 0
