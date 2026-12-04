"""Exercise the portable codec used on the admitted Windows provider channel."""

from io import BytesIO
import struct

import pytest

from elnox_windows_provider import ProviderCancelled, ProviderRefusal, ProviderStream


_GENERATION = "b" * 32


def _frame(kind, data=b"", generation=_GENERATION):
    return struct.pack("!BBH32s", 1, kind, len(data), generation.encode("ascii")) + data


def test_worker_needs_a_bound_and_ordered_completion():
    request = BytesIO()
    stream = ProviderStream(request, BytesIO(_frame(3, b"first") + _frame(3, b" second") + _frame(4)), _GENERATION)
    stream.start(b"owned prompt")
    assert tuple(stream.chunks()) == (b"first", b" second")
    assert request.getvalue() == _frame(1, b"owned prompt")
    with pytest.raises(ProviderRefusal, match="one bounded provider request"):
        stream.start(b"second request")


def test_worker_requires_cancellation_acknowledgement_after_a_chunk():
    request = BytesIO()
    stream = ProviderStream(request, BytesIO(_frame(3, b"first") + _frame(6)), _GENERATION)
    stream.start(b"owned prompt")
    reply = stream.chunks()
    assert next(reply) == b"first"
    stream.cancel()
    with pytest.raises(ProviderCancelled):
        next(reply)
    assert request.getvalue() == _frame(1, b"owned prompt") + _frame(2)


@pytest.mark.parametrize(("response", "error"), [
    (_frame(3, b"stale", "a" * 32), "generation"),
    (_frame(3, b"x" * 129), "size"),
    (_frame(3, b"truncated")[:-1], "complete frame"),
    (_frame(4) + _frame(4), "beyond the terminal"),
    (_frame(5, b"\x02"), "peer timeout"),
    (_frame(6), "invalid provider terminal"),
])
def test_worker_rejects_bad_terminal_or_foreign_data(response, error):
    stream = ProviderStream(BytesIO(), BytesIO(response), _GENERATION)
    stream.start(b"owned prompt")
    with pytest.raises(ProviderRefusal, match=error):
        tuple(stream.chunks())
