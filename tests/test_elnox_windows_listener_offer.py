"""Portable coverage for the bounded private Winsock offer framing."""

from io import BytesIO
from pathlib import Path
import runpy
import struct

import pytest

from elnox_windows_epoch import EpochOffer


_FIXTURE = Path(__file__).resolve().parents[1] / "docs/internal/fixtures/windows_listener_probe.py"
_PROTOCOL = runpy.run_path(str(_FIXTURE))
_GENERATION = "a" * 32
_HEADER = struct.pack("!4s32sIHH", b"ELW1", _GENERATION.encode(), 42, 5555, 4)


def test_listener_offer_has_one_bounded_payload():
    assert _PROTOCOL["read_offer"](BytesIO(_HEADER + b"data"), _GENERATION, 42) == (5555, b"data")


def test_listener_acknowledges_exact_durable_epoch_before_grants():
    epoch = EpochOffer("b" * 32, _GENERATION, "c" * 32, 9, 1)
    channel = BytesIO()
    grants = tuple(character * 43 for character in "abcd")
    _PROTOCOL["acknowledge"](channel, _GENERATION, 5555, grants, epoch=epoch)
    expected = struct.pack("!4s32sH", b"ELR2", _GENERATION.encode(), 5555) + epoch.encode()
    assert channel.getvalue() == expected + "".join(grants).encode()

    channel = BytesIO()
    with pytest.raises(_PROTOCOL["ListenerRefusal"], match="different durable epoch generation"):
        _PROTOCOL["acknowledge"](channel, "d" * 32, 5555, grants, epoch=epoch)
    assert channel.getvalue() == b""


@pytest.mark.parametrize(("offer", "generation", "error"), [
    (_HEADER + b"dat", _GENERATION, "truncated"),
    (_HEADER + b"data" + _HEADER, _GENERATION, "after the single listener offer"),
    (_HEADER + b"data", "b" * 32, "generation"),
    (struct.pack("!4s32sIHH", b"ELW1", _GENERATION.encode(), 42, 5555, 1025), _GENERATION, "size"),
    (struct.pack("!4s32sIHH", b"ELW1", _GENERATION.encode(), 12, 5555, 4) + b"data", _GENERATION, "worker process"),
    (_HEADER + b"\0" * 4, _GENERATION, "empty serialized"),
])
def test_listener_rejects_incomplete_replayed_or_foreign_offer(offer, generation, error):
    with pytest.raises(_PROTOCOL["ListenerRefusal"], match=error):
        _PROTOCOL["read_offer"](BytesIO(offer), generation, 42)
