"""Inspect admitted Mach-O load commands without executing distribution inputs."""

from pathlib import PurePosixPath
import posixpath
import struct

from scripts.elnox_dist.source import DistributionRefusal


_THIN = b"\xcf\xfa\xed\xfe"
_FAT = {b"\xca\xfe\xba\xbe": ">", b"\xca\xfe\xba\xbf": ">",
        b"\xbe\xba\xfe\xca": "<", b"\xbf\xba\xfe\xca": "<"}
_CPU = {0x01000007: "x64", 0x0100000C: "arm64"}
_DYLIB = {0xC, 0x18, 0x1F, 0x20, 0x23}
_PILLOW_JPEG = "site/PIL/.dylibs/libjpeg.62.4.0.dylib"
_PILLOW_BUILD = "/Users/runner/work/Pillow/Pillow/build/deps/darwin/lib"


def is_macho(data: bytes) -> bool:
    return data[:4] == _THIN or data[:4] in _FAT


def _slices(data):
    if data[:4] == _THIN and len(data) >= 32:
        cpu, = struct.unpack_from("<I", data, 4)
        if cpu not in _CPU:
            raise DistributionRefusal("unsupported Mach-O CPU")
        return {_CPU[cpu]: memoryview(data)}
    order = _FAT.get(data[:4])
    if order is None or len(data) < 8:
        raise DistributionRefusal("expected a Mach-O image")
    count, = struct.unpack_from(order + "I", data, 4)
    fat64 = data[0] == 0xBF or data[3] == 0xBF
    stride = 32 if fat64 else 20
    header = 8 + stride * count
    if not 1 <= count <= 8 or header > len(data):
        raise DistributionRefusal("invalid Mach-O fat header")
    result, ranges = {}, []
    for index in range(count):
        cpu, _, offset, size = struct.unpack_from(order + ("IIQQ" if fat64 else "IIII"), data, 8 + index * stride)
        if (cpu not in _CPU or _CPU[cpu] in result or offset < header or size < 32 or offset + size > len(data)
                or any(offset < end and offset + size > start for start, end in ranges)
                or data[offset:offset + 4] != _THIN or struct.unpack_from("<I", data, offset + 4)[0] != cpu):
            raise DistributionRefusal("invalid or overlapping Mach-O architecture slice")
        ranges.append((offset, offset + size))
        result[_CPU[cpu]] = memoryview(data)[offset:offset + size]
    return result


def _commands(data, count, total):
    offsets = 32
    if count > 512 or 32 + total > len(data):
        raise DistributionRefusal("invalid Mach-O load command bounds")
    end = 32 + total
    for _ in range(count):
        if offsets + 8 > end:
            raise DistributionRefusal("truncated Mach-O load command")
        command, size = struct.unpack_from("<II", data, offsets)
        if size < 8 or size % 8 or offsets + size > end:
            raise DistributionRefusal("invalid Mach-O load command size")
        yield command & 0x7FFF_FFFF, data[offsets:offsets + size]
        offsets += size
    if offsets != end:
        raise DistributionRefusal("unconsumed Mach-O load commands")


def _string(record):
    if len(record) < 12:
        raise DistributionRefusal("truncated Mach-O load path")
    offset, = struct.unpack_from("<I", record, 8)
    raw = bytes(record[offset:])
    if not 12 <= offset < len(record) or b"\0" not in raw:
        raise DistributionRefusal("invalid Mach-O load path")
    path = raw.split(b"\0", 1)[0].decode("utf-8")
    if not path or any(ord(char) < 32 or char == "\\" for char in path):
        raise DistributionRefusal("unexpected Mach-O load path")
    return path


def _version(value):
    return [value >> 16, (value >> 8) & 255, value & 255]


def inspect(raw: bytes, arch: str) -> dict:
    slices = _slices(raw)
    if arch not in slices:
        raise DistributionRefusal(f"Mach-O has no {arch} slice")
    data = slices[arch]
    kind, count, total = struct.unpack_from("<III", data, 12)
    if kind not in {2, 6, 8}:
        raise DistributionRefusal("unsupported Mach-O image type")
    info = {"architecture": arch, "slices": sorted(slices), "type": {2: "executable", 6: "dylib", 8: "bundle"}[kind],
            "dependencies": [], "rpaths": [], "loadCommands": [], "codeSignatureCommand": False}
    for command, record in _commands(data, count, total):
        info["loadCommands"].append(command)
        if command in _DYLIB:
            info["dependencies"].append(_string(record))
        elif command in {0xD, 0xE, 0x1C}:
            key = {0xD: "installName", 0xE: "dynamicLoader", 0x1C: "rpaths"}[command]
            if key == "rpaths":
                info[key].append(_string(record))
            else:
                info[key] = _string(record)
        elif command == 0x32 and len(record) >= 24:
            platform, minimum, sdk, _ = struct.unpack_from("<IIII", record, 8)
            if platform != 1:
                raise DistributionRefusal("Mach-O is not built for macOS")
            info.update(minimumMacOS=_version(minimum), sdk=_version(sdk))
        elif command == 0x24 and len(record) == 16:
            minimum, sdk = struct.unpack_from("<II", record, 8)
            info.update(minimumMacOS=_version(minimum), sdk=_version(sdk))
        elif command == 0x1D:
            info["codeSignatureCommand"] = True
    if info.get("dynamicLoader", "/usr/lib/dyld") != "/usr/lib/dyld":
        raise DistributionRefusal("unexpected Mach-O dynamic loader")
    return info


def _system_path(raw):
    return (posixpath.normpath(raw) == raw and raw.startswith(("/usr/lib/", "/System/Library/")))


def _expand(image, raw):
    token, sep, suffix = raw.partition("/")
    executable = "tools" if image.startswith("tools/") else "python/bin"
    bases = {"@loader_path": str(PurePosixPath(image).parent), "@executable_path": executable}
    if not sep or token not in bases or not suffix or suffix.startswith("/"):
        raise DistributionRefusal(f"unexpected Mach-O path in {image}: {raw}")
    resolved = posixpath.normpath(bases[token] + "/" + suffix)
    if resolved.split("/", 1)[0] not in {"python", "site", "tools"}:
        raise DistributionRefusal(f"Mach-O path escapes the staged runtime: {image}: {raw}")
    return resolved


def resolve(inventory, python):
    """Bind declared loader paths to exact bundled images or OS-owned paths."""
    searches = {}
    for name, image in inventory.items():
        inert = [_PILLOW_BUILD] if (name == _PILLOW_JPEG and image["origin"].startswith("pillow-13.0.0-")
                                    and _PILLOW_BUILD in image["rpaths"]) else []
        image["inactiveBuildRpaths"] = inert
        searches[name] = [_expand(name, path) for path in image["rpaths"] if path not in inert]
    for name, image in inventory.items():
        resolved = {}
        for raw in image["dependencies"]:
            if _system_path(raw):
                resolved[raw] = {"system": raw}
                continue
            if raw.startswith("@rpath/"):
                paths = searches[name] + ([] if name.startswith("tools/") else searches[python])
                candidates = {posixpath.normpath(path + "/" + raw.removeprefix("@rpath/")) for path in paths}
            else:
                candidates = {_expand(name, raw)}
            matches = {path for path in candidates if path in inventory and inventory[path]["type"] == "dylib"}
            if len(matches) != 1:
                raise DistributionRefusal(f"unresolved or ambiguous Mach-O dependency: {name}: {raw}")
            resolved[raw] = {"bundled": matches.pop()}
        image["resolvedDependencies"] = resolved
    if _PILLOW_JPEG in inventory and inventory[_PILLOW_JPEG]["inactiveBuildRpaths"]:
        _verify_inactive(inventory, _PILLOW_JPEG)


def _verify_inactive(inventory, image):
    # The upstream wheel retains this build-time path. It is admissible only
    # while neither the image nor any bundled descendant uses an @rpath edge.
    pending, visited = [image], set()
    while pending:
        name = pending.pop()
        if name in visited:
            continue
        visited.add(name)
        for raw, resolution in inventory[name]["resolvedDependencies"].items():
            if raw.startswith("@rpath/"):
                raise DistributionRefusal(f"an upstream build path could affect loader resolution: {name}")
            if "bundled" in resolution:
                pending.append(resolution["bundled"])
