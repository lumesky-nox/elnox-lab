"""Native, non-activating loader inspection for a verified runtime rehearsal."""

import os
from pathlib import Path
import re
import subprocess

from . import runtime, runtime_inputs, source
from .runtime_archive import materialize
from .staging import private_stage


_ELF_SYSTEM = {
    "libc.so.6", "libdl.so.2", "libm.so.6", "libpthread.so.0", "librt.so.1", "libutil.so.1",
    "libgcc_s.so.1", "ld-linux-x86-64.so.2", "ld-linux-aarch64.so.1",
}
_SYSTEM_DLLS = {
    "advapi32.dll", "bcrypt.dll", "bcryptprimitives.dll", "cabinet.dll", "combase.dll", "crypt32.dll",
    "gdi32.dll", "iphlpapi.dll", "kernel32.dll", "kernelbase.dll", "msvcrt.dll", "ncrypt.dll", "ntdll.dll",
    "ole32.dll", "oleaut32.dll", "propsys.dll", "psapi.dll", "rpcrt4.dll", "secur32.dll", "shell32.dll",
    "shlwapi.dll", "ucrtbase.dll", "user32.dll", "version.dll", "winmm.dll", "winspool.drv", "ws2_32.dll",
}


_PROBE = r"""
import importlib
import json
import os
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
dependencies = json.loads(sys.argv[2])
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
assert 'site' not in sys.modules
assert Path(sys.executable).resolve().is_relative_to(root)
assert all(Path(entry).resolve().is_relative_to(root) for entry in sys.path)

_dll_directories = []
if sys.platform == 'win32':
    import ctypes
    from ctypes import wintypes
    kernel = ctypes.WinDLL("kernel32.dll", winmode=0x800)
    if not kernel.SetDefaultDllDirectories(0x200 | 0x800 | 0x400):
        raise RuntimeError("could not restrict DLL search to the verified roots and System32")
    _dll_directories.append(os.add_dll_directory(str(root / "python/DLLs")))

for name in dependencies:
    sys.path.append(str(root / "dependencies" / name))

import sqlite3
import ssl
import ctypes
import _sqlite3

origins = {}
for name, module in dependencies.items():
    imported = importlib.import_module(module)
    path = Path(imported.__spec__.origin).resolve()
    if not path.is_relative_to(root / "dependencies" / name):
        raise RuntimeError("wheel import escaped its verified directory: " + module)
    origins[module] = path.relative_to(root).as_posix()

for module in list(sys.modules.values()):
    origin = getattr(getattr(module, "__spec__", None), "origin", None)
    if origin and origin not in ("built-in", "frozen") and not Path(origin).resolve().is_relative_to(root):
        raise RuntimeError("import resolved to an undeclared location")

if sys.platform == 'win32':
    kernel.GetModuleHandleW.argtypes = (wintypes.LPCWSTR,)
    kernel.GetModuleHandleW.restype = wintypes.HMODULE
    kernel.GetModuleFileNameW.argtypes = (wintypes.HMODULE, wintypes.LPWSTR, wintypes.DWORD)
    handle = kernel.GetModuleHandleW("sqlite3.dll")
    value = ctypes.create_unicode_buffer(32768)
    if not handle or not 0 < kernel.GetModuleFileNameW(handle, value, len(value)) < len(value):
        raise RuntimeError("SQLite DLL identity is unavailable")
    if Path(value.value).resolve() != (root / "python/DLLs/sqlite3.dll").resolve():
        raise RuntimeError("SQLite resolved outside the pinned diagnostic library")
    sqlite_origin = "python/DLLs/sqlite3.dll"
else:
    if _sqlite3.__spec__.origin != "built-in":
        raise RuntimeError("SQLite was expected inside the pinned interpreter")
    sqlite_origin = "built-in"

with sqlite3.connect(":memory:") as connection:
    sqlite_source_id = connection.execute("select sqlite_source_id()").fetchone()[0]

print(json.dumps({"python": ".".join(map(str, sys.version_info[:3])),
                  "origins": origins, "sqlite_version": sqlite3.sqlite_version,
                  "sqlite_source_id": sqlite_source_id, "sqlite_origin": sqlite_origin,
                  "openssl_version": ssl.OPENSSL_VERSION}, sort_keys=True))
"""


def _tool(*args: str) -> str:
    result = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", check=False, timeout=25)
    if result.returncode:
        raise source.DistributionRefusal(f"native binary inspection failed ({Path(args[0]).name})")
    return result.stdout


def _windows_imports(manifest: dict) -> dict:
    local = {Path(name).name.casefold() for name in manifest["native"]}
    system = Path(os.environ["SystemRoot"]) / "System32"
    result = {name: record["imports"] for name, record in manifest["native"].items()}
    for imports in result.values():
        for name in imports:
            if name in local or name.startswith(("api-ms-win-", "ext-ms-win-")):
                continue
            if name not in _SYSTEM_DLLS or not (system / name).is_file():
                raise source.DistributionRefusal(f"PE import has an undeclared DLL location: {name}")
    return result


def _elf(root: Path, name: str, local: set[str]) -> dict:
    path = str(root / name)
    dynamic = _tool("/usr/bin/readelf", "-dW", path)
    deps = re.findall(r"\(NEEDED\).*?\[([^\]]+)\]", dynamic)
    paths = re.findall(r"\((?:RPATH|RUNPATH)\).*?\[([^\]]+)\]", dynamic)
    for item in [part for value in paths for part in value.split(":")]:
        if not item.startswith("$ORIGIN") or not (root / name).parent.joinpath(
                item.removeprefix("$ORIGIN").lstrip("/")).resolve().is_relative_to(root / "python"):
            raise source.DistributionRefusal(f"ELF loader path escapes the runtime: {name}")
    for dep in set(deps) - _ELF_SYSTEM - local:
        path = (root / name).parent / dep.removeprefix("$ORIGIN/")
        if not dep.startswith("$ORIGIN/") or not path.resolve().is_relative_to(root / "python") or not path.is_file():
            raise source.DistributionRefusal(f"ELF image imports an undeclared native library: {name}: {dep}")
    headers = _tool("/usr/bin/readelf", "-lW", path)
    loaders = re.findall(r"Requesting program interpreter: ([^\]]+)\]", headers)
    if any(Path(loader).name not in _ELF_SYSTEM or not Path(loader).is_file()
           or not str(Path(loader).resolve()).startswith(("/usr/lib/", "/lib/")) for loader in loaders):
        raise source.DistributionRefusal("required ELF system loader is unavailable")
    versions = _tool("/usr/bin/readelf", "-VW", path)
    abi = [tuple(int(part) for part in item.split(".")) for item in re.findall(r"Name: GLIBC_(\d+(?:\.\d+)+)", versions)]
    required = max(abi, default=())
    glibc = os.confstr("CS_GNU_LIBC_VERSION").removeprefix("glibc ")
    host = tuple(int(part) for part in glibc.split("."))
    if required > host:
        raise source.DistributionRefusal(f"ELF image requires a newer glibc version: {name}")
    return {"dependencies": sorted(deps), "search_paths": paths, "loaders": loaders,
            "glibc_required": ".".join(map(str, required)), "glibc_host": glibc}


def _mach_path(root: Path, name: str, raw: str) -> Path:
    token, sep, relative = raw.partition("/")
    bases = {"@loader_path": (root / name).parent, "@executable_path": root / "python/bin"}
    if not sep or token not in bases:
        raise source.DistributionRefusal(f"unexpected Mach-O loader path: {name}: {raw}")
    resolved = (bases[token] / relative).resolve()
    if not resolved.is_relative_to(root / "python"):
        raise source.DistributionRefusal(f"Mach-O loader path escapes the runtime: {name}: {raw}")
    return resolved


def _macos(root: Path, name: str, local: set[str]) -> dict:
    path = str(root / name)
    deps = [line.strip().split(" (", 1)[0] for line in _tool("/usr/bin/otool", "-L", path).splitlines()[1:]
            if line.strip()]
    search = re.findall(r"\bpath (\S+) \(offset \d+\)", _tool("/usr/bin/otool", "-l", path))
    search_dirs = [_mach_path(root, name, item) for item in search]
    for dep in deps:
        if dep.startswith(("/usr/lib/", "/System/Library/")):
            continue
        if (dep.startswith("@rpath/") and dep.removeprefix("@rpath/") in local
                and any((base / Path(dep).name).is_file() for base in search_dirs)):
            continue
        if dep.startswith(("@loader_path/", "@executable_path/")):
            if _mach_path(root, name, dep).is_file():
                continue
        if dep.startswith("@rpath/") and Path(dep).name == Path(name).name:
            continue  # A dylib's own install name.
        raise source.DistributionRefusal(f"Mach-O image imports an undeclared library: {name}: {dep}")
    return {"dependencies": sorted(deps), "search_paths": search}


def run(verified: runtime.RuntimePackage, pin: str) -> dict:
    import json

    manifest = verified.manifest
    target = manifest["target"]
    if source.host_target() != target:
        raise source.DistributionRefusal("runtime target differs from the native verification host")
    with private_stage([]) as root:
        materialize(verified.files, root)
        system = target.split("-", 1)[0]
        if system == "win32":
            dependencies = _windows_imports(manifest)
        else:
            local = {Path(name).name for name in manifest["native"]}
            inspect = _macos if system == "darwin" else _elf
            dependencies = {name: inspect(root, name, local) for name in manifest["native"]}
        env = {name: os.environ[name] for name in ("SystemRoot", "WINDIR") if name in os.environ}
        env.update(PATH="", TMPDIR=str(root), TEMP=str(root), TMP=str(root))
        binary = root / manifest["interpreter"]["path"]
        child = subprocess.run([str(binary), "-I", "-S", "-B", "-c", _PROBE, str(root),
                                json.dumps(runtime_inputs.IMPORTS)], env=env, cwd=root, text=True,
                               capture_output=True, check=False, timeout=45)
        if child.returncode:
            raise source.DistributionRefusal(f"verified interpreter could not start or load its imports: {child.stderr.strip()}")
        result = json.loads(child.stdout)
    if result["python"] != manifest["interpreter"]["version"].split("+", 1)[0]:
        raise source.DistributionRefusal("observed Python version differs from the locked interpreter")
    return {"schema": 1, "product": "elnox", "target": target, "result": "passed",
            "activation": "unavailable", "runtime_manifest_sha256": pin, "native_dependencies": dependencies,
            "observed": result}
