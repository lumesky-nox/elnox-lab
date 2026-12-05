"""Bounded, single-client session frames on inherited Windows pipes."""

from enum import IntEnum
import json
from struct import Struct

from elnox_windows_epoch import OFFER_SIZE, EpochOffer


HEADER = Struct("!4sIBI")
REQUEST = b"ELS1"
RESPONSE = b"ELT1"
REQUEST_LIMIT = 128
RESPONSE_LIMIT = 256 * 1024
COMMAND_LIMIT = 64


class Operation(IntEnum):
    RECOVERY = 1
    CREATE = 2
    RESUME = 3
    RECOVERED = 4
    RESOLVE = 5


class Refusal(IntEnum):
    BINDING = 1
    ORDER = 2
    OPERATION = 3
    INPUT = 4
    MISSING = 5
    LIMIT = 6
    SUPERSEDED = 7
    AUTHORITY = 8


class SessionPipeError(ValueError):
    """The private Windows session channel could not be used."""


def _read_exact(pipe, size):
    data = bytearray()
    while len(data) < size:
        part = pipe.read(size - len(data))
        if not part:
            raise SessionPipeError("short Windows session frame")
        data.extend(part)
    return bytes(data)


def receive(pipe, magic, limit):
    first = pipe.read(1)
    if not first:
        return None
    version, sequence, tag, size = HEADER.unpack(first + _read_exact(pipe, HEADER.size - 1))
    if version != magic or not 1 <= sequence <= 2**32 - 1 or size > limit:
        raise SessionPipeError("invalid or oversized Windows session frame")
    binding = _read_exact(pipe, OFFER_SIZE)
    return sequence, tag, binding, _read_exact(pipe, size)


def send(pipe, magic, sequence, tag, binding, body=b""):
    pending = memoryview(HEADER.pack(magic, sequence, tag, len(body)) + binding + body)
    while pending:
        written = pipe.write(pending)
        if not written:
            raise SessionPipeError("Windows session pipe refused a frame")
        pending = pending[written:]
    pipe.flush()


class TrustedSessions:
    """The confined runner's private session repository, usable by one thread."""

    def __init__(self, reader, writer, epoch: EpochOffer):
        self.epoch = epoch
        self._binding = epoch.encode()
        self._reader = reader
        self._writer = writer
        self._sequence = 0
        self._failed = False

    def _request(self, operation, body=b""):
        if self._failed or self._sequence >= COMMAND_LIMIT or len(body) > REQUEST_LIMIT:
            raise SessionPipeError("Windows session channel is unavailable")
        self._sequence += 1
        self._failed = True  # Never reuse a client after a partial write or a mismatched reply.
        send(self._writer, REQUEST, self._sequence, operation, self._binding, body)
        frame = receive(self._reader, RESPONSE, RESPONSE_LIMIT)
        if frame is None or frame[0] != self._sequence or frame[2] != self._binding:
            raise SessionPipeError("Windows session reply does not match its request")
        _, code, _, raw = frame
        if code:
            raise SessionPipeError(f"trusted Windows session request refused ({code})")
        result = json.loads(raw)
        if not isinstance(result, dict):
            raise SessionPipeError("invalid Windows session reply")
        self._failed = False
        return result

    def recovery(self):
        return self._request(Operation.RECOVERY)

    def create(self):
        return self._request(Operation.CREATE)

    def resume(self, session_id):
        return self._request(Operation.RESUME, session_id.encode("ascii"))

    def recovered(self):
        return self._request(Operation.RECOVERED)

    def resolve(self, session_id):
        return self._request(Operation.RESOLVE, session_id.encode("ascii"))
