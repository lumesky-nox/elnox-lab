"""Stage a receipt-bound CPython diagnostic for the disposable Windows lane."""

import argparse
from contextlib import ExitStack, contextmanager
from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tomllib
from urllib.request import urlopen
from zipfile import ZIP_STORED, ZipFile


_RUNNER_INVENTORY = Path(__file__).with_name("windows_gateway_runtime_sources.txt")
_CANONICAL_SOURCES = frozenset({
    "elnox_gateway.py", "elnox_windows_epoch.py", "elnox_windows_provider.py", "elnox_windows_session_wire.py",
    "gateway/__init__.py", "gateway/run_api.py",
    "gateway/run_runtime.py",
    "gateway/runtime_bootstrap.py", "gateway/windows_proactor_accept.py",
    "agent/__init__.py", "agent/jiter_preload.py", "agent/provider_registry.py",
    "gateway/drain_control.py", "gateway/memory_status.py", "gateway/run_idle_exit.py", "gateway/session_authorities.py",
    "gateway/session_contract.py",
    "hermes_cli/__init__.py", "hermes_cli/_startup_fast.py", "hermes_cli/browser_credential.py",
    "hermes_cli/release_channels.py", "hermes_cli/steward.py", "hermes_cli/update_channel.py",
    "hermes_cli/version_info.py", "hermes_cli/web_session_sockets.py",
    "hermes_cli/web_server_boundary.py",
    "hermes_cli/dashboard_auth/__init__.py", "hermes_cli/dashboard_auth/base.py",
    "hermes_cli/dashboard_auth/native_http.py", "hermes_cli/dashboard_auth/registry.py",
    "hermes_constants.py", "hermes_yaml.py", "persistence/__init__.py", "persistence/core/__init__.py",
    "persistence/core/aio.py", "persistence/core/artifacts.py", "persistence/core/capabilities.py",
    "persistence/core/context.py", "persistence/core/conventions.py", "persistence/core/errors.py",
    "persistence/core/fences.py", "persistence/core/health.py", "persistence/core/identity.py",
    "persistence/gateway/__init__.py", "persistence/gateway/routing.py",
    "persistence/housekeeping/__init__.py", "persistence/housekeeping/profile_identity.py",
    "pm/__init__.py", "pm/environments.py", "pm/paths.py",
    "utils/__init__.py", "utils/env.py", "utils/files.py", "utils/urls.py",
}) | frozenset(_RUNNER_INVENTORY.read_text(encoding="ascii").splitlines())
_CANONICAL_ARCHIVE = "canonical-source.zip"
_RUNTIME_PACKAGES = frozenset({
    "anyio", "certifi", "click", "colorama", "h11", "httpcore", "httpx", "idna", "markdown-it-py", "mdurl",
    "pygments", "python-dotenv", "rich", "ruamel-yaml", "starlette", "typing-extensions", "tzdata", "uvicorn", "websockets",
})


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
        source_archive = os.path.join(root, "canonical-source.zip")
        expected = [os.path.join(root, archive), root, source_archive]
        expected.extend(os.path.join(root, wheel) for wheel in sorted(APPROVED_HTTP_WHEELS.values()))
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
        if len(sys.argv) in {6, 8} and sys.argv[5] in {"listener", "iocp", "asgi", "epoch"}:
            import msvcrt
            from contextlib import ExitStack
            import windows_listener_probe

            expected_listener = os.path.join(root, "windows_listener_probe.py")
            if os.path.normcase(windows_listener_probe.__spec__.origin) != os.path.normcase(expected_listener):
                raise RuntimeError("listener code loaded outside the pinned runtime")
            writer = msvcrt.open_osfhandle(int(sys.argv[2]), os.O_WRONLY | os.O_BINARY)
            reader = msvcrt.open_osfhandle(int(sys.argv[3]), os.O_RDONLY | os.O_BINARY)
            with ExitStack() as stack:
                request = stack.enter_context(os.fdopen(writer, "wb", buffering=0))
                reply = stack.enter_context(os.fdopen(reader, "rb", buffering=0))
                storage = None
                if len(sys.argv) == 8 and sys.argv[5] == "epoch":
                    write_fd = msvcrt.open_osfhandle(int(sys.argv[6]), os.O_WRONLY | os.O_BINARY)
                    write = stack.enter_context(os.fdopen(write_fd, "wb", buffering=0))
                    read_fd = msvcrt.open_osfhandle(int(sys.argv[7]), os.O_RDONLY | os.O_BINARY)
                    read = stack.enter_context(os.fdopen(read_fd, "rb", buffering=0))
                    storage = (read, write)
                if (sys.argv[5] == "epoch") != (storage is not None):
                    raise RuntimeError("confined session runtime requires its private storage pipes")
                windows_listener_probe.verify(request, reply, sys.argv[4], record, mode=sys.argv[5],
                                              installation=APPROVED_INSTALLATION, storage=storage)
            raise SystemExit(0)
        if len(sys.argv) != 5:
            raise RuntimeError("confined Python did not receive the two inherited provider handles")
        import msvcrt
        import elnox_windows_provider

        expected_client = os.path.join(source_archive, "elnox_windows_provider.py")
        if os.path.normcase(elnox_windows_provider.__spec__.origin) != os.path.normcase(expected_client):
            raise RuntimeError("worker provider client loaded outside the pinned canonical archive")
        writer = msvcrt.open_osfhandle(int(sys.argv[2]), os.O_WRONLY | os.O_BINARY)
        reader = msvcrt.open_osfhandle(int(sys.argv[3]), os.O_RDONLY | os.O_BINARY)
        with os.fdopen(writer, "wb", buffering=0) as request, os.fdopen(reader, "rb", buffering=0) as reply:
            stream = elnox_windows_provider.ProviderStream(request, reply, sys.argv[4])
            stream.start(b"Fenko streaming fixture")
            if tuple(stream.chunks()) != (b"first", b" second", b" third"):
                raise RuntimeError("confined Python observed the wrong provider chunk sequence")
        record("confined CPython streamed through its inherited provider handles")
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
        import elnox_gateway
        from gateway import run_api, run_runtime, runtime_bootstrap, windows_proactor_accept
        for module in (elnox_gateway, run_api, run_runtime, runtime_bootstrap, windows_proactor_accept):
            expected_origin = os.path.join(source_archive, *module.__name__.split(".")) + ".py"
            if os.path.normcase(module.__spec__.origin) != os.path.normcase(expected_origin):
                raise RuntimeError(f"unexpected origin for canonical module {module.__name__}")
        if os.path.exists("ambient-loaded") or "site" in sys.modules:
            raise RuntimeError("canonical imports escaped the closed search path")
        record("pinned canonical gateway API, lifecycle and ticket modules imported")
        from types import SimpleNamespace
        import h11
        import starlette
        from starlette.applications import Starlette
        import uvicorn

        for module in (h11, starlette, uvicorn):
            expected_origin = os.path.join(root, APPROVED_HTTP_WHEELS[module.__name__], module.__name__, "__init__.py")
            if os.path.normcase(module.__spec__.origin) != os.path.normcase(expected_origin):
                raise RuntimeError(f"unexpected origin for HTTP dependency {module.__name__}")
        boundary = SimpleNamespace(state=SimpleNamespace())
        application = run_api.GatewayRuntimeAPI(Starlette(), SimpleNamespace(), boundary)
        server = uvicorn.Config(application, http="h11", ws="none", lifespan="off", log_config=None,
                                proxy_headers=False, access_log=False)
        server.load()
        if not server.loaded:
            raise RuntimeError("canonical ASGI HTTP configuration did not load")
        record("confined canonical ASGI wrapper loaded with pinned Starlette, Uvicorn and h11")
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
    except Exception as exc:
        record(f"{type(exc).__name__}: {exc} {getattr(exc, 'sqlite_errorname', '')}")
        if len(sys.argv) >= 6 and sys.argv[5] == "epoch":
            import traceback

            traceback.print_exc(file=report)
        raise
"""


def _sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def _locked_wheels(lock):
    with lock.open("rb") as stream:
        packages = tomllib.load(stream)["package"]
    result = {}
    for package in packages:
        name = package["name"]
        if name not in _RUNTIME_PACKAGES:
            continue
        wheels = [item for item in package["wheels"] if item["url"].endswith(("-py3-none-any.whl", "-py2.py3-none-any.whl"))]
        if name in result or len(wheels) != 1 or not wheels[0]["url"].startswith("https://files.pythonhosted.org/"):
            raise RuntimeError(f"ambiguous runtime wheel in uv.lock: {name}")
        result[name] = wheels[0]
    if result.keys() != _RUNTIME_PACKAGES:
        raise RuntimeError("uv.lock does not identify the complete diagnostic wheel set")
    return result


def prepare_wheels(lock, output):
    output.mkdir()
    for wheel in _locked_wheels(lock).values():
        filename = wheel["url"].rsplit("/", 1)[1]
        with urlopen(wheel["url"], timeout=20) as response:
            archive = response.read(wheel["size"] + 1)
        if len(archive) != wheel["size"] or "sha256:" + sha256(archive).hexdigest() != wheel["hash"]:
            raise RuntimeError(f"runtime wheel differs from uv.lock: {filename}")
        (output / filename).write_bytes(archive)


def _stage_wheels(runtime, wheelhouse, lock):
    names = {}
    for name, wheel in _locked_wheels(lock).items():
        filename = wheel["url"].rsplit("/", 1)[1]
        source = wheelhouse / filename
        target = runtime / filename
        if source.stat().st_size != wheel["size"] or "sha256:" + _sha(source) != wheel["hash"]:
            raise RuntimeError(f"staged runtime wheel differs from uv.lock: {filename}")
        if name == "ruamel-yaml":
            # zipimport needs an explicit directory for this namespace package.
            with ZipFile(source) as original, ZipFile(target, "x", compression=ZIP_STORED) as admitted:
                admitted.writestr("ruamel/", b"")
                for member in original.infolist():
                    if member.filename != "ruamel/":
                        admitted.writestr(member.filename, original.read(member))
        else:
            shutil.copyfile(source, target)
            if _sha(target) != wheel["hash"].removeprefix("sha256:"):
                raise RuntimeError(f"runtime wheel changed during staging: {filename}")
        names[name] = filename
    return names


def _stage_runtime(runtime, resolver, canonical, installation):
    source = Path(sys.base_prefix)
    python_tag = f"python{sys.version_info.major}{sys.version_info.minor}"
    for name in ("pythonw.exe", f"{python_tag}.dll", "vcruntime140.dll"):
        shutil.copyfile(source / name, runtime / name)
    for name in ("python3.dll", "vcruntime140_1.dll"):
        if (source / name).is_file():
            shutil.copyfile(source / name, runtime / name)
    for name in ("_sqlite3.pyd", "sqlite3.dll", "_ctypes.pyd", "_socket.pyd", "select.pyd", "_overlapped.pyd"):
        shutil.copyfile(source / "DLLs" / name, runtime / name)
    for name in ("_datetime.pyd", "math.pyd", "_struct.pyd", "libffi-8.dll", "libffi-7.dll",
                 "_asyncio.pyd", "_queue.pyd", "_hashlib.pyd", "_ssl.pyd", "libcrypto-3.dll", "libssl-3.dll",
                 "zlib.pyd", "_multiprocessing.pyd", "_bz2.pyd", "_decimal.pyd", "_lzma.pyd", "_uuid.pyd", "_zoneinfo.pyd",
                 "unicodedata.pyd"):
        if (source / "DLLs" / name).is_file():
            shutil.copyfile(source / "DLLs" / name, runtime / name)

    with ZipFile(runtime / f"{python_tag}.zip", "x", compression=ZIP_STORED) as archive:
        library = source / "Lib"
        for path in sorted(library.rglob("*.py")):
            relative = path.relative_to(library)
            if relative.parts[0] not in {"site-packages", "test", "idlelib", "tkinter", "ensurepip"}:
                archive.write(path, relative.as_posix())
    source_archive, source_digest, wheelhouse, lock = canonical
    shutil.copyfile(source_archive, runtime / _CANONICAL_ARCHIVE)
    archive_path = runtime / _CANONICAL_ARCHIVE
    if _sha(archive_path) != source_digest:
        raise RuntimeError("canonical source archive differs from its build digest")
    with ZipFile(archive_path) as archive:
        members = [member.filename for member in archive.infolist() if not member.is_dir()]
        if len(members) != len(_CANONICAL_SOURCES) or set(members) != _CANONICAL_SOURCES:
            raise RuntimeError("canonical archive contains an unexpected source member")
    wheels = _stage_wheels(runtime, wheelhouse, lock)
    search = [f"{python_tag}.zip", ".", _CANONICAL_ARCHIVE, *sorted(wheels.values())]
    (runtime / f"{python_tag}._pth").write_text("\n".join(search) + "\n", encoding="ascii")
    prelude = f"APPROVED_HTTP_WHEELS = {wheels!r}\nAPPROVED_INSTALLATION = {installation!r}\n"
    (runtime / "bootstrap.py").write_text(prelude + _ENTRY, encoding="utf-8")
    for name in ("windows_listener_probe.py", "windows_iocp_probe.py", "windows_asgi_probe.py", "windows_diagnostic_socket.py"):
        shutil.copyfile(Path(__file__).resolve().with_name(name), runtime / name)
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


def _reject_changed_file(windows, runtime, manifest, digest, receipt, generation, name):
    checked = runtime / name
    approved = checked.read_bytes()
    checked.write_bytes(approved + b"\n# diagnostic tamper\n")
    try:
        with _pinned_runtime(windows, runtime, manifest, digest, receipt, generation):
            raise AssertionError(f"modified {name} passed the runtime gate")
    except RuntimeError as exc:
        if f"runtime file changed after enrollment: {name}" not in str(exc):
            raise
        print(f"Runtime gate refused changed {name} bytes before process creation.")
    finally:
        checked.write_bytes(approved)


def verify_runtime(launcher, generation, windows, code, receipt_path, foreign, canonical, provider_fixture, listener_fixture,
                   epoch_fixture=None):
    runtime = generation / "python"
    scratch = generation / "python-scratch"
    runtime.mkdir(mode=0o700)
    scratch.mkdir(mode=0o700)
    identity = json.loads(receipt_path.read_bytes())["installation_id"]
    _stage_runtime(runtime, code / "product_ownership.py", canonical, identity)
    receipt = _sha(receipt_path)
    manifest = generation / "python-runtime.json"
    enrolled = _inventory(windows, runtime, receipt, generation)
    raw = json.dumps(enrolled, sort_keys=True).encode()
    manifest.write_bytes(raw)
    digest = sha256(raw).hexdigest()

    starlette = next(runtime.glob("starlette-*.whl"))
    for name in ("bootstrap.py", _CANONICAL_ARCHIVE, starlette.name):
        _reject_changed_file(windows, runtime, manifest, digest, receipt, generation, name)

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
    (scratch / "elnox_gateway.py").write_text('open("ambient-loaded", "w").close()\n', encoding="ascii")
    (scratch / "starlette.py").write_text('open("ambient-loaded", "w").close()\n', encoding="ascii")
    with (windows.checked(scratch, directory=True, share_write=True),
          _pinned_runtime(windows, runtime, manifest, digest, receipt, generation),
          provider_fixture() as (port, proof, served)):
        result = subprocess.run(
            [launcher, "--python-stream", runtime / "pythonw.exe", runtime, scratch, foreign,
             f"elnox.python.{generation.name.removeprefix('confinement-')}", str(port), proof],
            cwd=launcher.parent, env={"SystemRoot": os.environ["SystemRoot"]},
            capture_output=True, text=True, timeout=35, check=False,
        )
    report = scratch / "runtime-report"
    evidence = report.read_text(encoding="utf-8") if report.is_file() else ""
    print(result.stdout.strip(), flush=True)
    print(evidence.strip(), flush=True)
    if (result.returncode or "runtime accepts CPython " not in evidence
            or "confined CPython streamed through its inherited provider handles" not in evidence
            or "pinned canonical gateway API, lifecycle and ticket modules imported" not in evidence
            or "confined canonical ASGI wrapper loaded" not in evidence
            or (scratch / "ambient-loaded").exists() or (foreign.parent / "unapproved-runtime.db").exists()):
        raise RuntimeError(f"Confined Python runtime fixture exited {result.returncode}\n{result.stderr}")
    served.result()
    with _pinned_runtime(windows, runtime, manifest, digest, receipt, generation):
        roles = ("pythonw.exe", "_sqlite3.pyd", "sqlite3.dll", _CANONICAL_ARCHIVE)
        pinned_hashes = " ".join(f"{name}={enrolled['files'][name]['digest']}" for name in roles)
        print(f"Verified confined Windows runtime input hashes manifest={digest} {pinned_hashes}", flush=True)
        listener_fixture(launcher, runtime, generation, windows, foreign, identity)
        if epoch_fixture is not None:
            epoch_fixture(launcher, runtime, generation, windows, foreign, identity)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Prepare the locked pure wheels for the native ASGI import fixture.")
    parser.add_argument("lock", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--source-archive", type=Path)
    options = parser.parse_args()
    prepare_wheels(options.lock, options.output)
    if options.source_archive:
        subprocess.run(["git", "archive", "--format=zip", "-0", f"--output={options.source_archive}", "HEAD", "--",
                        *sorted(_CANONICAL_SOURCES)], cwd=options.lock.resolve().parent, check=True, timeout=20)
