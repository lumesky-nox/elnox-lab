"""The one startup offer from the trusted Windows storage process."""

from dataclasses import dataclass
import re
from struct import Struct
from typing import ClassVar


_OFFER = Struct("!4s32s32s32s5sQQ")
OFFER_SIZE = _OFFER.size
_MAGIC = b"ELD1"
_MAX_SQLITE_INTEGER = (1 << 63) - 1
_IDENTITY = re.compile(r"[0-9a-f]{32}")


def validate_offer_identity(value: str) -> None:
    """Validate an installation, generation or instance before starting work."""
    if not isinstance(value, str) or not _IDENTITY.fullmatch(value):
        raise ValueError("invalid Windows epoch offer identity")


@dataclass(frozen=True)
class EpochOffer:
    installation: str
    generation: str
    instance: str
    epoch: int
    recovered: int
    profile: ClassVar[str] = "fenko"

    def __post_init__(self) -> None:
        for identity in (self.installation, self.generation, self.instance):
            validate_offer_identity(identity)
        if type(self.epoch) is not int or not 1 <= self.epoch <= _MAX_SQLITE_INTEGER:
            raise ValueError("invalid Windows durable authority epoch")
        if type(self.recovered) is not int or not 0 <= self.recovered <= _MAX_SQLITE_INTEGER:
            raise ValueError("invalid Windows recovered admission count")

    def encode(self) -> bytes:
        return _OFFER.pack(_MAGIC, self.installation.encode("ascii"), self.generation.encode("ascii"),
                           self.instance.encode("ascii"), self.profile.encode("ascii"), self.epoch, self.recovered)

    @classmethod
    def decode(cls, data: bytes, *, installation: str, generation: str) -> "EpochOffer":
        if len(data) != OFFER_SIZE:
            raise ValueError("invalid Windows epoch offer length")
        magic, offered_installation, offered_generation, instance, profile, epoch, recovered = _OFFER.unpack(data)
        if magic != _MAGIC or profile != cls.profile.encode("ascii"):
            raise ValueError("invalid Windows epoch offer version or profile")
        validate_offer_identity(installation)
        validate_offer_identity(generation)
        if offered_installation != installation.encode("ascii") or offered_generation != generation.encode("ascii"):
            raise ValueError("Windows epoch offer does not match the installation and generation")
        return cls(installation, generation, instance.decode("ascii"), epoch, recovered)
