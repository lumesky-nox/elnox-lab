"""Portable coverage for the bounded private Winsock offer framing."""

from io import BytesIO
from pathlib import Path
import runpy
import struct

import pytest


_FIXTURE = Path(__file__).resolve().parents[1] / "docs/internal/fixtures/windows_listener_probe.py"
_PROTOCOL = runpy.run_path(str(_FIXTURE))
_GENERATION = "a" * 32
_HEADER = struct.pack("!4s32sHH", b"ELW1", _GENERATION.encode(), 5555, 4)


def test_listener_offer_has_one_bounded_payload():
    assert _PROTOCOL["read_offer"](BytesIO(_HEADER + b"data"), _GENERATION) == (5555, b"data")


@pytest.mark.parametrize(("offer", "generation", "error"), [
    (_HEADER + b"dat", _GENERATION, "truncated"),
    (_HEADER + b"data" + _HEADER, _GENERATION, "after the single listener offer"),
    (_HEADER + b"data", "b" * 32, "generation"),
    (struct.pack("!4s32sHH", b"ELW1", _GENERATION.encode(), 5555, 1025), _GENERATION, "size"),
])
def test_listener_rejects_incomplete_replayed_or_foreign_offer(offer, generation, error):
    with pytest.raises(_PROTOCOL["ListenerRefusal"], match=error):
        _PROTOCOL["read_offer"](BytesIO(offer), generation)
