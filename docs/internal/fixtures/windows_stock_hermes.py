"""Drive the unmodified stock gateway from a separately pinned disposable environment."""

import asyncio
from contextlib import contextmanager
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.metadata
import json
import os
from pathlib import Path
import socket
import sqlite3
import subprocess
import sys
from threading import Event, Thread
import time
import tomllib
from types import SimpleNamespace
from uuid import uuid4


REPLY = "Independent Hermes answer"
STOCK_KEY = "hermes-peer-only"
SCRIPT = Path(__file__).resolve()


def _stock_inventory(source, home):
    import _sqlite3
    import aiohttp
    import gateway.control_socket
    import psutil
    import pydantic_core
    import websockets
    from cryptography.hazmat.bindings import _rust

    if sys.platform == "win32":
        import win32api
        import win32file
        import win32security

        assert all(module.__file__ for module in (win32api, win32file, win32security))
    assert (sys.version_info[:3] == (3, 14, 9) and sys.flags.isolated and not sys.flags.no_site
            and sys.prefix != sys.base_prefix and sys.maxsize > 2**32)
    prefix = Path(sys.prefix).resolve()
    assert Path(gateway.control_socket.__file__).resolve().is_relative_to(source)
    native = (aiohttp, psutil, pydantic_core, websockets, _rust)
    assert all(Path(module.__file__).resolve().is_relative_to(prefix) for module in native)
    lock = tomllib.loads((source / "uv.lock").read_text(encoding="utf-8"))
    allowed = {(entry["name"], entry["version"]) for entry in lock["package"]}
    packages = {}
    for distribution in importlib.metadata.distributions():
        name = distribution.name.lower().replace("_", "-").replace(".", "-")
        version = distribution.version
        assert (name, version) in allowed, (name, version)
        assert Path(distribution.locate_file("")).resolve().is_relative_to(prefix)
        wheel = distribution.read_text("WHEEL")
        assert wheel, name
        packages[name] = {"version": version, "tags": [line[5:] for line in wheel.splitlines() if line.startswith("Tag: ")]}
    with sqlite3.connect(":memory:") as db:
        assert db.execute("select sqlite_version()").fetchone()[0] == sqlite3.sqlite_version
        db.execute("create virtual table sample using fts5(body)")
    return {
        "python": sys.version, "executable": sys.executable, "prefix": str(prefix),
        "base": sys.base_prefix, "source": str(source), "sqlite": sqlite3.sqlite_version,
        "sqlite_extension_sha256": (hashlib.sha256(Path(_sqlite3.__file__).read_bytes()).hexdigest()
                                    if sys.platform == "win32" else "built in"),
        "base_exe_sha256": hashlib.sha256(Path(sys._base_executable).read_bytes()).hexdigest(),
        "packages": packages, "resources": _stock_resources(home),
    }


def _stock_resources(home):
    from gateway import status
    from hermes_cli.auth import _auth_file_path, _global_auth_file_path

    resolved = {
        "home": home, "locks": status._get_lock_dir(), "pid_file": status._get_pid_path(),
        "gateway_lock": status._get_gateway_lock_path(), "auth": _auth_file_path(),
        "fallback_auth": _global_auth_file_path(), "shared_auth": Path(os.environ["HERMES_SHARED_AUTH_DIR"]),
        "plugins": home / "plugins", "plugin_data": home / "plugin-data",
    }
    task = {}
    if sys.platform == "win32":
        from gateway.control_socket import windows_pipe_name
        from hermes_cli.gateway_windows import get_startup_entry_path, get_task_name

        task = {"control_pipe": windows_pipe_name(home), "scheduled_task_selector": get_task_name()}
        resolved["startup_selector"] = get_startup_entry_path()
    root = home.parents[2]
    if not all(val is None or val.resolve().is_relative_to(root) for val in resolved.values()):
        raise RuntimeError(f"stock Hermes resolved a resource outside its disposable root: {resolved}")
    return {**{key: str(value) if value is not None else None for key, value in resolved.items()}, **task}


def _stock_control(home, verb, **params):
    from gateway.control_socket import query_gateway_control

    return query_gateway_control(home, verb, timeout=2.0, params=params)


async def _stock_session(home, session, admission, prompt):
    from hermes_cli.gateway_client import GatewayClient, gateway_ws_target
    from websockets.asyncio.client import connect

    identity = _stock_control(home, "identify")
    assert identity and identity["state"] == "ready"
    ticket = _stock_control(home, "session-ticket", profile_id=str(home), instance_id=identity["instance_id"],
                            purpose="interactive")
    assert ticket and identity["api_origin"].startswith("http://127.0.0.1:")
    url, protocols = gateway_ws_target(SimpleNamespace(api_origin=identity["api_origin"]), ticket["ticket"])
    async with connect(url, subprotocols=protocols, proxy=None, open_timeout=3, close_timeout=1) as channel:
        async with GatewayClient(channel) as client:
            if session is None:
                created = await client.rpc("session.create", source="cli", request_id=uuid4().hex)
                session = created["session_id"]
            if prompt is not None:
                sent = await client.rpc("prompt.submit", session_id=session, input_id=uuid4().hex, text=prompt)
                admission = sent["admission_id"]
            for _ in range(100):
                receipt = await client.rpc("prompt.receipt", session_id=session, admission_id=admission, _timeout=3)
                if receipt["status"] == "terminal":
                    break
                await asyncio.sleep(0.1)
            else:
                raise RuntimeError("stock provider turn did not settle")
            snapshot = await client.rpc("session.resume", session_id=session, _timeout=3)
            return {"session": session, "admission": admission, "receipt": receipt, "messages": snapshot["messages"]}


def _process_info(identity):
    import psutil

    process = psutil.Process(identity["pid"])
    if process.username() != psutil.Process().username():
        raise RuntimeError("stock gateway belongs to a different Windows account")
    return {**identity, "image": process.exe(), "parents": [parent.pid for parent in process.parents()],
            "cmdline": process.cmdline(), "username": process.username()}


def _run_child(source, action, arguments):
    sys.path.insert(0, str(source))
    home = Path(os.environ["HERMES_HOME"]).resolve(strict=True)

    def identify():
        identity = _stock_control(home, "identify")
        return _process_info(identity) if identity and identity["state"] == "ready" else None

    operations = {
        "inventory": lambda: _stock_inventory(source, home),
        "identify": identify,
        "stop": lambda: _stock_control(home, "pause-for-update"),
        "turn": lambda: asyncio.run(_stock_session(home, **json.loads(arguments[0]))),
    }
    if action not in operations:
        raise ValueError(action)
    print(json.dumps(operations[action]()), flush=True)


class _Provider(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self):
        self.active = Event()
        self.release = Event()
        self.release.set()
        self.requests = []
        super().__init__(("127.0.0.1", 0), _Request)

    def server_bind(self):
        if sys.platform == "win32":
            self.allow_reuse_address = False
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()

    def hold(self):
        self.active.clear()
        self.release.clear()


class _Request(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def _json(self, body):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def do_GET(self):
        if self.path == "/v1/models":
            self._json({"object": "list", "data": [{"id": "hermes-peer-model", "context_length": 128000}]})
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/v1/chat/completions" or self.headers.get("Authorization") != f"Bearer {STOCK_KEY}":
            self.send_error(403)
            return
        length = int(self.headers.get("Content-Length", 0))
        if not 0 < length < 1_000_000:
            self.send_error(400)
            return
        data = json.loads(self.rfile.read(length))
        self.server.requests.append(data)
        if not data.get("stream"):
            self._json({"id": "hermes-stock", "model": "hermes-peer-model", "object": "chat.completion",
                        "choices": [{"index": 0, "message": {"role": "assistant", "content": REPLY},
                                     "finish_reason": "stop"}]})
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        try:
            self._chunk({"role": "assistant", "content": "Independent "})
            self.server.active.set()
            if not self.server.release.wait(30):
                return
            self._chunk({"content": "Hermes answer"})
            self._chunk({}, finish="stop")
            self.wfile.write(b"data: [DONE]\n\n")
            self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass  # expected when the fixture kills its stock process during the stream

    def _chunk(self, delta, finish=None):
        payload = {"id": "hermes-stock", "model": "hermes-peer-model", "object": "chat.completion.chunk",
                   "choices": [{"index": 0, "delta": delta, "finish_reason": finish}]}
        self.wfile.write(f"data: {json.dumps(payload)}\n\n".encode())
        self.wfile.flush()


class StockGateway:
    def __init__(self, prepared, root, provider):
        self.source = prepared / "source"
        venv = prepared / "environment"
        self.python = venv / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
        self.home = root / ".hermes" / "profiles" / "fenko"
        self.home.mkdir(parents=True)
        self.root = root
        self.provider = provider
        self.process = self.identity = None
        for directory in ("account", "tmp", "runtime", "state", "Roaming", "Local"):
            (root / directory).mkdir()
        base = f"http://127.0.0.1:{provider.server_port}"
        config = {
            "gateway": {"standalone": True},
            "model": {"provider": "custom", "default": "hermes-peer-model", "base_url": base + "/v1",
                      "key_env": "OPENAI_API_KEY"},
            "platform_toolsets": {"cli": []}, "updates": {"check": False}, "model_catalog": {"enabled": False},
            "models_dev": {"url": base + "/models-dev-offline"},
            "auxiliary": {"title_generation": {"enabled": False}},
        }
        (self.home / "config.yaml").write_text(json.dumps(config), encoding="utf-8")
        (self.home / "SOUL.md").write_text("You are Hermes, an independent stock fixture.", encoding="utf-8")
        self.env = {key: os.environ[key] for key in ("SystemRoot", "WINDIR", "COMSPEC") if key in os.environ}
        self.env.update(
            HOME=str(root / "account"), USERPROFILE=str(root / "account"), HERMES_HOME=str(self.home),
            HERMES_RUNTIME_DIR=str(root / "runtime"), XDG_RUNTIME_DIR=str(root / "runtime"),
            XDG_STATE_HOME=str(root / "state"), HERMES_SHARED_AUTH_DIR=str(root / "runtime"),
            TEMP=str(root / "tmp"), TMP=str(root / "tmp"), TMPDIR=str(root / "tmp"),
            APPDATA=str(root / "Roaming"), LOCALAPPDATA=str(root / "Local"),
            HERMES_DISABLE_LAZY_INSTALLS="1", HERMES_SKIP_PIP="1", OPENAI_API_KEY=STOCK_KEY,
            PATH="", LANG="C.UTF-8", NO_PROXY="127.0.0.1,localhost",
        )

    def command(self, action, *values):
        return [self.python, "-I", "-B", SCRIPT, self.source, action, *values]

    def query(self, action, *values, timeout=25):
        result = subprocess.run(self.command(action, *values), cwd=self.source, env=self.env, encoding="utf-8",
                                errors="replace", capture_output=True, check=False, timeout=timeout)
        if result.returncode:
            raise RuntimeError(f"stock Hermes {action} returned {result.returncode}: {result.stderr[-4000:]}")
        return json.loads(result.stdout.splitlines()[-1])

    def start(self):
        if self.process is not None:
            raise RuntimeError("stock gateway fixture already owns a process")
        self.log = self.root / f"gateway-{uuid4().hex}.log"
        with self.log.open("wb") as output:
            command = [self.python, "-s", "-P", "-B", "-u", "-m", "gateway.run"]
            environment = {**self.env, "PYTHONPATH": str(self.source)}
            self.process = subprocess.Popen(command, cwd=self.source, env=environment,
                                            stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT)

    def ready(self, timeout=25):
        deadline = time.monotonic() + timeout
        while self.process.poll() is None and time.monotonic() < deadline:
            identity = self.query("identify", timeout=5)
            if identity:
                if (Path(identity["hermes_home"]).resolve() != self.home or
                        self.process.pid not in [identity["pid"], *identity["parents"]] or
                        not Path(identity["image"]).resolve().is_relative_to(self.source.parent) or
                        identity["cmdline"][-2:] != ["-m", "gateway.run"]):
                    raise RuntimeError(f"stock control answered from a foreign process: {identity}")
                self.identity = identity
                evidence = {key: identity.get(key) for key in
                            ("pid", "start_time", "image", "parents", "username", "api_origin", "instance_id")}
                print(f"Stock Hermes live control {json.dumps(evidence)}", flush=True)
                return identity
            Event().wait(0.15)
        raise RuntimeError(f"stock Hermes never became ready: {self.log.read_text(encoding='utf-8', errors='replace')[-6000:]}")

    def turn(self, prompt=None, previous=None):
        values = {"prompt": prompt, "session": previous["session"] if previous else None,
                  "admission": previous["admission"] if previous else None}
        return self.query("turn", json.dumps(values), timeout=22)

    def stop(self, *, crash=False):
        process, self.process = self.process, None
        if process is None:
            return
        try:
            if process.poll() is None and not crash and self.identity:
                stopped = self.query("stop", timeout=8)
                if not stopped or stopped["pid"] != self.identity["pid"]:
                    raise RuntimeError("stock control did not acknowledge its own shutdown")
                process.wait(timeout=12)
            elif process.poll() is None:
                self._kill(process)
        finally:
            if process.poll() is None:
                self._kill(process)
            self.identity = None
        if self.query("identify", timeout=5) is not None:
            raise RuntimeError("stock control remained live after its gateway process exited")

    @staticmethod
    def _kill(process):
        if sys.platform == "win32":
            taskkill = Path(os.environ["SystemRoot"]) / "System32/taskkill.exe"
            subprocess.run([taskkill, "/PID", str(process.pid), "/T", "/F"], capture_output=True, check=True, timeout=10)
        else:
            process.kill()
        process.wait(timeout=8)


@contextmanager
def stock_fixture(prepared, root):
    with _Provider() as provider:
        thread = Thread(target=provider.serve_forever, daemon=True)
        thread.start()
        stock = StockGateway(prepared.resolve(strict=True), root, provider)
        try:
            yield stock
        finally:
            provider.release.set()
            try:
                stock.stop()
            finally:
                provider.shutdown()
                thread.join(timeout=3)


def assert_turn(turn, prompt):
    transcript = [(row["role"], row["content"]) for row in turn["messages"]]
    if turn["receipt"]["outcome"] != "completed" or transcript[-2:] != [("user", prompt), ("assistant", REPLY)]:
        raise RuntimeError(f"stock Hermes did not settle its exact conversation: {turn}")
    return hashlib.sha256(json.dumps(turn["messages"], sort_keys=True).encode()).hexdigest()


def verify_stock(prepared, root):
    with stock_fixture(prepared, root) as stock:
        print("Stock Hermes ABI inventory " + json.dumps(stock.query("inventory"), sort_keys=True), flush=True)
        stock.start()
        first = stock.ready()
        seed = stock.turn("Independent Hermes qualification")
        digest = assert_turn(seed, "Independent Hermes qualification")
        stock.stop()
        stock.start()
        successor = stock.ready()
        restored = stock.turn(previous=seed)
        if successor["instance_id"] == first["instance_id"] or restored != seed or len(stock.provider.requests) != 1:
            raise RuntimeError("stock gateway restart changed the transcript, terminal receipt or provider count")
        print(f"Stock Hermes qualification passed on {sys.platform}: exact transcript SHA256={digest} "
              f"and terminal receipt {seed['admission']} restored without a second model request.", flush=True)


if __name__ == "__main__":
    checkout, action, *arguments = sys.argv[1:]
    _run_child(Path(checkout).resolve(strict=True), action, arguments)
