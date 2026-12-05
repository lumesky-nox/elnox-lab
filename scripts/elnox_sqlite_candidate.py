"""Package and test the pinned upstream Windows SQLite candidate in scratch."""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
from urllib.request import urlopen
from zipfile import BadZipFile, ZipFile


URL = "https://sqlite.org/2026/sqlite-dll-win-x64-3540100.zip"
VERSION = "3.54.1"
REVIEW = "9d3a776333fff739ab919e95d851aab8c0fd4356"
ARCHIVE_SHA256 = "f436f53ad8f965af43f3817b42c99c0689e6787f6b7ace208fe38dab7ffc4971"
ARCHIVE_SHA3 = "c2d09c8babb9399277055c057c97a53f1ffd7c5f11d0c1f2118ffdfa39f2daa4"
DLL_SHA256 = "4b59d3cded9dc1608544160f3b4b10ac974c6ac0d6ffc23064e5f4c8dbd05aea"
DEF_SHA256 = "4fd9c79ce52498bc69a2c588680888ece2dff33d47a949416da34148c660b6b5"
LIMIT = 8 * 1024 * 1024
NOTICE = b"SQLite is dedicated to the public domain. Upstream copyright and license information: https://sqlite.org/copyright.html\n"


def _inputs(data: bytes) -> dict:
    from scripts.elnox_dist import runtime_archive as archive, source

    if source.digest(data) != ARCHIVE_SHA256 or hashlib.sha3_256(data).hexdigest() != ARCHIVE_SHA3:
        raise source.DistributionRefusal("SQLite archive differs from its pinned upstream digests")
    with ZipFile(io.BytesIO(data)) as package:
        if package.namelist() != ["sqlite3.dll", "sqlite3.def"]:
            raise source.DistributionRefusal("SQLite upstream archive inventory differs")
        return {"sqlite3.dll": archive.Member(package.read("sqlite3.dll"), True),
                "sqlite3.def": archive.Member(package.read("sqlite3.def")),
                "PUBLIC-DOMAIN-NOTICE.txt": archive.Member(NOTICE)}


def _manifest(files: dict) -> dict:
    from scripts.elnox_dist import native_binary, source
    from scripts import elnox_sqlite_pe

    if set(files) != {"sqlite3.dll", "sqlite3.def", "PUBLIC-DOMAIN-NOTICE.txt"}:
        raise source.DistributionRefusal("SQLite candidate payload or notice is incomplete")
    dll = files["sqlite3.dll"]
    definition = files["sqlite3.def"]
    notice = files["PUBLIC-DOMAIN-NOTICE.txt"]
    if (not dll.executable or definition.executable or notice.executable or notice.data != NOTICE
            or source.digest(dll.data) != DLL_SHA256 or source.digest(definition.data) != DEF_SHA256
            or native_binary.inspect(dll.data) != native_binary.Image("win32", "x64")):
        raise source.DistributionRefusal("SQLite DLL, definition or public-domain notice differs from the approved input")
    title, *symbols = definition.data.decode("ascii").splitlines()
    if title.strip() != "EXPORTS" or set(symbols) != elnox_sqlite_pe.exports(dll.data):
        raise source.DistributionRefusal("SQLite binary exports do not agree with the pinned upstream definition")
    return {
        "schema": 1, "format": "elnox-sqlite-abi-candidate-v1", "product": "elnox", "target": "win32-x64",
        "activation": "unavailable", "enrollment": "native-file-lifecycle-qualification-required",
        "review_commit": REVIEW, "version": VERSION, "archive": {"origin": URL, "sha256": ARCHIVE_SHA256,
        "sha3_256": ARCHIVE_SHA3}, "patch_provenance": "upstream SQLite release with WAL-reset fix",
        "build_producer": "SQLite project prebuilt x64 archive", "compiler_flags": "native observation required",
        "trusted_artifact_sha256": None, "exports": sorted(symbols), "dll_imports": native_binary.pe_imports(dll.data),
        "files": {name: item.record() for name, item in files.items()},
    }


def verify(path: Path, pin: str) -> tuple[dict, dict]:
    from scripts.elnox_dist import runtime_archive as archive, source

    manifest, files = archive.open_package(archive.checked_file(path, LIMIT), pin)
    if source.canonical_json(manifest) != source.canonical_json(_manifest(files)):
        raise source.DistributionRefusal("SQLite candidate metadata claims unsupported authority")
    return manifest, files


_PROBE = r"""
from contextlib import closing
import ctypes
from ctypes import wintypes
import hashlib
import json
import os
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
expected = root / "python/DLLs/sqlite3.dll"
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert all(Path(entry).resolve().is_relative_to(root) for entry in sys.path)
kernel = ctypes.WinDLL("kernel32.dll", winmode=0x800)
if not kernel.SetDefaultDllDirectories(0x200 | 0x800 | 0x400):
    raise RuntimeError("verified DLL directory policy could not be established")
_dll_root = os.add_dll_directory(str(expected.parent))

import sqlite3
import _sqlite3

kernel.GetModuleHandleW.argtypes = (wintypes.LPCWSTR,)
kernel.GetModuleHandleW.restype = wintypes.HMODULE
kernel.GetModuleFileNameW.argtypes = (wintypes.HMODULE, wintypes.LPWSTR, wintypes.DWORD)
handle = kernel.GetModuleHandleW("sqlite3.dll")
path = ctypes.create_unicode_buffer(32768)
if not handle or not 0 < kernel.GetModuleFileNameW(handle, path, len(path)) < len(path):
    raise RuntimeError("SQLite module identity is unavailable")
if Path(path.value).resolve() != expected or Path(_sqlite3.__spec__.origin).resolve() != root / "python/DLLs/_sqlite3.pyd":
    raise RuntimeError("SQLite resolved outside the verified diagnostic runtime")
with expected.open("rb") as stream:
    digest = hashlib.file_digest(stream, "sha256").hexdigest()

with closing(sqlite3.connect(root / "rehearsal.sqlite")) as connection:
    assert connection.execute("pragma journal_mode=WAL").fetchone()[0] == "wal"
    connection.execute("create table fixture(value)")
    connection.execute("insert into fixture values (42)")
    connection.commit()
    connection.execute("create virtual table search using fts5(value)")
    connection.execute("insert into search values ('rehearsal')")
    assert connection.execute("select count(*) from search where search match 'rehearsal'").fetchone() == (1,)
    assert connection.execute('select json_extract(\'{"fixture":42}\', \'$.fixture\')').fetchone() == (42,)
    connection.commit()
    with closing(sqlite3.connect(root / "backup.sqlite")) as copy:
        connection.backup(copy)
        assert copy.execute("select value from fixture").fetchone() == (42,)
    assert connection.execute("pragma wal_checkpoint(TRUNCATE)").fetchone()[0] == 0
    site = connection.execute("select sqlite_source_id()").fetchone()[0]
    options = sorted(row[0] for row in connection.execute("pragma compile_options"))

print(json.dumps({"python": sys.version.split()[0], "version": sqlite3.sqlite_version,
                  "source_id": site, "compiler_options": options,
                  "sqlite_dll_path": Path(path.value).resolve().relative_to(root).as_posix(),
                  "sqlite_extension_path": Path(_sqlite3.__spec__.origin).resolve().relative_to(root).as_posix(),
                  "sqlite_dll_sha256": digest, "checks": ["fts5", "json", "wal", "checkpoint", "backup"]}, sort_keys=True))
"""


def compare(runtime_path: Path, runtime_pin: str, sqlite_path: Path, sqlite_pin: str) -> tuple:
    from scripts import elnox_sqlite_pe
    from scripts.elnox_dist import runtime, source

    bundle = runtime.verify(runtime_path, runtime_pin)
    sqlite, files = verify(sqlite_path, sqlite_pin)
    if bundle.manifest["target"] != "win32-x64":
        raise source.DistributionRefusal("SQLite ABI candidate requires the pinned Windows x64 runtime")
    extension = bundle.files["python/DLLs/_sqlite3.pyd"]
    required = elnox_sqlite_pe.sqlite_imports(extension.data)
    if required - set(sqlite["exports"]):
        raise source.DistributionRefusal("SQLite candidate is missing imports required by the pinned CPython extension")
    return bundle, files, sorted(required)


def probe(runtime_path: Path, runtime_pin: str, sqlite_path: Path, sqlite_pin: str) -> dict:
    from scripts.elnox_dist import runtime_archive as archive, source
    from scripts.elnox_dist.staging import private_stage

    if source.host_target() != "win32-x64":
        raise source.DistributionRefusal("native SQLite rehearsal requires a Windows x64 host")
    bundle, files, imports = compare(runtime_path, runtime_pin, sqlite_path, sqlite_pin)
    rehearsed = dict(bundle.files)
    rehearsed["python/DLLs/sqlite3.dll"] = files["sqlite3.dll"]
    with private_stage([]) as stage:
        archive.materialize(rehearsed, stage)
        env = {key: os.environ[key] for key in ("SystemRoot", "WINDIR") if key in os.environ}
        env.update(PATH="", TEMP=str(stage), TMP=str(stage))
        interpreter = stage / bundle.manifest["interpreter"]["path"]
        child = subprocess.run([str(interpreter), "-I", "-S", "-B", "-c", _PROBE, str(stage)],
                               cwd=stage, env=env, capture_output=True, text=True, check=False, timeout=45)
        if child.returncode:
            raise source.DistributionRefusal(f"SQLite candidate failed the isolated ABI rehearsal: {child.stderr.strip()}")
        observed = json.loads(child.stdout)
    if observed["version"] != VERSION or observed["sqlite_dll_sha256"] != DLL_SHA256:
        raise source.DistributionRefusal("loaded SQLite differs from the pinned release")
    build = bundle.manifest["interpreter"]["version"]
    if observed["python"] != build.split("+", 1)[0]:
        raise source.DistributionRefusal("loaded interpreter differs from the pinned CPython version")
    return {"schema": 1, "product": "elnox", "activation": "unavailable", "target": "win32-x64",
            "runtime_manifest_sha256": runtime_pin, "sqlite_manifest_sha256": sqlite_pin,
            "interpreter_sha256": bundle.manifest["interpreter"]["sha256"],
            "extension_sha256": source.digest(bundle.files["python/DLLs/_sqlite3.pyd"].data),
            "required_exports": imports, "observed": observed,
            "trusted_store_qualification": "unresolved"}


def _acquire(args: argparse.Namespace) -> None:
    from scripts.elnox_dist import runtime_archive as archive

    with urlopen(URL, timeout=90) as stream:
        data = stream.read(LIMIT + 1)
    _inputs(data)
    with archive.atomic_output(args.output) as output:
        output.write(data)


def _prepare(args: argparse.Namespace) -> None:
    from scripts.elnox_dist import runtime_archive as archive

    files = _inputs(archive.checked_file(args.input, LIMIT))
    print(archive.write_package(args.output, _manifest(files), files))


def _compare(args: argparse.Namespace) -> dict:
    _, _, exports = compare(args.runtime, args.runtime_pin, args.package, args.pin)
    return {"compatible_symbols": exports, "activation": "unavailable"}


def main() -> int:
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        print("Use trusted Python with -I -S -B for the SQLite candidate.", file=sys.stderr)
        return 2
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from scripts.elnox_dist import source

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for verb, handler in (("acquire", _acquire), ("prepare", _prepare)):
        action = commands.add_parser(verb)
        action.set_defaults(handler=handler)
        action.add_argument("--output", type=Path, required=True)
        if verb == "prepare":
            action.add_argument("--input", type=Path, required=True)
    checks = {"verify": lambda args: verify(args.package, args.pin)[0], "compare": _compare,
              "native-check": lambda args: probe(args.runtime, args.runtime_pin, args.package, args.pin)}
    for verb, handler in checks.items():
        action = commands.add_parser(verb)
        action.set_defaults(handler=handler)
        action.add_argument("--package", type=Path, required=True)
        action.add_argument("--pin", required=True)
        if verb != "verify":
            action.add_argument("--runtime", type=Path, required=True)
            action.add_argument("--runtime-pin", required=True)
    args = parser.parse_args()
    try:
        result = args.handler(args)
        if result is not None:
            print(source.canonical_json(result).decode(), end="")
    except (OSError, ValueError, KeyError, BadZipFile, struct.error, subprocess.SubprocessError) as exc:
        print(f"elnox SQLite candidate refused: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
