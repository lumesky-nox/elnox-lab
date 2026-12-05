"""Validate the ASAR index, packed bytes and corresponding unpacked files offline."""

import json
import re
import struct

from scripts.elnox_dist.runtime_archive import MIB, Member, check_names
from scripts.elnox_dist.source import DistributionRefusal, digest


_SHA256 = re.compile(r"[0-9a-f]{64}\Z")


def _unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise DistributionRefusal("duplicate ASAR metadata key")
    return data


def _tree(data, prefix="", depth=0):
    if not isinstance(data, dict) or depth > 32:
        raise DistributionRefusal("invalid ASAR file tree")
    for name, item in data.items():
        path = prefix + name
        if not name or "/" in name or not isinstance(item, dict):
            raise DistributionRefusal("invalid ASAR node")
        if "files" in item and not (set(item) - {"files", "unpacked"}):
            yield from _tree(item["files"], path + "/", depth + 1)
        elif "link" in item or set(item) - {"size", "offset", "integrity", "executable", "unpacked"}:
            raise DistributionRefusal("ASAR links or unknown fields are unsupported")
        else:
            yield path, item


def _verify_integrity(raw: bytes, proof: object) -> None:
    if not isinstance(proof, dict) or set(proof) != {"hash", "algorithm", "blockSize", "blocks"}:
        raise DistributionRefusal("missing ASAR file integrity")
    block = proof["blockSize"]
    if (proof["algorithm"] != "SHA256" or type(block) is not int or not 1 <= block <= 16 * MIB
            or proof["hash"] != digest(raw)):
        raise DistributionRefusal("ASAR file integrity does not match")
    blocks = [digest(raw[index:index + block]) for index in range(0, len(raw), block)] or [digest(b"")]
    if proof["blocks"] != blocks:
        raise DistributionRefusal("ASAR block integrity does not match")


def inspect(raw: bytes, unpacked: dict[str, Member]) -> dict[str, Member]:
    size_tag, header_size, payload_size, json_size = struct.unpack_from("<IIII", raw)
    data_offset = 8 + header_size
    if (size_tag != 4 or header_size != 8 + ((json_size + 3) // 4) * 4 or payload_size != header_size - 4
            or not 1 <= json_size <= 16 * MIB or data_offset > len(raw)):
        raise DistributionRefusal("invalid ASAR pickle header bounds")
    header = json.loads(raw[16:16 + json_size], object_pairs_hook=_unique)
    if not isinstance(header, dict) or set(header) != {"files"} or any(raw[16 + json_size:data_offset]):
        raise DistributionRefusal("invalid ASAR root or padding")
    records = list(_tree(header["files"]))
    if not 0 < len(records) <= 20000:
        raise DistributionRefusal("ASAR file inventory is empty or excessive")
    check_names(name for name, _ in records)
    packed = []
    external = set()
    result = {}
    for name, node in records:
        size = node.get("size")
        if type(size) is not int or not 0 <= size <= 128 * MIB:
            raise DistributionRefusal("invalid ASAR file size")
        if node.get("unpacked") is True:
            member = unpacked.get(name)
            if member is None or len(member.data) != size or "offset" in node:
                raise DistributionRefusal(f"missing or mismatched unpacked ASAR member {name}")
            external.add(name)
        else:
            offset = node.get("offset")
            if not isinstance(offset, str) or not re.fullmatch(r"0|[1-9][0-9]{0,9}", offset):
                raise DistributionRefusal("invalid ASAR member offset")
            offset = int(offset)
            if offset + size > len(raw) - data_offset:
                raise DistributionRefusal("ASAR member exceeds the archive")
            packed.append((offset, size))
            member = Member(raw[data_offset + offset:data_offset + offset + size], node.get("executable") is True)
        _verify_integrity(member.data, node.get("integrity"))
        result[name] = member
    cursor = 0
    for offset, size in sorted(packed):
        if offset != cursor:
            raise DistributionRefusal("ASAR contains overlapping, skipped or trailing data")
        cursor += size
    if cursor != len(raw) - data_offset or external != unpacked.keys():
        raise DistributionRefusal("ASAR contains trailing data or undeclared unpacked files")
    return result


def valid_pin(pin: object) -> bool:
    return isinstance(pin, str) and _SHA256.fullmatch(pin) is not None
