"""Bounded regular-file archive and publication helpers for runtime diagnostics."""

from contextlib import contextmanager
from dataclasses import dataclass
import io
import os
from pathlib import Path, PurePosixPath
import re
import stat
import tempfile
import unicodedata
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

from .source import DistributionRefusal, MANIFEST, canonical_json, digest


MIB = 1024 * 1024
MAX_INPUT = 192 * MIB
MAX_OUTPUT = 384 * MIB
MAX_MEMBERS = 20000
_RESERVED = re.compile(r"(?i:con|prn|aux|nul|conin\$|conout\$|com[1-9¹²³]|lpt[1-9¹²³])")


@dataclass(frozen=True)
class Member:
    data: bytes
    executable: bool = False

    def record(self) -> dict:
        return {"sha256": digest(self.data), "size": len(self.data), "executable": self.executable}


def safe_name(name: str) -> str:
    parts = name.split("/")
    if (not name or name != unicodedata.normalize("NFC", name) or len(name) > 360
            or any(not part or part in {".", ".."} or part.endswith((" ", "."))
                   or _RESERVED.fullmatch(part.split(".", 1)[0]) for part in parts)
            or any(ord(char) < 32 or char in '\\:<>"|?*' for char in name)):
        raise DistributionRefusal(f"unsafe archive member {name!r}")
    return name


def check_names(names) -> None:
    paths = [safe_name(name).casefold() for name in names]
    distinct = set(paths)
    if len(paths) != len(distinct) or any(
            str(parent) in distinct for name in paths for parent in PurePosixPath(name).parents):
        raise DistributionRefusal("duplicate, conflicting or aliased archive paths")


def checked_file(path: Path, limit: int = MAX_INPUT) -> bytes:
    info = path.lstat()
    reparse = getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    if (path.absolute() != path.resolve(strict=True) or reparse or not stat.S_ISREG(info.st_mode)
            or info.st_nlink != 1 or info.st_size > limit):
        raise DistributionRefusal("input must be a bounded unaliased regular file")
    with path.open("rb") as stream:
        if not os.path.samestat(info, os.fstat(stream.fileno())):
            raise DistributionRefusal("input changed while being opened")
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise DistributionRefusal("input exceeds its size limit")
    return data


@contextmanager
def atomic_output(path: Path):
    if path.absolute().parent != path.parent.resolve(strict=True) or os.path.lexists(path):
        raise DistributionRefusal("choose an unused output file in an unaliased directory")
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".elnox-incomplete-", delete=False) as staged:
        scratch = Path(staged.name)
        try:
            yield staged
            staged.flush()
            os.fsync(staged.fileno())
            staged.close()
            # Publish the complete file without replacing another run's result.
            os.link(scratch, path)
        finally:
            staged.close()
            scratch.unlink()


def write_package(path: Path, manifest: dict, members: dict[str, Member], *, stored: bool = False) -> str:
    check_names([MANIFEST, *members])
    raw = canonical_json(manifest)
    compression = ZIP_STORED if stored else ZIP_DEFLATED
    with atomic_output(path) as stream, ZipFile(stream, "w", compression=compression, compresslevel=5) as archive:
        for name, item in [(MANIFEST, Member(raw)), *sorted(members.items())]:
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | (0o700 if item.executable else 0o600)) << 16
            archive.writestr(info, item.data, compress_type=compression, compresslevel=5)
    return digest(raw)


def open_package(data: bytes, expected: str, *, canonical: bool = False):
    """Open a pinned canonical outer ZIP. Caller verifies the typed manifest."""
    import json

    if canonical and (not data.startswith(b"PK\x03\x04") or data[-22:-18] != b"PK\x05\x06"):
        raise DistributionRefusal("unexpected material outside the canonical archive")
    with ZipFile(io.BytesIO(data)) as archive:
        records = archive.infolist()
        names = [item.filename for item in records]
        if (not names or names != [MANIFEST, *sorted(names[1:])] or len(names) > MAX_MEMBERS
                or sum(item.file_size for item in records) > MAX_OUTPUT):
            raise DistributionRefusal("missing manifest or noncanonical runtime archive inventory")
        check_names(names)
        if canonical and (archive.comment or records[0].external_attr >> 16 != stat.S_IFREG | 0o600
                          or any(item.comment or item.date_time != (1980, 1, 1, 0, 0, 0)
                                 or item.create_system != 3 or item.flag_bits & ~0x800 for item in records)):
            raise DistributionRefusal("invalid canonical archive metadata")
        for item in records:
            if (item.orig_filename != item.filename or item.extra or item.flag_bits & 1
                    or item.compress_type not in {ZIP_STORED, ZIP_DEFLATED} or item.external_attr >> 16
                    not in {stat.S_IFREG | 0o600, stat.S_IFREG | 0o700}):
                raise DistributionRefusal(f"invalid runtime package entry {item.filename}")
        raw = archive.read(MANIFEST)
        if digest(raw) != expected:
            raise DistributionRefusal("runtime manifest does not match the independent SHA-256 pin")
        manifest = json.loads(raw)
        if not isinstance(manifest, dict) or canonical_json(manifest) != raw:
            raise DistributionRefusal("runtime manifest must be a canonical JSON object")
        payload = {item.filename: Member(archive.read(item), bool(item.external_attr >> 16 & 0o100))
                   for item in records[1:]}
    if manifest.get("files") != {name: item.record() for name, item in payload.items()}:
        raise DistributionRefusal("runtime files differ from the pinned manifest inventory")
    return manifest, payload


def materialize(members: dict[str, Member], directory: Path) -> None:
    check_names(members)
    if not directory.is_absolute() or directory != directory.resolve(strict=True) or any(directory.iterdir()):
        raise DistributionRefusal("runtime staging requires an empty unaliased private directory")
    for name, item in members.items():
        target = directory / name
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(item.data)
        target.chmod(0o700 if item.executable else 0o600)
