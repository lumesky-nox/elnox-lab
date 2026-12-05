"""Read the PE64 symbol tables needed for a diagnostic SQLite ABI comparison."""

import struct

from scripts.elnox_dist.native_binary import pe_header
from scripts.elnox_dist.source import DistributionRefusal


class Image:
    def __init__(self, data: bytes):
        self.data = data
        header = pe_header(data)
        count, = struct.unpack_from("<H", data, header + 6)
        size, = struct.unpack_from("<H", data, header + 20)
        self.optional = header + 24
        table = self.optional + size
        if (not 0 < count <= 96 or table + count * 40 > len(data) or size < 128
                or self.word(self.optional) != 0x20B):
            raise DistributionRefusal("SQLite ABI inspection requires a complete PE64 image")
        self.sections = [struct.unpack_from("<III", data, table + 40 * index + 12) for index in range(count)]

    def offset(self, rva: int, size: int) -> int:
        for base, length, start in self.sections:
            delta = rva - base
            if 0 <= delta <= length - size and start + delta + size <= len(self.data):
                return start + delta
        raise DistributionRefusal("SQLite PE table refers outside the binary")

    def word(self, offset: int) -> int:
        return struct.unpack_from("<H", self.data, offset)[0]

    def directory(self, slot: int) -> tuple[int, int]:
        return struct.unpack_from("<II", self.data, self.optional + 112 + 8 * slot)

    def text(self, rva: int) -> str:
        start = self.offset(rva, 1)
        end = self.data.find(b"\0", start, min(start + 256, len(self.data)))
        if end <= start:
            raise DistributionRefusal("invalid SQLite PE symbol name")
        return self.data[start:end].decode("ascii")


def exports(data: bytes) -> set[str]:
    image = Image(data)
    begin, length = image.directory(0)
    if not begin or length < 40:
        raise DistributionRefusal("SQLite DLL has no export table")
    count, names, funcs, pointers, ordinals = struct.unpack_from("<IIIII", data, image.offset(begin, 40) + 20)
    if not 0 < names <= count <= 4096:
        raise DistributionRefusal("invalid SQLite DLL export counts")
    names_at = image.offset(pointers, names * 4)
    ordinals_at = image.offset(ordinals, names * 2)
    functions_at = image.offset(funcs, count * 4)
    result = set()
    for index in range(names):
        name = image.text(struct.unpack_from("<I", data, names_at + index * 4)[0])
        ordinal = image.word(ordinals_at + index * 2)
        if ordinal >= count:
            raise DistributionRefusal("SQLite export ordinal exceeds its function table")
        target, = struct.unpack_from("<I", data, functions_at + ordinal * 4)
        if not target or begin <= target < begin + length or name in result:
            raise DistributionRefusal("SQLite export is missing, duplicated or forwarded")
        image.offset(target, 1)
        result.add(name)
    return result


def sqlite_imports(data: bytes) -> set[str]:
    image = Image(data)
    start, size = image.directory(1)
    for index in range(min(size // 20, 512)):
        thunk, _, _, name, fallback = struct.unpack_from("<IIIII", data, image.offset(start + index * 20, 20))
        if not name:
            break
        if image.text(name).casefold() == "sqlite3.dll":
            return _imports(image, thunk or fallback)
    raise DistributionRefusal("the verified CPython extension has no ordinary SQLite DLL dependency")


def _imports(image: Image, thunk: int) -> set[str]:
    result = set()
    for index in range(4096):
        value, = struct.unpack_from("<Q", image.data, image.offset(thunk + index * 8, 8))
        if not value and result:
            return result
        if not value or value >> 32:
            raise DistributionRefusal("SQLite extension imports an unnamed or invalid symbol")
        result.add(image.text(value + 2))
    raise DistributionRefusal("SQLite extension import table is not terminated")
