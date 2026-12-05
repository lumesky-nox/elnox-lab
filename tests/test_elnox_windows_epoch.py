"""Exercise the one trusted storage offer accepted by the Windows worker."""

from dataclasses import FrozenInstanceError
from struct import Struct

import pytest

from elnox_windows_epoch import EpochOffer, OFFER_SIZE


_WIRE = Struct("!4s32s32s32s5sQQ")
_INSTALLATION = "a" * 32
_GENERATION = "b" * 32
_INSTANCE = "c" * 32
_MAX = (1 << 63) - 1


def _packet(*, magic=b"ELD1", installation=_INSTALLATION.encode(), generation=_GENERATION.encode(),
            instance=_INSTANCE.encode(), profile=b"fenko", epoch=1, recovered=0):
    return _WIRE.pack(magic, installation, generation, instance, profile, epoch, recovered)


def _decode(packet):
    return EpochOffer.decode(packet, installation=_INSTALLATION, generation=_GENERATION)


def test_epoch_offer_carries_the_canonical_epoch_and_recovers_only_for_its_generation():
    offer = EpochOffer(_INSTALLATION, _GENERATION, _INSTANCE, _MAX, _MAX)
    packet = offer.encode()
    assert packet == _packet(epoch=_MAX, recovered=_MAX)
    assert len(packet) == OFFER_SIZE
    assert _decode(packet) == offer
    assert offer.profile == "fenko"
    with pytest.raises(FrozenInstanceError):
        offer.epoch = 1


@pytest.mark.parametrize("packet", [
    _packet()[:-1], _packet() + b"\0", _packet(magic=b"ELD2"), _packet(profile=b"other"),
    _packet(installation=b"d" * 32), _packet(generation=b"d" * 32), _packet(instance=b"C" * 32),
    _packet(instance=b"\xff" * 32), _packet(epoch=0), _packet(epoch=_MAX + 1), _packet(recovered=_MAX + 1),
])
def test_epoch_offer_refuses_bad_or_foreign_frames(packet):
    with pytest.raises(ValueError):
        _decode(packet)
