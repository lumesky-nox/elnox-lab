"""Read Mach-O dylib and loader search commands from the verified image bytes."""

import struct

from scripts.elnox_dist.source import DistributionRefusal


_LOAD = {0xC, 0x80000018, 0x8000001F, 0x20, 0x80000023}
_RPATH = 0x8000001C
_TOKENS = ("@rpath/", "@loader_path/", "@executable_path/")
_SYSTEM = ("/usr/lib/", "/System/Library/")


def _images(data: bytes):
    if data[:4] == b"\xcf\xfa\xed\xfe":
        yield data
        return
    wide = data[3] == 0xBF
    size, layout = (32, ">IIQQII") if wide else (20, ">IIIII")
    count, = struct.unpack_from(">I", data, 4)
    # The caller already verifies the exact architectures and bounds of fat slices.
    for index in range(count):
        _, _, offset, length, *_ = struct.unpack_from(layout, data, 8 + size * index)
        yield data[offset:offset + length]


def _name(section: bytes) -> str:
    offset, = struct.unpack_from("<I", section, 8)
    end = section.find(b"\0", offset)
    if not 12 <= offset < end:
        raise DistributionRefusal("malformed Mach-O dependency name")
    return section[offset:end].decode("utf-8")


def _commands(raw: bytes):
    count, length = struct.unpack_from("<II", raw, 16)
    start = 32
    end = start + length
    if count > 8192 or end > len(raw):
        raise DistributionRefusal("invalid Mach-O loader table")
    for _ in range(count):
        command, size = struct.unpack_from("<II", raw, start)
        if size < 8 or size % 8 or start + size > end:
            raise DistributionRefusal("invalid Mach-O loader command size")
        if command in _LOAD or command == _RPATH:
            yield command, _name(raw[start:start + size])
        start += size
    if start != end:
        raise DistributionRefusal("unexpected trailing data in Mach-O loader table")


def imports(data: bytes) -> dict:
    dependencies, paths = set(), set()
    for image in _images(data):
        for command, value in _commands(image):
            if command == _RPATH:
                if value != "/usr/lib/swift" and not value.startswith(_TOKENS[1:]):
                    raise DistributionRefusal(f"unexpected macOS loader search root {value}")
                paths.add(value)
            elif not value.startswith((*_SYSTEM, *_TOKENS)):
                raise DistributionRefusal(f"unexpected macOS native dependency {value}")
            else:
                dependencies.add(value)
    return {"needed": sorted(dependencies), "search_paths": sorted(paths)}
