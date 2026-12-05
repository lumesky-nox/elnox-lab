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
    PENDING = 6
    DISCARD = 7
    CANCEL = 8
    LIST = 9
    END_IDLE = 10
    TURN = 11
    START_TURN = 12
    TURN_EVENTS = 13
    INTERRUPT_TURN = 14
    SESSION_REPLAY = 15
    SESSION_SNAPSHOT = 16


class Refusal(IntEnum):
    BINDING = 1
    ORDER = 2
    OPERATION = 3
    INPUT = 4
    MISSING = 5
    LIMIT = 6
    SUPERSEDED = 7
    AUTHORITY = 8
    STALE_CLAIM = 9


class SessionPipeError(ValueError):
    """The private Windows session channel could not be used."""


class SessionPipeRefused(SessionPipeError):
    def __init__(self, code):
        self.code = code
        super().__init__(f"trusted Windows session request refused ({code.name})")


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
        self.text_session = None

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
            if raw:
                raise SessionPipeError("invalid Windows session refusal")
            refusal = Refusal(code)
            if refusal not in {Refusal.BINDING, Refusal.ORDER, Refusal.SUPERSEDED}:
                self._failed = False
            raise SessionPipeRefused(refusal)
        result = json.loads(raw)
        if not isinstance(result, dict):
            raise SessionPipeError("invalid Windows session reply")
        self._failed = False
        return result

    def recovery(self):
        result = self._request(Operation.RECOVERY)
        self.text_session = result.get("text_session")
        return result

    def create(self):
        return self._request(Operation.CREATE)

    def resume(self, session_id):
        return self._request(Operation.RESUME, session_id.encode("ascii"))

    def recovered(self):
        return self._request(Operation.RECOVERED)

    def resolve(self, session_id):
        return self._request(Operation.RESOLVE, session_id.encode("ascii"))

    def pending(self, session_id):
        return self._request(Operation.PENDING, session_id.encode("ascii"))

    def discard(self, session_id, admission_id, generation):
        return self._request(Operation.DISCARD, b"\0".join((session_id.encode("ascii"), admission_id.encode("ascii"),
                                                           str(generation).encode("ascii"))))

    def cancel(self, session_id, admission_id):
        return self._request(Operation.CANCEL, b"\0".join((session_id.encode("ascii"), admission_id.encode("ascii"))))

    def list_sessions(self):
        return self._request(Operation.LIST)

    def end_idle(self, session_id):
        return self._request(Operation.END_IDLE, session_id.encode("ascii"))

    def turn(self, request_id, text):
        return self._request(Operation.TURN, request_id.encode("ascii") + b"\0" + text.encode("utf-8"))

    def start_turn(self, request_id, text):
        return self._request(Operation.START_TURN, request_id.encode("ascii") + b"\0" + text.encode("utf-8"))

    def turn_events(self, admission_id, generation, after):
        return self._request(Operation.TURN_EVENTS, f"{admission_id}\0{generation}\0{after}".encode("ascii"))

    def interrupt_turn(self, admission_id, generation):
        return self._request(Operation.INTERRUPT_TURN, f"{admission_id}\0{generation}".encode("ascii"))

    def session_replay(self, epoch, sequence):
        return self._request(Operation.SESSION_REPLAY, f"{epoch or ''}\0{sequence}".encode("ascii"))

    def session_snapshot(self, session_id):
        return self._request(Operation.SESSION_SNAPSHOT, session_id.encode("ascii"))
