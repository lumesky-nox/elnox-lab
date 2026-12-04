"""Host-independent framing tests for the Windows gateway control pipe."""

import struct
from types import SimpleNamespace

import pytest

import elnox_windows_gateway as gateway


def _pipe(monkeypatch, ticks):
    clock = iter(ticks)
    monkeypatch.setattr(gateway, "time", SimpleNamespace(monotonic=lambda: next(clock)))
    body = b'{"verb":"probe"}'
    incoming = bytearray(struct.pack("<I", len(body)) + body)
    pipe = gateway.ControlPipe.__new__(gateway.ControlPipe)
    pipe.handle = None
    pipe.live = lambda: True

    def peek(handle, buffer, size, read, pending, remaining):
        pending._obj.value = len(incoming)
        return True

    def read(handle, buffer, size, count, overlapped):
        buffer.raw = bytes(incoming[:size])
        del incoming[:size]
        count._obj.value = size
        return True

    pipe._peek = peek
    pipe._read = read
    return pipe


def test_control_pipe_reads_a_complete_frame_before_the_deadline(monkeypatch):
    pipe = _pipe(monkeypatch, [0, 1, 2, 3, 4])
    assert pipe.receive(timeout=5) == {"verb": "probe"}


@pytest.mark.parametrize("ticks", [[0, 1, 2, 5], [0, 1, 2, 3, 5]], ids=["before-body", "during-body"])
def test_control_pipe_rejects_a_frame_that_exceeds_its_deadline(monkeypatch, ticks):
    pipe = _pipe(monkeypatch, ticks)
    with pytest.raises(ValueError, match="control read timed out"):
        pipe.receive(timeout=5)
