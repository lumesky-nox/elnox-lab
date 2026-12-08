"""Qualify the verified macOS interpreter and audit actual dyld images."""

from contextlib import closing
import ctypes
from email.parser import BytesParser
from hashlib import sha256
import importlib
import json
import os
from pathlib import Path
import re
import sqlite3
import ssl
import stat
import subprocess
import sys
import sysconfig


def command(*args, cwd=None, require=True):
    result = subprocess.run(
        list(map(str, args)), cwd=cwd, capture_output=True, text=True, encoding="utf-8",
        timeout=150, check=False,
    )
    if require and result.returncode:
        raise RuntimeError(f"{args[0]} exited {result.returncode}\n{result.stdout}\n{result.stderr}")
    return result


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verified_host(stage, target):
    machine = {"darwin-arm64": "arm64", "darwin-x64": "x86_64"}[target]
    if sys.platform != "darwin":
        raise RuntimeError("a native, non-root macOS qualification account is required")
    translated = command("/usr/sbin/sysctl", "-in", "sysctl.proc_translated", require=False)
    if (not os.getuid() or os.getuid() != os.geteuid()  # windows-footgun: ok — Darwin required above
            or os.uname().machine != machine or translated.stdout.strip() not in {"", "0"}):
        raise RuntimeError("a native, non-root macOS qualification account is required")
    if (not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode)
            or Path(sys.executable).resolve() != stage / "python/bin/python3.14"
            or Path(sys.base_prefix).resolve() != stage / "python"
            or not all(Path(entry).resolve().is_relative_to(stage / "python") for entry in sys.path)
            or sys.version_info[:3] != (3, 14, 9) or sysconfig.get_config_var("SOABI") != "cpython-314-darwin"):
        raise RuntimeError("native Python executable, ABI or isolated loader path differs from admission")
    return {"machine": machine, "osVersion": command("/usr/bin/sw_vers", "-productVersion").stdout.strip(),
            "python": sys.version, "abi": sysconfig.get_config_var("SOABI"), "search": list(sys.path),
            "git": command("/usr/bin/git", "--version").stdout.strip()}


def _mapped_images():
    dyld = ctypes.CDLL("/usr/lib/libSystem.B.dylib")
    dyld._dyld_image_count.restype = ctypes.c_uint32
    dyld._dyld_get_image_name.argtypes = [ctypes.c_uint32]
    dyld._dyld_get_image_name.restype = ctypes.c_char_p
    return [os.fsdecode(dyld._dyld_get_image_name(index)) for index in range(dyld._dyld_image_count())]


def audit_images(stage, inventory):
    mapped, system = {}, []
    for name in _mapped_images():
        path = Path(name).resolve()
        if path.is_relative_to(stage):
            relative = path.relative_to(stage).as_posix()
            if relative not in inventory or digest(path) != inventory[relative]["sha256"]:
                raise RuntimeError(f"an unreviewed runtime image was mapped: {name}")
            mapped[relative] = inventory[relative]["sha256"]
        elif name.startswith(("/usr/lib/", "/System/Library/")) and os.path.normpath(name) == name:
            system.append(name)
        else:
            raise RuntimeError(f"an image outside the runtime and OS image roots was mapped: {name}")
    return {"bundled": mapped, "system": sorted(system)}


def verify_files(stage, inventory, *, wheels=False):
    for relative, image in inventory.items():
        if any(os.path.lexists(path) for path in image["inactiveBuildRpaths"]):
            raise RuntimeError(f"an upstream build path exists on the native host: {relative}")
        if not wheels and relative.startswith("site/"):
            continue
        current = stage / relative
        info = current.lstat()
        if (current.resolve(strict=True) != current or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                or digest(current) != image["sha256"]):
            raise RuntimeError(f"substituted staged native image: {relative}")
    roots = ("python", "tools", "site") if wheels else ("python", "tools")
    magic = {b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe", b"\xca\xfe\xba\xbf", b"\xbe\xba\xfe\xca",
             b"\xbf\xba\xfe\xca", b"\x7fELF"}
    for root in roots:
        for path in (stage / root).rglob("*"):
            if path.is_symlink():
                raise RuntimeError(f"unexpected staged symbolic link: {path}")
            if not path.is_file() or path.relative_to(stage).as_posix() in inventory:
                continue
            with path.open("rb") as stream:
                header = stream.read(4)
            if header in magic or path.suffix in {".so", ".dylib"}:
                raise RuntimeError(f"unexpected staged native image: {path.relative_to(stage)}")


def install_core(stage, scratch, manifest):
    uv, python = stage / "tools/uv", Path(sys.executable)
    requirements = scratch / "requirements.txt"
    command(uv, "--no-cache", "export", "--locked", "--offline", "--python", python, "--project", stage / "application",
            "--no-default-groups", "--no-emit-project", "--output-file", requirements, cwd=scratch)
    blocked = manifest["blockedWheels"]
    result = command(uv, "--no-config", "--no-cache", "pip", "sync", "--offline", "--no-index", "--only-binary", ":all:",
                     "--require-hashes", "--link-mode", "copy", "--find-links", stage / "inputs", "--python", python, "--target", stage / "site",
                     requirements, cwd=scratch, require=not blocked)
    if blocked:
        if not result.returncode or not all(name in result.stderr and version in result.stderr for name, version in blocked.items()):
            raise RuntimeError(f"native offline resolver did not refuse the reviewed dependency gap\n{result.stdout}\n{result.stderr}")
        print(f"PROOF {manifest['target']} offline dependency refusal {json.dumps(blocked)}\n{result.stderr}", flush=True)
        return 0
    metadata = [BytesParser().parsebytes(path.read_bytes()) for path in (stage / "site").glob("*.dist-info/METADATA")]
    present = {(re.sub(r"[-_.]+", "-", item["Name"]).lower(), item["Version"]) for item in metadata}
    expected = {(item["name"], item["version"]) for item in manifest["wheels"].values()}
    if present != expected or len(present) != len(metadata):
        raise RuntimeError(f"macOS dependency closure differs: missing {expected - present}, extra {present - expected}")
    return len(present)


def _builtin_image(module):
    class DlInfo(ctypes.Structure):
        _fields_ = [("filename", ctypes.c_char_p), ("base", ctypes.c_void_p),
                    ("symbol", ctypes.c_char_p), ("address", ctypes.c_void_p)]

    class Inittab(ctypes.Structure):
        _fields_ = [("name", ctypes.c_char_p), ("init", ctypes.c_void_p)]

    # Global SQLite symbols can belong to an OS framework in the same process.
    # Use the initializer CPython actually registered for this built-in module.
    table = ctypes.POINTER(Inittab).in_dll(ctypes.pythonapi, "PyImport_Inittab")
    function = ctypes.CDLL("/usr/lib/libSystem.B.dylib").dladdr
    function.argtypes = [ctypes.c_void_p, ctypes.POINTER(DlInfo)]
    function.restype = ctypes.c_int
    for index in range(512):
        entry = table[index]
        if entry.name is None:
            break
        if entry.name == module:
            info = DlInfo()
            if function(entry.init, ctypes.byref(info)) and info.filename:
                return str(Path(os.fsdecode(info.filename)).resolve())
            break
    raise RuntimeError(f"no native initializer image for {module!r}")


def sqlite_evidence(stage, scratch, expected, mapped):
    import _sqlite3

    if _sqlite3.__spec__.origin != "built-in" or sqlite3.sqlite_version != expected["version"]:
        raise RuntimeError("unexpected native SQLite extension or library version")
    linked = _builtin_image(b"_sqlite3")
    permitted = {str(stage / name) for name in expected["candidateImages"]}
    relative = Path(linked).relative_to(stage).as_posix() if Path(linked).is_relative_to(stage) else None
    if linked not in permitted or relative not in mapped["bundled"]:
        raise RuntimeError(f"SQLite initialized outside the reviewed built-in interpreter images: {linked}")
    database, backup = scratch / "migration.db", scratch / "backup.db"
    with closing(sqlite3.connect(database)) as connection, closing(sqlite3.connect(backup)) as copy:
        if connection.execute("PRAGMA journal_mode=WAL").fetchone() != ("wal",):
            raise RuntimeError("SQLite refused WAL")
        connection.execute("PRAGMA fullfsync=ON")
        connection.execute("PRAGMA checkpoint_fullfsync=ON")
        connection.execute("CREATE TABLE state(data TEXT)")
        connection.execute("INSERT INTO state VALUES(json('{\"ready\":true}'))")
        connection.commit()
        connection.execute("ALTER TABLE state ADD COLUMN version INTEGER DEFAULT 1")
        connection.execute("CREATE VIRTUAL TABLE search USING fts5(body)")
        connection.execute("INSERT INTO search VALUES('migration')")
        connection.commit()
        connection.execute("UPDATE state SET version=9")
        connection.rollback()
        if (connection.execute("SELECT count(*) FROM search WHERE search MATCH 'migration'").fetchone() != (1,)
                or connection.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone() != (0, 0, 0)):
            raise RuntimeError("SQLite FTS5 or WAL checkpoint failed")
        connection.backup(copy)
        options = sorted(row[0] for row in connection.execute("PRAGMA compile_options"))
        identity, = connection.execute("SELECT sqlite_source_id()").fetchone()
    for path in (database, backup):
        with closing(sqlite3.connect(path)) as reopened:
            if reopened.execute("SELECT json_extract(data, '$.ready'), version FROM state").fetchone() != (1, 1):
                raise RuntimeError("migration, rollback or backup failed durable reopen")
    if identity != expected["sourceId"] or "ENABLE_FTS5" not in options:
        raise RuntimeError("SQLite source identity or compile options changed")
    return {"version": sqlite3.sqlite_version, "sourceId": identity, "compileOptions": options,
            "extension": "built-in", "initializerImage": linked, "initializerSha256": mapped["bundled"][relative],
            "walResetFix": sqlite3.sqlite_version_info >= (3, 51, 3),
            "capabilities": ["JSON", "FTS5", "WAL", "checkpoint", "backup", "rollback", "migration", "durable reopen"]}


def _signing(stage, inventory):
    report = {}
    for name in ("python/bin/python3.14", "python/lib/libpython3.14.dylib", "tools/uv"):
        path = stage / name
        shown = command("/usr/bin/codesign", "-dv", "--verbose=4", path, require=False)
        verdict = command("/usr/bin/codesign", "--verify", "--strict", path, require=False)
        if inventory[name]["codeSignatureCommand"] and (shown.returncode or verdict.returncode):
            raise RuntimeError(f"invalid toolchain code signature for {name}: {verdict.stderr}")
        report[name] = {"valid": verdict.returncode == 0, "details": shown.stderr.splitlines()}
    return report


def smoke(stage, scratch, manifest):
    host = verified_host(stage, manifest["target"])
    command("/usr/bin/codesign", "--verify", "--strict", "/usr/bin/git")
    host["gitLauncherSha256"] = digest(Path("/usr/bin/git"))
    verify_files(stage, manifest["native"])
    initial = audit_images(stage, manifest["native"])
    sqlite = sqlite_evidence(stage, scratch, manifest["loader"]["sqlite"], initial)
    if not sqlite["walResetFix"]:
        raise RuntimeError("SQLite lacks the WAL-reset fix required for canonical admission")
    count = install_core(stage, scratch, manifest)
    for name in ("_ctypes", "_sqlite3", "_ssl", "_tkinter", "_dbm", "bz2", "curses", "lzma", "pty", "readline", "zlib"):
        importlib.import_module(name)
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    if not ssl.OPENSSL_VERSION.startswith("OpenSSL 3.5.9 ") or tls.verify_mode != ssl.CERT_REQUIRED:
        raise RuntimeError("unexpected CPython SSL source or trust policy")
    if count:
        verify_files(stage, manifest["native"], wheels=True)
        sys.path[:0] = [str(stage / "application"), str(stage / "site")]
        for name in ("aiohttp", "cryptography.hazmat.bindings._rust", "_ruamel_yaml", "PIL._imaging", "_pillow_heif",
                     "psutil", "watchfiles._rust_notify", "pydantic_core", "httptools", "nemo_relay", "websockets"):
            importlib.import_module(name)
        from cryptography.fernet import Fernet

        key = Fernet(Fernet.generate_key())
        if key.decrypt(key.encrypt(b"elnox")) != b"elnox":
            raise RuntimeError("native cryptography smoke failed")
    images = audit_images(stage, manifest["native"])
    return {**host, "wheelsInstalled": count, "blockedWheels": manifest["blockedWheels"], "ssl": ssl.OPENSSL_VERSION,
            "sqlite": sqlite, "mappedImages": images, "signing": _signing(stage, manifest["native"])}
