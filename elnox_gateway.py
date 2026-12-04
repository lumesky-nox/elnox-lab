"""Receipt-bound supervision of the disposable canonical Linux gateway."""

import asyncio
from contextlib import contextmanager, suppress
import json
import os
from pathlib import Path
import re
import secrets
import select
import signal
import shutil
import socket
import stat
import struct
import subprocess
import sys
import tempfile
from types import SimpleNamespace


if sys.platform == "linux":
    import fcntl

    _DIRECTORY_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


PROTOCOL = "hermes-gateway-v1"
_SOCKET = "gateway.sock"
_SCRATCH_PREFIX = "elnox-session-"
_SCRATCH_NAME = re.compile(_SCRATCH_PREFIX + r"[0-9a-f]{32}")
_SCRATCH_OWNER = ".elnox-disposable-owner"
_SHUTDOWN_SECONDS = 8
_READINESS = frozenset({"session-authority-v1", "durable-admission-v1", "event-replay-v1"})
_STARTUP_PHASES = ("admitted", "storage-ready", "loading-gateway", "initializing-authority", "authority-ready",
                   "listener-ready")
_STARTUP_LOG = "owned gateway startup phase: "
_CHECKED_BOOTSTRAP = """\
import os, sys
with os.fdopen(int(sys.argv[1]), 'rb') as source:
    sys.argv = sys.argv[2:]
    __file__ = sys.argv[0]
    program = compile(source.read(), __file__, 'exec')
exec(program)
"""


class GatewayRefusal(ValueError):
    """The launch could not prove the canonical gateway's ownership."""


def report_startup(phase):
    print(_STARTUP_LOG + phase, file=sys.stderr, flush=True)


def _file_id(node):
    return node.st_dev, node.st_ino


def _scratch_receipt(installation, root_id, name, node):
    return json.dumps([1, installation, root_id, name, *_file_id(node)]).encode("utf-8")


def _verify_scratch(home_fd, installation, root_id, name):
    node = os.fstat(home_fd)
    if not stat.S_ISDIR(node.st_mode) or node.st_uid != os.getuid() or node.st_mode & 0o077:
        raise GatewayRefusal("gateway scratch directory is not private")
    with os.fdopen(os.open(_SCRATCH_OWNER, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                           dir_fd=home_fd), "rb") as record:
        owner = os.fstat(record.fileno())
        expected = _scratch_receipt(installation, root_id, name, node)
        if (not stat.S_ISREG(owner.st_mode) or owner.st_nlink != 1 or owner.st_uid != os.getuid()
                or owner.st_mode & 0o077 or record.read(len(expected) + 1) != expected):
            raise GatewayRefusal("gateway scratch receipt does not match this installation")
    return _file_id(node)


def _reap_scratch(root_fd, installation, root_id):
    for name in os.listdir(root_fd):
        if not _SCRATCH_NAME.fullmatch(name):
            continue
        try:
            fd = os.open(name, _DIRECTORY_FLAGS, dir_fd=root_fd)
            try:
                # The launcher and its gateway share one open file description.
                # A new open can only lock it once both have stopped using it.
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                if _verify_scratch(fd, installation, root_id, name) == _file_id(os.stat(
                    name, dir_fd=root_fd, follow_symlinks=False,
                )):
                    shutil.rmtree(name, dir_fd=root_fd)
            finally:
                os.close(fd)
        except (OSError, GatewayRefusal):
            continue  # An active, ambiguous or foreign entry remains in place.


@contextmanager
def scratch_generation(root_fd, installation):
    root_id = _file_id(os.fstat(root_fd))
    _reap_scratch(root_fd, installation, root_id)
    name = _SCRATCH_PREFIX + secrets.token_hex(16)
    home = Path(f"/proc/self/fd/{root_fd}").resolve(strict=True) / name
    os.mkdir(name, 0o700, dir_fd=root_fd)
    fd = os.open(name, _DIRECTORY_FLAGS, dir_fd=root_fd)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
        with os.fdopen(os.open(_SCRATCH_OWNER, flags, 0o600, dir_fd=fd), "wb") as record:
            record.write(_scratch_receipt(installation, root_id, name, os.fstat(fd)))
        yield home, fd
    finally:
        try:
            if _file_id(os.fstat(fd)) == _file_id(os.stat(name, dir_fd=root_fd, follow_symlinks=False)):
                shutil.rmtree(name, dir_fd=root_fd)
        finally:
            os.close(fd)


def _peer(connection):
    fmt = "3i"
    return struct.unpack(fmt, connection.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize(fmt)))[:2]


def supervisor_pid(lifetime):
    pid, uid = _peer(lifetime)
    if uid != os.getuid() or pid != os.getppid() or select.select([lifetime], [], [], 0)[0]:
        raise GatewayRefusal("gateway did not inherit a live supervisor rendezvous")
    return pid


class OwnedGateway:
    """Pin one subprocess, private control inode, and parent-bound TCP listener."""

    def __init__(self, process, home, home_fd, origin, generation):
        self.process = process
        self.home = home
        self.home_fd = home_fd
        self.origin = origin
        self.generation = generation
        self.identity = None
        self.socket_id = None

    def _request(self, verb, **params):
        if self.process.poll() is not None:
            raise GatewayRefusal("owned canonical gateway exited")
        path = Path(f"/proc/self/fd/{self.home_fd}") / _SOCKET
        node = path.lstat()
        identity = node.st_dev, node.st_ino
        if not stat.S_ISSOCK(node.st_mode) or node.st_uid != os.getuid() or node.st_mode & 0o077:
            raise GatewayRefusal("gateway rendezvous is not a private owned socket")
        if self.socket_id is not None and identity != self.socket_id:
            raise GatewayRefusal("gateway rendezvous was replaced")
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as peer:
            peer.settimeout(2)
            peer.connect(str(path))
            if _peer(peer) != (self.process.pid, os.getuid()) or self.process.poll() is not None:
                raise GatewayRefusal("gateway rendezvous has a foreign process identity")
            live = path.lstat()
            if identity != (live.st_dev, live.st_ino):
                raise GatewayRefusal("gateway rendezvous changed while connecting")
            frame = {"protocol": 1, "verb": verb, "id": 1, "params": params}
            peer.sendall(json.dumps(frame).encode() + b"\n")
            with peer.makefile("rb") as reply:
                data = reply.readline(16385)
        if len(data) > 16384 or not data.endswith(b"\n"):
            raise GatewayRefusal("invalid gateway control frame")
        answer = json.loads(data)
        if not isinstance(answer, dict) or answer.get("ok") is not True or answer.get("protocol") != 1 or answer.get("id") != 1:
            raise GatewayRefusal("owned gateway refused its control request")
        result = answer.get("result")
        if not isinstance(result, dict):
            raise GatewayRefusal("invalid gateway control response")
        self.socket_id = identity
        return result

    def _identify(self):
        info = self._request("identify")
        capabilities = info.get("capabilities")
        if (info.get("pid") != self.process.pid or info.get("home") != str(self.home)
                or info.get("generation") != self.generation or info.get("api_origin") != self.origin
                or info.get("runtime_protocol") != 1 or info.get("state") != "ready"
                or info.get("served_profiles") != [{"profile_id": str(self.home), "home": str(self.home)}]
                or not isinstance(capabilities, list) or not all(isinstance(field, str) for field in capabilities)
                or not _READINESS.issubset(capabilities)):
            raise GatewayRefusal("gateway startup generation or profile binding did not match")
        instance = info.get("instance_id")
        epoch = info.get("authority_epoch")
        if not isinstance(instance, str) or not re.fullmatch("[0-9a-f]{32}", instance) or type(epoch) is not int or epoch < 1:
            raise GatewayRefusal("gateway did not publish a canonical authority generation")
        if self.identity is not None and (instance, epoch) != self.identity:
            raise GatewayRefusal("gateway authority changed after startup")
        self.identity = instance, epoch

    def wait_ready(self, ready, timeout=35):
        readable, _, _ = select.select([ready], [], [], timeout)
        if not readable:
            raise GatewayRefusal("owned gateway rendezvous timed out")
        marker = os.read(ready, 1)
        if not marker:
            with suppress(subprocess.TimeoutExpired):
                self.process.wait(timeout=0.5)  # Let child bootstrap report its refusal after closing the socket.
            raise GatewayRefusal("owned gateway closed its readiness channel before publishing")
        if marker != b"1":
            raise GatewayRefusal("owned gateway published an invalid readiness marker")
        self._identify()

    def ticket(self, purpose):
        self._identify()
        instance, _ = self.identity
        grant = self._request("session-ticket", profile_id=str(self.home), instance_id=instance,
                              purpose=purpose, scope="profile", restart_wait="refuse")
        ticket = grant.get("ticket")
        if (grant.get("instance_id") != instance or grant.get("profile_id") != str(self.home)
                or grant.get("runtime_protocol") != 1 or not isinstance(ticket, str)
                or not re.fullmatch("[A-Za-z0-9_-]{43}", ticket) or self.process.poll() is not None):
            raise GatewayRefusal("gateway returned a foreign or invalid attach ticket")
        return ticket

    def grant(self):
        ticket = self.ticket("interactive")
        return {"url": self.origin.replace("http:", "ws:", 1) + "/api/ws",
                "protocols": [PROTOCOL, f"hermes-gateway-ticket.{ticket}"],
                "profile_id": str(self.home), "instance_id": self.identity[0]}


def _child_log(log):
    # The child may still be writing through the shared open file description.
    size = os.fstat(log.fileno()).st_size
    return os.pread(log.fileno(), 8192, max(0, size - 8192)).decode("utf-8", errors="replace").strip()


def _last_startup_phase(log):
    for line in reversed(log.splitlines()):
        if line.startswith(_STARTUP_LOG):
            phase = line.removeprefix(_STARTUP_LOG)
            if phase in _STARTUP_PHASES:
                return phase
    return None


def _spawn_gateway(code, home, args, descriptors, log, bootstrap_source):
    interpreter = [sys.executable, "-I", "-S", "-B"]
    inherited = re.fullmatch(r"/proc/self/fd/([0-9]+)", sys.executable)
    if inherited:
        # The build-bound Desktop entry already checked this executable inode.
        descriptors += (int(inherited[1]),)
    command = [str(code / "elnox_bootstrap.py"), *args]
    if bootstrap_source is None:
        return subprocess.Popen([*interpreter, *command], cwd=home, env={}, stdin=subprocess.DEVNULL,
                                stdout=log, stderr=subprocess.STDOUT, pass_fds=descriptors, start_new_session=True)
    with tempfile.TemporaryFile(dir=home.parent) as checked:
        checked.write(bootstrap_source)
        checked.seek(0)
        fd = checked.fileno()
        return subprocess.Popen([*interpreter, "-c", _CHECKED_BOOTSTRAP, str(fd), *command], cwd=home, env={},
                                stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                pass_fds=(*descriptors, fd), start_new_session=True)


@contextmanager
def launch(code, surface, profile, home, home_fd, *, verify_exit=False, bootstrap_source=None):
    generation = secrets.token_hex(16)
    receive, publish = socket.socketpair()
    with (socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener,
          tempfile.TemporaryFile(dir=home.parent) as log, receive, publish):
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        origin = f"http://127.0.0.1:{listener.getsockname()[1]}"
        fd = listener.fileno()
        publish_fd = publish.fileno()
        args = [surface, "--profile", profile, "--owned-gateway", str(home_fd), str(fd), str(publish_fd), generation]
        process = _spawn_gateway(code, home, args, (home_fd, fd, publish_fd), log, bootstrap_source)
        publish.close()
        with process:
            gateway = OwnedGateway(process, home, home_fd, origin, generation)
            ready = False
            completed = False
            try:
                gateway.wait_ready(receive.fileno())
                ready = True
                yield gateway
                completed = True
            except GatewayRefusal as exc:
                diagnostic = str(exc)
                detail = _child_log(log)
                phase = _last_startup_phase(detail) if not ready else None
                if phase:
                    diagnostic += f" (last startup phase: {phase})"
                if process.poll() is not None:
                    if detail:
                        diagnostic += f"\n{detail}"
                if diagnostic != str(exc):
                    raise GatewayRefusal(diagnostic) from exc
                raise
            finally:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait(timeout=5)
                if completed and verify_exit and process.returncode != 0:
                    raise GatewayRefusal(f"retained gateway did not exit cleanly ({process.returncode})\n{_child_log(log)}")


def child_home(home_fd, root_fd, generation, installation):
    if not re.fullmatch("[0-9a-f]{32}", generation):
        raise GatewayRefusal("invalid gateway launch generation")
    home = Path(f"/proc/self/fd/{home_fd}").resolve(strict=True)
    runtime_root = Path(f"/proc/self/fd/{root_fd}").resolve(strict=True)
    if (home.parent != runtime_root or not _SCRATCH_NAME.fullmatch(home.name)
            or _verify_scratch(home_fd, installation, _file_id(os.fstat(root_fd)), home.name) != _file_id(home.lstat())):
        raise GatewayRefusal("gateway scratch directory is outside the admitted runtime")
    if os.listdir(home_fd) != [_SCRATCH_OWNER]:
        raise GatewayRefusal("gateway scratch directory is not a fresh generation")
    return home


def _ticket_request(runner, params, home, desktop):
    if not isinstance(params, dict) or runner.session_runtime_descriptor["state"] != "ready":
        return False
    purpose = params.get("purpose")
    return purpose in (("interactive", "native-http") if desktop else ("interactive",)) and params == {
        "profile_id": str(home), "instance_id": runner.session_ticket_store.instance_id,
        "purpose": purpose, "scope": "profile", "restart_wait": "refuse",
    }


async def _private_control(runner, home, generation, parent_pid, desktop):
    from gateway.control_socket import GatewayControlServer

    def identify():
        return {**runner.session_runtime_descriptor, "pid": os.getpid(), "home": str(home),
                "generation": generation}

    control = GatewayControlServer(home, verb_handlers={"identify": identify})
    control.ticket_store = runner.session_ticket_store

    async def request(reader, writer):
        try:
            if _peer(writer.get_extra_info("socket")) != (parent_pid, os.getuid()):
                return
            raw = await asyncio.wait_for(reader.readline(), 2)
            payload = json.loads(raw)
            if not isinstance(payload, dict) or payload.get("verb") not in {"identify", "session-ticket"}:
                return
            if payload["verb"] == "session-ticket" and not _ticket_request(runner, payload.get("params"), home, desktop):
                return
            writer.write(control.handle_request_line(raw, f"uid:{os.getuid()}"))
            await writer.drain()
        except (OSError, ValueError):
            pass
        finally:
            writer.close()
            await writer.wait_closed()

    # Bind relative to the verified scratch cwd to stay inside Linux's sun_path
    # limit even when the installation path is long. bind() refuses a stale node.
    old_umask = os.umask(0o177)
    try:
        return await asyncio.start_unix_server(request, path=_SOCKET, limit=16384)
    finally:
        os.umask(old_umask)


def _desktop_routes(runner, host, home, profile, installation):
    from hermes_cli.dashboard_auth.native_http import authenticate_native_http
    from hermes_cli.version_info import get_version_info
    from starlette.responses import JSONResponse
    from starlette.routing import Route

    async def read(request):
        if request.method != "GET":
            return JSONResponse({"detail": "Method Not Allowed"}, status_code=405, headers={"Allow": "GET"})
        peer = request.scope.get("hermes.gateway_socket_peer")
        if (not peer or peer[0] != "127.0.0.1" or request.headers.getlist("host") != [host]
                or "origin" in request.headers or request.query_params
                or "transfer-encoding" in request.headers or request.headers.get("content-length", "0") != "0"):
            return JSONResponse({"detail": "Unauthorized"}, status_code=401)
        if request.url.path == "/api/health":
            info = get_version_info()
            return JSONResponse({"ok": True, "version": info.base_version, "displayVersion": info.display_version,
                                 "commit": info.commit, "auth_required": True})
        refusal = await authenticate_native_http(request)
        if refusal is not None:
            return refusal
        grant = getattr(request.state, "native_http_principal", None)
        if (not grant or grant["purpose"] != "native-http" or grant["scope"] != "profile"
                or grant["profile_id"] != str(home)):
            return JSONResponse({"detail": "Unauthorized"}, status_code=401)
        instance = runner.session_runtime_descriptor["instance_id"]
        if request.url.path == "/api/profiles/active":
            payload = {"active": profile, "current": profile, "instance_id": instance}
        else:
            # The owned gateway has already proved readiness to the ticket gate.
            # Use the enrolled identity without loading the machine dashboard or its stores.
            payload = {"version": get_version_info().base_version, "auth_required": True,
                       "gateway_running": True, "gateway_state": "running",
                       "install_id": installation, "profile": profile, "instance_id": instance}
        return JSONResponse(payload, headers={"Cache-Control": "no-store"})

    return [Route(path, read) for path in ("/api/health", "/api/profiles/active", "/api/status")]


async def serve(home, listener, lifetime, generation, parent_pid, limit_requests, *,
                installation, desktop_profile=None):
    """Run the real local session authority without service or adapter startup."""
    report_startup("loading-gateway")
    from starlette.applications import Starlette
    import uvicorn
    from gateway.config import GatewayConfig
    from gateway.run import GatewayRunner
    from gateway.run_api import GatewayRuntimeAPI
    from gateway.run_runtime import (
        drain_gateway_runtime, initialize_gateway_runtime, settle_gateway_runtime, stop_authority_turns,
    )
    from gateway.runtime_ownership import process_ownership

    report_startup("initializing-authority")
    process_ownership.reserve([home])
    runner = None
    try:
        runner = GatewayRunner(GatewayConfig(multiplex_profiles=False))
        await initialize_gateway_runtime(runner)
        report_startup("authority-ready")
        port = listener.getsockname()[1]
        runner.session_runtime_descriptor["api_origin"] = f"http://127.0.0.1:{port}"
        state = SimpleNamespace(bound_host="127.0.0.1", bound_port=port, auth_required=False,
                                trusted_public_hosts=(), session_authority=runner.session_authority)
        desktop = desktop_profile is not None
        routes = _desktop_routes(runner, f"127.0.0.1:{port}", home, desktop_profile, installation) if desktop else []
        denied = Starlette(routes=routes)
        denied.state.gateway_runner = runner
        application = GatewayRuntimeAPI(denied, runner, SimpleNamespace(state=state))
        server = uvicorn.Server(uvicorn.Config(limit_requests(application), log_config=None, access_log=False,
                                               proxy_headers=False, ws_max_size=262144, lifespan="off",
                                               timeout_graceful_shutdown=3))
        # Use the already-bound parent socket. There is no independent port discovery.
        server.config.load()
        server.lifespan = server.config.lifespan_class(server.config)
        await server.startup(sockets=[listener])
        try:
            if not server.started or server.should_exit:
                raise GatewayRefusal("canonical session listener did not start")
            runner._running = True
            runner.session_runtime_descriptor.update(state="ready", capabilities=sorted(_READINESS))
            control = await _private_control(runner, home, generation, parent_pid, desktop)
            report_startup("listener-ready")
            stop = asyncio.Event()
            loop = asyncio.get_running_loop()
            loop.add_signal_handler(signal.SIGTERM, stop.set)
            # The supervisor never writes to this end. EOF stops this child even
            # if the launcher is killed before its normal signal-and-reap path.
            loop.add_reader(lifetime.fileno(), stop.set)
            try:
                async with control:
                    lifetime.sendall(b"1")
                    await stop.wait()
            finally:
                loop.remove_reader(lifetime.fileno())
        finally:
            # Keep the process deadline armed through executor teardown. A blocked
            # provider thread can otherwise keep asyncio.run() alive after settle.
            signal.signal(signal.SIGALRM, signal.SIG_DFL)
            signal.setitimer(signal.ITIMER_REAL, _SHUTDOWN_SECONDS)
            await drain_gateway_runtime(runner)
            stop_authority_turns(runner.session_authority, in_process=True, reason="gateway shutdown")
            await server.shutdown(sockets=[listener])
            await settle_gateway_runtime(runner, budget=13)
    finally:
        process_ownership.release(home)
