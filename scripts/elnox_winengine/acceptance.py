"""Run the Windows qualification only from a disposable, verified stage."""

import ctypes
from ctypes import wintypes
from email.parser import BytesParser
from hashlib import sha256
import importlib
from importlib.machinery import EXTENSION_SUFFIXES
import json
import os
from pathlib import Path
import re
import runpy
import socket
import subprocess
import sys


def checked(*args, cwd=None, env=None) -> str:
    process = subprocess.run(list(map(str, args)), cwd=cwd, env=env, capture_output=True,
                             encoding="utf-8", errors="replace", timeout=150, check=False)
    if process.returncode:
        raise RuntimeError(f"{Path(args[0]).name} exited {process.returncode}\n{process.stdout}\n{process.stderr}")
    return process.stdout.strip()


def file_hash(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def package_id(name: str, version: str) -> tuple[str, str]:
    return re.sub(r"[-_.]+", "-", name).lower(), version


def prepare(stage: Path, scratch: Path) -> None:
    uv = stage / "tools/uv.exe"
    python = Path(sys.executable)
    app = stage / "application"
    requirements = scratch / "requirements.txt"
    if ctypes.windll.shell32.IsUserAnAdmin():
        raise RuntimeError("expected a standard-user qualification process")
    checked(uv, "--no-cache", "export", "--locked", "--offline", "--python", python, "--project", app,
            "--no-default-groups", "--no-emit-project", "--output-file", requirements, cwd=scratch)
    checked(uv, "--no-config", "--no-cache", "pip", "sync", "--offline", "--no-index", "--only-binary", ":all:",
            "--require-hashes", "--find-links", stage / "inputs", "--python", python,
            "--target", stage / "site", requirements, cwd=scratch)
    manifest = json.loads((stage / "manifest.json").read_bytes())
    metadata = [BytesParser().parsebytes(path.read_bytes())
                for path in (stage / "site").glob("*.dist-info/METADATA")]
    present = {package_id(item["Name"], item["Version"]) for item in metadata}
    expected = {package_id(item["name"], item["version"])
                for item in manifest["wheels"].values()}
    if present != expected or len(present) != len(metadata):
        raise RuntimeError(f"Windows dependency closure differs. Missing {expected - present}. Extra {present - expected}.")
    print(f"PROOF Windows offline locked graph: {len(present)} wheels", flush=True)


def configure(stage: Path, app: Path) -> list:
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise RuntimeError("expected -I -S -B")
    python = stage / "python"
    if not all(Path(entry).resolve().is_relative_to(python) for entry in sys.path):
        raise RuntimeError(f"unexpected initial interpreter search path: {sys.path}")
    site = stage / "site"
    sys.path[:0] = list(map(str, (app, site, site / "win32", site / "win32/lib", site / "pythonwin")))
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    if not kernel.SetDefaultDllDirectories(0x1000):
        raise ctypes.WinError(ctypes.get_last_error())
    return [os.add_dll_directory(str(root)) for root in (python / "DLLs", site, site / "pywin32_system32")]


def module_paths() -> list[str]:
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    psapi.EnumProcessModules.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.HMODULE), wintypes.DWORD,
                                        ctypes.POINTER(wintypes.DWORD))
    kernel.GetModuleFileNameW.argtypes = (wintypes.HMODULE, wintypes.LPWSTR, wintypes.DWORD)
    process = kernel.GetCurrentProcess()
    buffer = (wintypes.HMODULE * 4096)()
    size = wintypes.DWORD()
    if not psapi.EnumProcessModules(process, buffer, ctypes.sizeof(buffer), ctypes.byref(size)):
        raise ctypes.WinError(ctypes.get_last_error())
    if size.value > ctypes.sizeof(buffer):
        raise RuntimeError("loaded DLL inventory exceeds buffer")
    observed = []
    for handle in buffer[:size.value // ctypes.sizeof(wintypes.HMODULE)]:
        path = ctypes.create_unicode_buffer(32768)
        length = kernel.GetModuleFileNameW(handle, path, len(path))
        if not length:
            raise ctypes.WinError(ctypes.get_last_error())
        if length >= len(path):
            raise RuntimeError("loaded module path exceeded buffer")
        observed.append(path.value)
    return observed


def sqlite_check(scratch: Path) -> dict:
    import sqlite3

    database = scratch / "probe.db"
    with sqlite3.connect(database) as conn:
        if conn.execute("pragma journal_mode=wal").fetchone()[0] != "wal":
            raise RuntimeError("SQLite could not activate WAL")
        conn.execute("create table state (data text)")
        conn.execute("alter table state add column version int default 1")
        conn.execute("create virtual table search using fts5(body)")
        conn.execute("insert into search values ('retained migration')")
        conn.execute("insert into state (data) values (json(?))", ('{"ready":true}',))
        conn.commit()
        options = {row[0] for row in conn.execute("pragma compile_options")}
        count = conn.execute("select count(*) from search where search match 'migration'").fetchone()[0]
        result = conn.execute("pragma wal_checkpoint(truncate)").fetchone()
        with sqlite3.connect(scratch / "backup.db") as backup:
            conn.backup(backup)
    conn.close()
    with sqlite3.connect(database) as reopened, sqlite3.connect(scratch / "backup.db") as backup:
        for db in (reopened, backup):
            if db.execute("select json_extract(data, '$.ready'), version from state").fetchone() != (1, 1):
                raise RuntimeError("SQLite migration/reopen/backup did not preserve data")
    if count != 1 or result != (0, 0, 0) or "ENABLE_FTS5" not in options:
        raise RuntimeError("SQLite FTS5 or checkpoint evidence differs")
    return {"version": sqlite3.sqlite_version, "compileOptions": sorted(options),
            "capabilities": ["JSON", "FTS5", "WAL", "checkpoint", "backup", "migration", "durable reopen"]}


def windows_libraries(libraries: list[str], stage: Path, host_record: Path, images: dict) -> dict:
    root = Path(os.environ["SystemRoot"]).resolve()
    system = root / "System32"
    servicing = root / "WinSxS"
    defender = Path(os.environ["ProgramData"]).resolve() / "Microsoft/Windows Defender/Platform"
    baseline = {Path(path): digest for path, digest in json.loads(host_record.read_bytes()).items()}
    host = {}
    for filename in libraries:
        resolved = Path(filename).resolve()
        if resolved.is_relative_to(stage):
            name = resolved.relative_to(stage).as_posix()
            if name not in images or file_hash(resolved) != images[name]["sha256"]:
                raise RuntimeError(f"mapped native file is missing from the exact staged inventory: {filename}")
        elif resolved.parent != system and not resolved.is_relative_to(servicing):
            if (resolved.name.casefold() != "mpoav.dll" or resolved.parent.parent != defender
                    or resolved not in baseline or baseline[resolved] != file_hash(resolved)):
                raise RuntimeError(f"an unexpected native module was loaded: {filename}")
            host[filename] = baseline[resolved]
    return host


def smoke(stage: Path, scratch: Path) -> None:
    handles = configure(stage, stage / "application")
    manifest = json.loads((stage / "manifest.json").read_bytes())
    suffix = EXTENSION_SUFFIXES[0]
    if sys.version.split()[0] != "3.14.9" or suffix != ".cp314-win_amd64.pyd":
        raise RuntimeError("unexpected Windows interpreter or extension ABI")
    images = manifest["native"]
    for relative, expected in images.items():
        if relative.startswith("site/@wheel/"):
            # Wheel script/data payloads do not live in the Python import tree.
            continue
        binary = stage / relative
        if file_hash(binary) != expected["sha256"]:
            raise RuntimeError(f"staged native file differs: {relative}")
    for name in ("_sqlite3", "_ssl", "aiohttp", "cryptography.hazmat.bindings._rust", "_ruamel_yaml", "psutil",
                 "watchfiles._rust_notify", "PIL._imaging", "pillow_heif", "pydantic_core", "winpty",
                 "win32api", "win32file", "winrt.windows.foundation", "httptools", "nemo_relay"):
        importlib.import_module(name)
    import ssl
    from cryptography.fernet import Fernet

    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    secret = Fernet(Fernet.generate_key())
    assert tls.verify_mode == ssl.CERT_REQUIRED and secret.decrypt(secret.encrypt(b"elnox")) == b"elnox"

    libraries = module_paths()
    sqlite_record = sqlite_check(scratch)
    path = (stage / manifest["sqlite"]["path"]).resolve()
    loaded_sqlite = [Path(filename).resolve() for filename in libraries if Path(filename).name.casefold() == "sqlite3.dll"]
    if (loaded_sqlite != [path] or file_hash(path) != manifest["sqlite"]["dll"]["sha256"]
            or sqlite_record["version"] != manifest["sqlite"]["version"]):
        raise RuntimeError("the process mapped an unexpected SQLite library")
    host_record = Path(__file__).with_name("host-dlls.json")
    host_modules = windows_libraries(libraries, stage, host_record, images)
    sqlite_record.update(path=str(path), sha256=file_hash(path))
    print("PROOF Windows native " + json.dumps(
        {"python": sys.version, "abi": suffix, "ssl": ssl.OPENSSL_VERSION,
         "sqlite": sqlite_record, "loadedModules": libraries, "signedHostModules": host_modules}, sort_keys=True), flush=True)
    for handle in handles:
        handle.close()


def verify_provenance(stage: Path, app: Path, profile: Path) -> None:
    roots = (stage / "python", stage / "site", app)
    fixture = profile / "plugins/parity-proof/__init__.py"
    fixture_digest = "5b8a51ea632371b9efe1c69df3a3c96216d44fea3ebcc9abd4ceac7d5c2ce189"
    for name, module in list(sys.modules.items()):
        filename = getattr(module, "__file__", None)
        if name not in {"__main__"} and filename and not filename.startswith("<"):
            path = Path(filename).resolve()
            if name == "hermes_plugins.parity_proof" and path == fixture and file_hash(path) == fixture_digest:
                continue
            if not any(path.is_relative_to(root) for root in roots):
                raise RuntimeError(f"import outside verified application and runtime: {name} {path}")


def offline_sockets() -> None:
    original = socket.socket.connect

    def deny(*args, **kwargs):
        raise OSError("qualification fixture is offline")

    def connect(sock, address):
        if sock.family in (socket.AF_INET, socket.AF_INET6):
            deny()
        return original(sock, address)

    socket.getaddrinfo = deny
    socket.create_connection = deny
    socket.socket.connect = connect


def run_plugin_probe(stage: Path, app: Path, profile: Path, action: str, scratch: Path) -> None:
    handles = configure(stage, app)
    offline_sockets()
    os.environ.update(HERMES_HOME=str(profile), HERMES_INSTALL_ROOT=str(app),
                      HERMES_BUNDLED_PLUGINS=str(app / "plugins"))
    probe = Path(__file__).with_name("plugins.py")
    sys.argv = [str(probe), str(stage), str(app), str(profile), action, str(scratch)]
    try:
        runpy.run_path(str(probe), run_name="__main__")
    finally:
        verify_provenance(stage, app, profile)
        for handle in handles:
            handle.close()


def main():
    operation, *args = sys.argv[1:]
    if operation == "prepare":
        prepare(*map(Path, args))
    elif operation == "smoke":
        smoke(*map(Path, args))
    elif operation == "plugins":
        stage, app, profile, action, scratch = args
        run_plugin_probe(Path(stage), Path(app), Path(profile), action, Path(scratch))
    else:
        raise ValueError(operation)


if __name__ == "__main__":
    main()
