"""Stage a receipt-bound CPython diagnostic for the disposable Windows lane."""

from contextlib import ExitStack, contextmanager
from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZIP_STORED, ZipFile


_ENTRY = """
import os
import sys

with open("runtime-report", "x", encoding="utf-8") as report:
    def record(message):
        print(message, file=report, flush=True)

    record("isolated Python entry reached")
    try:
        root = os.path.dirname(sys.executable)
        archive = "python%d%d.zip" % sys.version_info[:2]
        expected = [os.path.join(root, archive), root]
        if [os.path.normcase(path) for path in sys.path] != [os.path.normcase(path) for path in expected]:
            raise RuntimeError("unexpected interpreter search path")
        if not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode:
            raise RuntimeError("interpreter startup flags differ")
        if "site" in sys.modules or os.path.exists("ambient-loaded"):
            raise RuntimeError("ambient Python startup executed")
        import ctypes
        from ctypes import wintypes

        kernel = ctypes.WinDLL("kernel32.dll", winmode=0x800, use_last_error=True)
        kernel.SetDefaultDllDirectories.argtypes = (wintypes.DWORD,)
        kernel.SetDefaultDllDirectories.restype = wintypes.BOOL
        # Restrict default DLL resolution to the admitted application directory and System32.
        if not kernel.SetDefaultDllDirectories(0x200 | 0x800):
            raise ctypes.WinError(ctypes.get_last_error())
        import product_ownership
        import sqlite3
        import _sqlite3

        if any(os.path.normcase(os.path.dirname(module.__file__)) != os.path.normcase(root)
               for module in (product_ownership, _sqlite3)):
            raise RuntimeError("application or native SQLite module loaded outside the pinned runtime")
        kernel.GetModuleHandleW.argtypes = (wintypes.LPCWSTR,)
        kernel.GetModuleHandleW.restype = wintypes.HMODULE
        kernel.GetModuleFileNameW.argtypes = (wintypes.HMODULE, wintypes.LPWSTR, wintypes.DWORD)
        kernel.GetModuleFileNameW.restype = wintypes.DWORD
        sqlite_module = kernel.GetModuleHandleW("sqlite3.dll")
        loaded = ctypes.create_unicode_buffer(32768)
        if not sqlite_module or not 0 < kernel.GetModuleFileNameW(sqlite_module, loaded, len(loaded)) < len(loaded):
            raise RuntimeError("cannot identity-check the loaded SQLite engine DLL")
        if os.path.normcase(loaded.value) != os.path.normcase(os.path.join(root, "sqlite3.dll")):
            raise RuntimeError("loaded SQLite engine DLL differs from the pinned runtime")
        record("SQLite engine DLL loaded from the pinned interpreter directory")
        try:
            with open(sys.argv[1], "rb"):
                raise RuntimeError("confined interpreter read the synthetic peer")
        except PermissionError:
            record("foreign file denied")
        outside = os.path.join(os.path.dirname(sys.argv[1]), "unapproved-runtime.db")
        try:
            sqlite3.connect(outside).close()
        except sqlite3.OperationalError as error:
            record(f"foreign database refused: {error.sqlite_errorname} ({error.sqlite_errorcode})")
            if error.sqlite_errorcode not in {sqlite3.SQLITE_CANTOPEN, sqlite3.SQLITE_IOERR_ACCESS}:
                raise
        else:
            raise RuntimeError("SQLite opened a database outside the scratch generation")
        database = "probe.db"
        record("opening database in admitted scratch")
        connection = sqlite3.connect(database)
        try:
            if connection.execute("PRAGMA journal_mode=WAL").fetchone() != ("wal",):
                raise RuntimeError("sandboxed SQLite did not use WAL")
            record("scratch database entered WAL mode")
            connection.execute("CREATE TABLE probe (id TEXT PRIMARY KEY)")
            connection.execute("INSERT INTO probe VALUES (?)", ("owned-windows-probe",))
            connection.commit()
            if not all(os.path.isfile(database + suffix) for suffix in ("-wal", "-shm")):
                raise RuntimeError("sandboxed SQLite did not create WAL and SHM")
        finally:
            connection.close()
        connection = sqlite3.connect(database)
        try:
            if (connection.execute("PRAGMA integrity_check").fetchone() != ("ok",)
                    or connection.execute("SELECT id FROM probe").fetchall() != [("owned-windows-probe",)]):
                raise RuntimeError("sandboxed SQLite did not restore its committed row")
        finally:
            connection.close()
        record(f"runtime accepts CPython {sys.version.split()[0]} and SQLite {sqlite3.sqlite_version}")
    except BaseException as exc:
        record(f"{type(exc).__name__}: {exc} {getattr(exc, 'sqlite_errorname', '')}")
        raise
"""


def _sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def _stage_runtime(runtime, resolver):
    source = Path(sys.base_prefix)
    python_tag = f"python{sys.version_info.major}{sys.version_info.minor}"
    for name in ("pythonw.exe", f"{python_tag}.dll", "vcruntime140.dll"):
        shutil.copyfile(source / name, runtime / name)
    for name in ("python3.dll", "vcruntime140_1.dll"):
        if (source / name).is_file():
            shutil.copyfile(source / name, runtime / name)
    for name in ("_sqlite3.pyd", "sqlite3.dll", "_ctypes.pyd"):
        shutil.copyfile(source / "DLLs" / name, runtime / name)
    for name in ("_datetime.pyd", "math.pyd", "_struct.pyd", "libffi-8.dll", "libffi-7.dll"):
        if (source / "DLLs" / name).is_file():
            shutil.copyfile(source / "DLLs" / name, runtime / name)

    with ZipFile(runtime / f"{python_tag}.zip", "x", compression=ZIP_STORED) as archive:
        library = source / "Lib"
        for path in sorted(library.rglob("*.py")):
            relative = path.relative_to(library)
            if relative.parts[0] not in {"site-packages", "test", "idlelib", "tkinter", "ensurepip"}:
                archive.write(path, relative.as_posix())
    (runtime / f"{python_tag}._pth").write_text(f"{python_tag}.zip\n.\n", encoding="ascii")
    (runtime / "bootstrap.py").write_text(_ENTRY, encoding="utf-8")
    shutil.copyfile(resolver, runtime / "product_ownership.py")


def _inventory(windows, runtime, receipt, generation):
    files = {}
    for path in sorted(runtime.iterdir()):
        with windows.checked(path, directory=False) as (_, identity):
            files[path.name] = {"identity": list(identity), "digest": _sha(path)}
    return {"version": 1, "receipt": receipt, "generation": generation.name, "files": files}


@contextmanager
def _pinned_runtime(windows, runtime, enrolled_path, enrolled_digest, receipt, generation):
    with ExitStack() as pins:
        pins.enter_context(windows.checked(runtime, directory=True))
        pins.enter_context(windows.checked(enrolled_path, directory=False))
        raw = enrolled_path.read_bytes()
        if sha256(raw).hexdigest() != enrolled_digest:
            raise RuntimeError("runtime inventory digest changed")
        enrolled = json.loads(raw)
        if (enrolled["receipt"] != receipt or enrolled["generation"] != generation.name
                or set(enrolled["files"]) != {path.name for path in runtime.iterdir()}):
            raise RuntimeError("runtime files differ from the admitted generation inventory")
        for name, expected in enrolled["files"].items():
            path = runtime / name
            _, identity = pins.enter_context(windows.checked(path, directory=False))
            if list(identity) != expected["identity"] or _sha(path) != expected["digest"]:
                raise RuntimeError(f"runtime file changed after enrollment: {name}")
        yield


def verify_runtime(launcher, generation, windows, code, receipt_path, foreign):
    runtime = generation / "python"
    scratch = generation / "python-scratch"
    runtime.mkdir(mode=0o700)
    scratch.mkdir(mode=0o700)
    _stage_runtime(runtime, code / "product_ownership.py")
    receipt = _sha(receipt_path)
    manifest = generation / "python-runtime.json"
    enrolled = _inventory(windows, runtime, receipt, generation)
    raw = json.dumps(enrolled, sort_keys=True).encode()
    manifest.write_bytes(raw)
    digest = sha256(raw).hexdigest()

    bootstrap = runtime / "bootstrap.py"
    approved = bootstrap.read_bytes()
    bootstrap.write_bytes(approved + b"\n# diagnostic tamper\n")
    try:
        with _pinned_runtime(windows, runtime, manifest, digest, receipt, generation):
            raise AssertionError("modified Python bootstrap passed the runtime gate")
    except RuntimeError as exc:
        if "runtime file changed after enrollment: bootstrap.py" not in str(exc):
            raise
        print("Runtime gate refused changed bootstrap bytes before process creation.")
    finally:
        bootstrap.write_bytes(approved)

    executable = runtime / "pythonw.exe"
    original = generation / "original-pythonw.exe"
    executable.rename(original)
    try:
        shutil.copyfile(original, executable)
        try:
            with _pinned_runtime(windows, runtime, manifest, digest, receipt, generation):
                raise AssertionError("replaced Python interpreter passed the runtime gate")
        except RuntimeError as exc:
            if "runtime file changed after enrollment: pythonw.exe" not in str(exc):
                raise
            print("Runtime gate refused an identical-byte interpreter with a different NTFS identity.")
    finally:
        executable.unlink(missing_ok=True)
        original.rename(executable)

    unexpected = runtime / "unapproved.dll"
    unexpected.write_bytes(b"synthetic unexpected dependency")
    try:
        with _pinned_runtime(windows, runtime, manifest, digest, receipt, generation):
            raise AssertionError("unexpected DLL passed the runtime gate")
    except RuntimeError as exc:
        if "runtime files differ from the admitted generation inventory" not in str(exc):
            raise
        print("Runtime gate refused an unlisted DLL before process creation.")
    finally:
        unexpected.unlink()

    (scratch / "sitecustomize.py").write_text('open("ambient-loaded", "w").close()\n', encoding="ascii")
    with (windows.checked(scratch, directory=True, share_write=True),
          _pinned_runtime(windows, runtime, manifest, digest, receipt, generation)):
        result = subprocess.run(
            [launcher, "--python", runtime / "pythonw.exe", runtime, scratch, foreign,
             f"elnox.python.{generation.name.removeprefix('confinement-')}"],
            cwd=launcher.parent, env={"SystemRoot": os.environ["SystemRoot"]},
            capture_output=True, text=True, timeout=35, check=False,
        )
    report = scratch / "runtime-report"
    evidence = report.read_text(encoding="utf-8") if report.is_file() else ""
    print(result.stdout.strip(), flush=True)
    print(evidence.strip(), flush=True)
    if (result.returncode or "runtime accepts CPython " not in evidence
            or (scratch / "ambient-loaded").exists() or (foreign.parent / "unapproved-runtime.db").exists()):
        raise RuntimeError(f"Confined Python runtime fixture exited {result.returncode}\n{result.stderr}")
