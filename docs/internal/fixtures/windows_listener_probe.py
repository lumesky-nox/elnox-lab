"""Admit the exact Winsock listener from the confined worker's private launch pipes."""

from contextlib import closing
import os
from pathlib import Path
import re
import socket
from struct import Struct
import sys
from typing import BinaryIO


_OFFER = Struct("!4s32sIHH")
_ACK = Struct("!4s32sH")
_MAX_SHARE = 1024


class ListenerRefusal(ValueError):
    """The private offer could not be bound to the expected listener."""


def _read_exact(pipe: BinaryIO, size: int) -> bytes:
    data = bytearray()
    while len(data) < size:
        chunk = pipe.read(size - len(data))
        if not chunk:
            raise ListenerRefusal("truncated listener offer")
        data.extend(chunk)
    return bytes(data)


def _read_listener(pipe: BinaryIO, generation: str, worker: int) -> tuple[int, bytes]:
    if not re.fullmatch(r"[a-f0-9]{32}", generation):
        raise ListenerRefusal("invalid local listener generation")
    version, claimed, recipient, port, size = _OFFER.unpack(_read_exact(pipe, _OFFER.size))
    if version != b"ELW1" or claimed != generation.encode("ascii") or not port or not 1 <= size <= _MAX_SHARE:
        raise ListenerRefusal("listener offer version, generation, port or size differs")
    if recipient != worker:
        raise ListenerRefusal("listener offer names a different worker process")
    shared = _read_exact(pipe, size)
    if not any(shared):
        raise ListenerRefusal("empty serialized Winsock descriptor")
    return port, shared


def _require_offer_eof(pipe: BinaryIO) -> None:
    if pipe.read(1):
        raise ListenerRefusal("unexpected data after the single listener offer")


def read_offer(pipe: BinaryIO, generation: str, worker: int) -> tuple[int, bytes]:
    listener = _read_listener(pipe, generation, worker)
    _require_offer_eof(pipe)
    return listener


def import_listener(shared: bytes, port: int) -> socket.socket:
    listener = socket.fromshare(shared)
    try:
        if (listener.family != socket.AF_INET or listener.type != socket.SOCK_STREAM
                or listener.getsockname() != ("127.0.0.1", port) or listener.get_inheritable()
                or not listener.getsockopt(socket.SOL_SOCKET, socket.SO_ACCEPTCONN)
                or not listener.getsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE)):
            raise ListenerRefusal("imported socket differs from the exclusive bound IPv4 listener")
        return listener
    except BaseException:
        listener.close()
        raise


def acknowledge(pipe: BinaryIO, generation: str, port: int, tickets: tuple[str, ...] = (), *, epoch=None) -> None:
    frame = _ACK.pack(b"ELR1" if epoch is None else b"ELR2", generation.encode("ascii"), port)
    if epoch is not None:
        if epoch.generation != generation:
            raise ListenerRefusal("cannot acknowledge a different durable epoch generation")
        frame += epoch.encode()
    if tickets:
        if len(tickets) != 4 or any(not re.fullmatch(r"[a-zA-Z0-9_-]{43}", ticket) for ticket in tickets):
            raise ListenerRefusal("readiness probe minted an unexpected grant set")
        frame += "".join(tickets).encode("ascii")
    if pipe.write(frame) != len(frame):
        raise ListenerRefusal("listener acknowledgement did not reach the supervisor")
    pipe.flush()


def _reject_ambient_runtime_access(event, args):
    if event in {"sqlite3.connect", "subprocess.Popen", "os.system", "socket.connect", "socket.bind", "socket.getaddrinfo"}:
        raise AssertionError(f"profile runtime attempted forbidden {event}")
    if event == "open" and isinstance(args[0], (str, bytes)):
        if Path(os.fsdecode(args[0])).name in {".env", ".op.env", "config.yaml", "gateway.json"}:
            raise AssertionError("profile runtime attempted ambient configuration")


def verify(request: BinaryIO, reply: BinaryIO, generation: str, record, *, mode="listener", installation="", storage=None) -> None:
    epoch = None
    if mode == "epoch":
        from elnox_windows_epoch import OFFER_SIZE, EpochOffer

        port, shared = _read_listener(reply, generation, os.getpid())
        epoch = EpochOffer.decode(_read_exact(reply, OFFER_SIZE), installation=installation, generation=generation)
        _require_offer_eof(reply)
        from agent.safe_worker_policy import _bind_gateway_profile_startup

        sys.addaudithook(_reject_ambient_runtime_access)
        _bind_gateway_profile_startup(epoch.profile, {"gateway": {"multiplex_profiles": False}})
        record("trusted durable Fenko epoch offer verified")
    else:
        port, shared = read_offer(reply, generation, os.getpid())
    with import_listener(shared, port) as listener:
        if mode in {"asgi", "epoch"}:
            import windows_asgi_probe

            windows_asgi_probe.verify(listener, lambda tickets: acknowledge(request, generation, port, tickets, epoch=epoch),
                                      generation, installation, record, epoch=epoch, storage=storage)
            return
        if mode == "iocp":
            import windows_iocp_probe

            windows_iocp_probe.verify(listener, lambda: acknowledge(request, generation, port), record)
            return
        listener.settimeout(5)
        acknowledge(request, generation, port)
        record(f"CPython imported the supervisor's exclusive listener port={port}")
        accepted, peer = listener.accept()
        with closing(accepted):
            accepted.settimeout(2)
            if peer[0] != "127.0.0.1" or accepted.recv(1) != b"Q":
                raise ListenerRefusal("unexpected client or marker on the disposable listener")
            accepted.sendall(b"A")
        record("CPython accepted and replied on the imported listener")
