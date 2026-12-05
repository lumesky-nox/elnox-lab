"""Read native image identity and PE import metadata without loading a module."""

from dataclasses import dataclass
import struct

from .source import DistributionRefusal


@dataclass(frozen=True)
class Image:
    system: str
    arch: str

    @property
    def target(self) -> str:
        return f"{self.system}-{self.arch}"


def pe_header(data: bytes) -> int:
    if len(data) < 64:
        raise DistributionRefusal("truncated PE header")
    offset, = struct.unpack_from("<I", data, 0x3C)
    if offset > len(data) - 24 or data[offset:offset + 4] != b"PE\x00\x00":
        raise DistributionRefusal("malformed PE header")
    return offset


def inspect(data: bytes) -> Image | None:
    fmt = data[:4]
    if fmt == b"\x7fELF":
        if len(data) < 64 or data[4:6] != b"\x02\x01":
            raise DistributionRefusal("expected a little-endian ELF64 image")
        cpu, = struct.unpack_from("<H", data, 18)
        system, targets = "linux", {62: "x64", 183: "arm64"}
    elif fmt == b"\xcf\xfa\xed\xfe":
        if len(data) < 32:
            raise DistributionRefusal("truncated Mach-O header")
        cpu, = struct.unpack_from("<I", data, 4)
        system, targets = "darwin", {0x01000007: "x64", 0x0100000C: "arm64"}
    elif fmt in {b"\xca\xfe\xba\xbe", b"\xca\xfe\xba\xbf", b"\xbe\xba\xfe\xca", b"\xbf\xba\xfe\xca"}:
        raise DistributionRefusal("universal Mach-O is outside the architecture-specific runtime")
    elif data[:2] == b"MZ":
        cpu, = struct.unpack_from("<H", data, pe_header(data) + 4)
        system, targets = "win32", {0x8664: "x64"}
    else:
        return None
    if cpu not in targets:
        raise DistributionRefusal("native image has an unexpected machine architecture")
    return Image(system, targets[cpu])


def pe_imports(data: bytes, *, suffixes: tuple[str, ...] = (".dll",), extra_name_chars: str = "") -> list[str]:
    """Resolve import and delay-import names through the file's section table."""
    header = pe_header(data)
    sections, = struct.unpack_from("<H", data, header + 6)
    optional_size, = struct.unpack_from("<H", data, header + 20)
    optional = header + 24
    section_table = optional + optional_size
    if (not 0 < sections <= 96 or section_table + 40 * sections > len(data)
            or optional_size < 112 or struct.unpack_from("<H", data, optional)[0] != 0x20B):
        raise DistributionRefusal("invalid PE64 optional header or section table")
    count, = struct.unpack_from("<I", data, optional + 108)
    if count > (optional_size - 112) // 8:
        raise DistributionRefusal("invalid PE data-directory count")
    mapping = [struct.unpack_from("<III", data, section_table + i * 40 + 12) for i in range(sections)]

    def locate(rva: int, length: int) -> int:
        for address, size, start in mapping:
            delta = rva - address
            if 0 <= delta <= size - length and start + delta + length <= len(data):
                return start + delta
        raise DistributionRefusal("PE import directory points outside the file")

    names = set()
    for slot, stride, index in ((1, 20, 3), (13, 32, 1)):
        if slot >= count:
            continue
        rva, size = struct.unpack_from("<II", data, optional + 112 + 8 * slot)
        if not rva:
            continue
        # Some toolchains count trailing import strings in the directory size.
        for row in range(min(size // stride, 1024)):
            offset = locate(rva + row * stride, stride)
            words = struct.unpack_from(f"<{stride // 4}I", data, offset)
            if not any(words):
                break
            if slot == 13 and words[0] != 1:
                raise DistributionRefusal("PE delay imports must use relative addresses")
            start = locate(words[index], 1)
            end = data.find(b"\0", start, min(start + 260, len(data)))
            if end <= start:
                raise DistributionRefusal("unterminated PE import name")
            name = data[start:end].decode("ascii").casefold()
            if not name.endswith(suffixes) or not all(char.isalnum() or char in "._-" + extra_name_chars for char in name):
                raise DistributionRefusal("unexpected PE DLL import name")
            names.add(name)
        else:
            raise DistributionRefusal("PE import descriptor table was not terminated")
    return sorted(names)
