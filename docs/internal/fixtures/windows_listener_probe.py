"""Admit the exact Winsock listener from the confined worker's private launch pipes."""

from contextlib import closing
import re
import socket
from struct import Struct
from typing import BinaryIO


_OFFER = Struct("!4s32sHH")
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


def read_offer(pipe: BinaryIO, generation: str) -> tuple[int, bytes]:
    if not re.fullmatch(r"[a-f0-9]{32}", generation):
        raise ListenerRefusal("invalid local listener generation")
    version, claimed, port, size = _OFFER.unpack(_read_exact(pipe, _OFFER.size))
    if version != b"ELW1" or claimed != generation.encode("ascii") or not port or not 1 <= size <= _MAX_SHARE:
        raise ListenerRefusal("listener offer version, generation, port or size differs")
    shared = _read_exact(pipe, size)
    if pipe.read(1):
        raise ListenerRefusal("unexpected data after the single listener offer")
    return port, shared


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


def acknowledge(pipe: BinaryIO, generation: str, port: int) -> None:
    frame = _ACK.pack(b"ELR1", generation.encode("ascii"), port)
    if pipe.write(frame) != len(frame):
        raise ListenerRefusal("listener acknowledgement did not reach the supervisor")
    pipe.flush()


def verify(request: BinaryIO, reply: BinaryIO, generation: str, record, *, asynchronous=False) -> None:
    port, shared = read_offer(reply, generation)
    with import_listener(shared, port) as listener:
        if asynchronous:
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
