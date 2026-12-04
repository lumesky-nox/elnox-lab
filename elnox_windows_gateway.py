"""Windows named-pipe and listener custody for a receipt-admitted gateway child."""

from base64 import b64decode, b64encode
from contextlib import contextmanager
import ctypes as c
from ctypes import wintypes as w
import json
import os
import re
import socket
import struct
import subprocess
import sys
import time


_MAX_FRAME = 65536
_INVALID_HANDLE = c.c_void_p(-1).value
_PIPE_PREFIX = r"\\.\pipe\elnox-window-"


def _bind(kernel, name, result, *arguments):
    function = getattr(kernel, name)
    function.argtypes = arguments
    function.restype = result
    return function


def _check(result):
    if not result:
        raise c.WinError(c.get_last_error())


class ControlPipe:
    """One bounded frame at a time on an already checked local pipe."""

    def __init__(self, kernel, handle, live):
        self.handle = handle
        self.live = live
        count = c.POINTER(w.DWORD)
        self._peek = _bind(kernel, "PeekNamedPipe", w.BOOL, w.HANDLE, c.c_void_p, w.DWORD, count, count, count)
        self._read = _bind(kernel, "ReadFile", w.BOOL, w.HANDLE, c.c_void_p, w.DWORD, count, c.c_void_p)
        self._write = _bind(kernel, "WriteFile", w.BOOL, w.HANDLE, c.c_void_p, w.DWORD, count, c.c_void_p)

    def _read_exact(self, size, deadline):
        parts = bytearray()
        pending = w.DWORD()
        while len(parts) < size:
            self._check_peer()
            if time.monotonic() >= deadline:
                raise ValueError("Windows gateway control read timed out")
            _check(self._peek(self.handle, None, 0, None, c.byref(pending), None))
            if pending.value:
                chunk = c.create_string_buffer(min(pending.value, size - len(parts)))
                count = w.DWORD()
                _check(self._read(self.handle, chunk, len(chunk), c.byref(count), None))
                if not count.value:
                    raise ValueError("Windows gateway pipe closed during a frame")
                parts.extend(chunk.raw[:count.value])
            else:
                time.sleep(0.01)
        if time.monotonic() >= deadline:
            raise ValueError("Windows gateway control read timed out")
        return parts

    def _check_peer(self):
        if not self.live():
            raise ValueError("Windows gateway control peer exited")

    def receive(self, timeout=5):
        deadline = time.monotonic() + timeout
        size, = struct.unpack("<I", self._read_exact(4, deadline))
        if not 0 < size <= _MAX_FRAME:
            raise ValueError("invalid Windows gateway control frame size")
        message = json.loads(self._read_exact(size, deadline))
        if not isinstance(message, dict):
            raise ValueError("invalid Windows gateway control message")
        return message

    def send(self, message):
        self._check_peer()
        body = json.dumps(message, allow_nan=False).encode("utf-8")
        if not 0 < len(body) <= _MAX_FRAME:
            raise ValueError("invalid Windows gateway control frame size")
        frame = struct.pack("<I", len(body)) + body
        count = w.DWORD()
        _check(self._write(self.handle, frame, len(frame), c.byref(count), None))
        if count.value != len(frame):
            raise ValueError("Windows gateway control frame was truncated")


@contextmanager
def _connect_supervisor(name):
    if not re.fullmatch(r"[a-f0-9]{32}", name):
        raise ValueError("invalid Windows gateway control name")
    kernel = c.WinDLL("kernel32", use_last_error=True)
    close = _bind(kernel, "CloseHandle", w.BOOL, w.HANDLE)
    open_process = _bind(kernel, "OpenProcess", w.HANDLE, w.DWORD, w.BOOL, w.DWORD)
    wait = _bind(kernel, "WaitForSingleObject", w.DWORD, w.HANDLE, w.DWORD)
    create = _bind(kernel, "CreateFileW", w.HANDLE, w.LPCWSTR, w.DWORD, w.DWORD,
                   c.c_void_p, w.DWORD, w.DWORD, w.HANDLE)
    server_pid = _bind(kernel, "GetNamedPipeServerProcessId", w.BOOL, w.HANDLE, c.POINTER(w.DWORD))
    set_state = _bind(kernel, "SetNamedPipeHandleState", w.BOOL, w.HANDLE, c.POINTER(w.DWORD),
                      c.c_void_p, c.c_void_p)
    parent = os.getppid()
    process = open_process(0x100000, False, parent)  # SYNCHRONIZE
    _check(process)
    try:
        if wait(process, 0) != 258:  # WAIT_TIMEOUT
            raise ValueError("Windows gateway supervisor is no longer running")
        # Request identification-only QoS. The named-pipe server cannot use the
        # client's token to act on the client's behalf.
        handle = create(_PIPE_PREFIX + name, 0xC0000000, 0, None, 3, 0x110000, None)
        _check(handle not in {None, _INVALID_HANDLE})
        try:
            pid, mode = w.DWORD(), w.DWORD(1)  # PIPE_NOWAIT
            _check(server_pid(handle, c.byref(pid)))
            if pid.value != parent or os.getppid() != parent or wait(process, 0) != 258:
                raise ValueError("Windows gateway pipe has a foreign supervisor")
            _check(set_state(handle, c.byref(mode), None, None))
            yield ControlPipe(kernel, handle, lambda: wait(process, 0) == 258)
        finally:
            close(handle)
    finally:
        close(process)


def _identity(context):
    return {"installation_id": context["identity"]["installation_id"], "profile": context["profile"]}


def _receive_listener(control, context):
    handoff = control.receive()
    generation = handoff.get("generation", "")
    if handoff.get("owner") != _identity(context) or not re.fullmatch(r"[a-f0-9]{32}", generation):
        raise ValueError("Windows gateway handoff differs from its installation or generation")
    listener = socket.fromshare(b64decode(handoff["listener"], validate=True))
    try:
        if (listener.family != socket.AF_INET or listener.getsockname() != ("127.0.0.1", handoff.get("port"))
                or not listener.getsockopt(socket.SOL_SOCKET, socket.SO_ACCEPTCONN)):
            raise ValueError("Windows gateway did not receive the bound loopback listener")
    except BaseException:
        listener.close()
        raise
    return listener, generation


def probe_child(context, name):
    """Exercise the native boundary before any gateway or provider imports."""
    with _connect_supervisor(name) as control:
        listener, generation = _receive_listener(control, context)
        with listener:
            control.send({"generation": generation, "port": listener.getsockname()[1]})
            if control.receive(timeout=15) != {"verb": "probe", "generation": generation}:
                raise ValueError("unexpected Windows gateway probe command")
            listener.settimeout(5)
            connection, _ = listener.accept()
            with connection:
                connection.sendall(b"elnox-owned-listener")
    return 0


def _transfer_listener(control, listener, child, context, generation):
    port = listener.getsockname()[1]
    control.send({"owner": _identity(context), "generation": generation, "port": port,
                  "listener": b64encode(listener.share(child.pid)).decode("ascii")})
    if control.receive() != {"generation": generation, "port": port}:
        raise ValueError("Windows gateway acknowledged a stale launch generation")
    return port


def _probe_exchange(control, generation, port):
    control.send({"verb": "probe", "generation": generation})
    with socket.create_connection(("127.0.0.1", port), timeout=5) as client, client.makefile("rb") as stream:
        if stream.read(20) != b"elnox-owned-listener":
            raise ValueError("Windows child did not serve the transferred listener")


def probe_supervisor(code, context, desktop, *, hold=False):
    """Exercise process custody and socket transfer under the checked desktop lease."""
    from uuid import uuid4

    generation = uuid4().hex
    desktop._contain_launcher()
    with (socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener,
          desktop._handoff_pipe(context["identity"]["principal"], duplex=True) as (kernel, pipe, name)):
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        env = {key: os.environ[key] for key in ("SYSTEMROOT", "WINDIR") if key in os.environ}
        argv = [sys.executable, "-I", "-S", "-B", code / "elnox_bootstrap.py", "gateway",
                "--windows-gateway-transport-child", name]
        with subprocess.Popen(argv, env=env, cwd=code, stdin=subprocess.DEVNULL) as child:
            try:
                desktop._connected_client(kernel, pipe, child)
                control = ControlPipe(kernel, pipe, lambda: child.poll() is None)
                port = _transfer_listener(control, listener, child, context, generation)
                if hold:
                    print(json.dumps({"pid": child.pid, "port": port}), flush=True)
                    # The native fixture terminates this supervisor while the verified
                    # child is waiting on the control pipe and owns the shared listener.
                    sys.stdin.buffer.read(1)
                    return 0
                _probe_exchange(control, generation, port)
                if child.wait(timeout=5):
                    raise ValueError("Windows gateway transport probe did not shut down cleanly")
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=5)
    print(json.dumps({**_identity(context), "transport": "verified"}))
    return 0
