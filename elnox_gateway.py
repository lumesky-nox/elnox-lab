"""Receipt-bound supervision of the disposable canonical Linux gateway."""

import asyncio
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import secrets
import select
import signal
import socket
import stat
import struct
import subprocess
import sys
import tempfile
from types import SimpleNamespace


PROTOCOL = "hermes-gateway-v1"
_SOCKET = "gateway.sock"
_READINESS = frozenset({"session-authority-v1", "durable-admission-v1", "event-replay-v1"})


class GatewayRefusal(ValueError):
    """The launch could not prove the canonical gateway's ownership."""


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
        if not readable or os.read(ready, 1) != b"1":
            raise GatewayRefusal("owned gateway did not publish its rendezvous")
        self._identify()

    def grant(self):
        self._identify()
        instance, _ = self.identity
        grant = self._request("session-ticket", profile_id=str(self.home), instance_id=instance,
                              purpose="interactive", scope="profile", restart_wait="refuse")
        ticket = grant.get("ticket")
        if (grant.get("instance_id") != instance or grant.get("profile_id") != str(self.home)
                or grant.get("runtime_protocol") != 1 or not isinstance(ticket, str)
                or not re.fullmatch("[A-Za-z0-9_-]{43}", ticket) or self.process.poll() is not None):
            raise GatewayRefusal("gateway returned a foreign or invalid attach ticket")
        return {"url": self.origin.replace("http:", "ws:", 1) + "/api/ws",
                "protocols": [PROTOCOL, f"hermes-gateway-ticket.{ticket}"],
                "profile_id": str(self.home), "instance_id": instance}


@contextmanager
def launch(code, surface, profile, home, home_fd):
    generation = secrets.token_hex(16)
    receive, publish = socket.socketpair()
    with (socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener,
          tempfile.TemporaryFile(dir=home.parent) as log, receive, publish):
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        origin = f"http://127.0.0.1:{listener.getsockname()[1]}"
        fd = listener.fileno()
        publish_fd = publish.fileno()
        command = [sys.executable, "-I", "-S", "-B", str(code / "elnox_bootstrap.py"), surface,
                   "--profile", profile, "--owned-gateway", str(home_fd), str(fd), str(publish_fd), generation]
        process = subprocess.Popen(command, cwd=home, env={}, stdin=subprocess.DEVNULL, stdout=log,
                                   stderr=subprocess.STDOUT, pass_fds=(home_fd, fd, publish_fd), start_new_session=True)
        publish.close()
        with process:
            gateway = OwnedGateway(process, home, home_fd, origin, generation)
            try:
                gateway.wait_ready(receive.fileno())
                yield gateway
            except GatewayRefusal as exc:
                if process.poll() is not None:
                    log.seek(0, os.SEEK_END)
                    log.seek(max(0, log.tell() - 8192))
                    detail = log.read().decode("utf-8", errors="replace").strip()
                    if detail:
                        raise GatewayRefusal(f"{exc}\n{detail}") from exc
                raise
            finally:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait(timeout=5)


def child_home(home_fd, runtime_root, generation):
    if not re.fullmatch("[0-9a-f]{32}", generation):
        raise GatewayRefusal("invalid gateway launch generation")
    node = os.fstat(home_fd)
    home = Path(f"/proc/self/fd/{home_fd}").resolve(strict=True)
    named = home.lstat()
    if (home.parent != runtime_root or not home.name.startswith("elnox-session-")
            or not stat.S_ISDIR(node.st_mode) or node.st_uid != os.getuid() or node.st_mode & 0o077
            or (node.st_dev, node.st_ino) != (named.st_dev, named.st_ino)):
        raise GatewayRefusal("gateway scratch directory is outside the admitted runtime")
    if any(home.iterdir()):
        raise GatewayRefusal("gateway scratch directory is not a fresh generation")
    return home


async def _private_control(runner, home, generation, parent_pid):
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
            if payload["verb"] == "session-ticket" and (
                runner.session_runtime_descriptor["state"] != "ready" or payload.get("params") != {
                    "profile_id": str(home), "instance_id": runner.session_ticket_store.instance_id,
                    "purpose": "interactive", "scope": "profile", "restart_wait": "refuse",
                }
            ):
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


async def serve(home, listener, lifetime, generation, parent_pid, limit_requests):
    """Run the real local session authority without service or adapter startup."""
    from starlette.applications import Starlette
    import uvicorn
    from gateway.config import GatewayConfig
    from gateway.run import GatewayRunner
    from gateway.run_api import GatewayRuntimeAPI
    from gateway.run_runtime import initialize_gateway_runtime, drain_gateway_runtime, settle_gateway_runtime
    from gateway.runtime_ownership import process_ownership

    process_ownership.reserve([home])
    runner = None
    try:
        runner = GatewayRunner(GatewayConfig(multiplex_profiles=False))
        await initialize_gateway_runtime(runner)
        port = listener.getsockname()[1]
        runner.session_runtime_descriptor["api_origin"] = f"http://127.0.0.1:{port}"
        state = SimpleNamespace(bound_host="127.0.0.1", bound_port=port, auth_required=False,
                                trusted_public_hosts=(), session_authority=runner.session_authority)
        denied = Starlette()
        application = GatewayRuntimeAPI(denied, runner, SimpleNamespace(state=state))
        server = uvicorn.Server(uvicorn.Config(limit_requests(application), log_config=None, access_log=False,
                                               ws_max_size=262144, lifespan="off", timeout_graceful_shutdown=3))
        # Use the already-bound parent socket. There is no independent port discovery.
        server.config.load()
        server.lifespan = server.config.lifespan_class(server.config)
        await server.startup(sockets=[listener])
        try:
            if not server.started or server.should_exit:
                raise GatewayRefusal("canonical session listener did not start")
            runner._running = True
            runner.session_runtime_descriptor.update(state="ready", capabilities=sorted(_READINESS))
            control = await _private_control(runner, home, generation, parent_pid)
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
            await drain_gateway_runtime(runner)
            await server.shutdown(sockets=[listener])
            await settle_gateway_runtime(runner, budget=5)
    finally:
        process_ownership.release(home)
