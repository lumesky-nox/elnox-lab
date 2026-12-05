"""One provider request over an admitted Windows worker's inherited pipes."""

from enum import IntEnum
import re
from struct import Struct
from typing import BinaryIO


_HEADER = Struct("!BBH32s")
_VERSION = 1
_MAX_BODY = 128
_MAX_CHUNKS = 16
_MAX_STREAM = 512
PROVIDER_REQUEST_LIMIT = _MAX_BODY


class ProviderRefusal(ValueError):
    """The broker reply was incomplete, invalid or outside its admitted request."""


class ProviderCancelled(ProviderRefusal):
    """The broker confirmed that it closed the active provider channel."""


class ProviderFailed(ProviderRefusal):
    """The broker returned a complete and correctly framed failure."""


class _Frame(IntEnum):
    BEGIN = 1
    CANCEL = 2
    CHUNK = 3
    END = 4
    ERROR = 5
    CANCELLED = 6


class _Failure(IntEnum):
    PEER_CLOSED = 1
    PEER_TIMEOUT = 2
    RESPONSE_LIMIT = 3
    BAD_FRAME = 4
    BAD_PROVIDER_PROOF = 5
    PROVIDER_UNAVAILABLE = 6


def _read_exact(reader: BinaryIO, size: int) -> bytes:
    result = bytearray()
    while len(result) < size:
        chunk = reader.read(size - len(result))
        if not chunk:
            raise ProviderRefusal("provider pipe closed before the complete frame")
        result.extend(chunk)
    return bytes(result)


class ProviderStream:
    """Speak only the provider protocol on the already authenticated inherited pipes.

    The supervisor owns the endpoint, provider authentication, cancellation and
    deadlines. This client has one reader and one request, with no endpoint or
    credential fields. Its caller owns and closes both underlying handles.
    """

    def __init__(self, writer: BinaryIO, reader: BinaryIO, generation: str):
        if not re.fullmatch(r"[0-9a-f]{32}", generation):
            raise ProviderRefusal("invalid provider generation")
        self._writer = writer
        self._reader = reader
        self._generation = generation.encode("ascii")
        self._started = False
        self._reading = False
        self._cancelled = False
        self._settled = False

    def _send(self, kind: _Frame, body: bytes = b"") -> None:
        frame = _HEADER.pack(_VERSION, kind, len(body), self._generation) + body
        remaining = memoryview(frame)
        while remaining:
            sent = self._writer.write(remaining)
            if not sent:
                raise ProviderRefusal("provider request pipe stopped accepting bytes")
            remaining = remaining[sent:]
        self._writer.flush()

    def start(self, payload: bytes) -> None:
        if self._started or not isinstance(payload, bytes) or not 1 <= len(payload) <= _MAX_BODY:
            raise ProviderRefusal("expected one bounded provider request per generation")
        self._started = True
        self._send(_Frame.BEGIN, payload)

    def cancel(self) -> None:
        if not self._started or self._settled or self._cancelled:
            raise ProviderRefusal("provider request is not cancellable")
        self._cancelled = True
        self._send(_Frame.CANCEL)

    def chunks(self):
        if not self._started or self._reading:
            raise ProviderRefusal("provider reply requires one active reader")
        self._reading = True
        total = chunks = 0
        try:
            while True:
                version, kind, size, generation = _HEADER.unpack(_read_exact(self._reader, _HEADER.size))
                if version != _VERSION or generation != self._generation or size > _MAX_BODY:
                    raise ProviderRefusal("invalid provider frame version, generation or size")
                data = _read_exact(self._reader, size)
                if kind != _Frame.CHUNK:
                    self._finish(kind, data)
                    return
                total += size
                chunks += 1
                if not size or chunks > _MAX_CHUNKS or total > _MAX_STREAM:
                    raise ProviderRefusal("provider exceeded its admitted stream size")
                yield data
        finally:
            self._settled = True

    def _finish(self, kind: int, data: bytes) -> None:
        if self._reader.read(1):
            raise ProviderRefusal("provider sent data beyond the terminal frame")
        if kind == _Frame.END and not data and not self._cancelled:
            return
        if kind == _Frame.CANCELLED and not data and self._cancelled:
            raise ProviderCancelled("provider stream cancelled")
        if kind == _Frame.ERROR and len(data) == 1:
            try:
                reason = _Failure(data[0])
            except ValueError as exc:
                raise ProviderRefusal("unknown provider error") from exc
            raise ProviderFailed(reason.name.casefold().replace("_", " "))
        raise ProviderRefusal("invalid provider terminal frame")
