"""Select the reviewed interpreter and pure-wheel payload from pinned inputs."""

from email.parser import BytesParser
import io
import posixpath
import stat
import tarfile
from zipfile import ZipFile

from .runtime_archive import MAX_MEMBERS, MAX_OUTPUT, MIB, Member, check_names, safe_name
from .runtime_inputs import Artifact
from .source import DistributionRefusal


_WIN_EXTENSIONS = frozenset({
    "_asyncio", "_bz2", "_ctypes", "_decimal", "_elementtree", "_hashlib", "_lzma", "_multiprocessing",
    "_overlapped", "_queue", "_socket", "_sqlite3", "_ssl", "_uuid", "_wmi", "_zoneinfo", "_zstd",
    "pyexpat", "select", "unicodedata", "winsound",
})
_WIN_ROOT_LIBRARIES = frozenset({"python3.dll", "vcruntime140.dll", "vcruntime140_1.dll"})
_WIN_DLLS = frozenset({"libcrypto-3-x64.dll", "libssl-3-x64.dll", "libffi-8.dll", "sqlite3.dll", "zlib1.dll"})
_OMITTED = frozenset({"site-packages", "test", "tests", "idlelib", "tkinter", "turtledemo", "ensurepip", "__pycache__"})
_NOTICE = ("license", "licence", "copying", "notice")


def python_layout(version: str, target: str) -> tuple[str, str, str]:
    minor = ".".join(version.split(".")[:2])
    if target == "win32-x64":
        return "python/python.exe", "python/Lib", "python/LICENSE.txt"
    return f"python/bin/python{minor}", f"python/lib/python{minor}", f"python/lib/python{minor}/LICENSE.txt"


def permitted_native(version: str, target: str) -> set[str]:
    binary, _, _ = python_layout(version, target)
    minor = ".".join(version.split(".")[:2])
    if target == "win32-x64":
        return {binary, f"python/python{minor.replace('.', '')}.dll",
                *(f"python/{item}" for item in _WIN_ROOT_LIBRARIES),
                *(f"python/DLLs/{item}.pyd" for item in _WIN_EXTENSIONS),
                *(f"python/DLLs/{item}" for item in _WIN_DLLS)}
    library = f"libpython{minor}.dylib" if target.startswith("darwin-") else f"libpython{minor}.so.1.0"
    selected = {binary, f"python/lib/{library}"}
    if target.startswith("linux-"):
        selected.add("python/lib/libpython3.so")
    return selected


def _stdlib_file(name: str, stdlib: str) -> bool:
    if not name.startswith(stdlib + "/"):
        return False
    suffix = name.removeprefix(stdlib + "/").split("/")
    return not (set(suffix) & (_OMITTED | {"lib-dynload"})) and name.endswith((".py", ".txt"))


def allowed_python_file(name: str, version: str, target: str) -> bool:
    _, stdlib, license_name = python_layout(version, target)
    return name in {license_name, f"{stdlib}/lib-dynload/.empty"} or _stdlib_file(name, stdlib)


def allowed_wheel_file(name: str) -> bool:
    return (not name.lower().endswith((".so", ".pyd", ".dll", ".dylib", ".exe", ".pth", ".pyc"))
            and not any(part.endswith(".data") for part in name.split("/")))


def python_payload(data: bytes, version: str, target: str) -> dict[str, Member]:
    binary, stdlib, license_name = python_layout(version, target)
    allowed_native = permitted_native(version, target)
    landmark = f"{stdlib}/lib-dynload/.empty"
    files: dict[str, Member] = {}
    seen = set()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        for item in archive:
            name = item.name
            if (name in seen or len(seen) >= MAX_MEMBERS or
                    (name != "python" and not name.startswith("python/"))):
                raise DistributionRefusal("unexpected or duplicate interpreter archive member")
            seen.add(name)
            if item.issym() or item.islnk():
                base = posixpath.dirname(name) if item.issym() else ""
                linked = posixpath.normpath(posixpath.join(base, item.linkname))
                if not linked.startswith("python/") or name in allowed_native:
                    raise DistributionRefusal("redirected interpreter archive member")
                continue  # Only real files are published in this diagnostic layout.
            if item.isdir():
                continue
            if (not item.isfile() or item.size > MAX_OUTPUT or "\\" in name
                    or any(part in {"", ".", ".."} for part in name.split("/"))):
                raise DistributionRefusal("interpreter archive contains an unsafe object")
            if name not in allowed_native and name not in {license_name, landmark} and not _stdlib_file(name, stdlib):
                continue
            safe_name(name)
            stream = archive.extractfile(item)
            if stream is None:
                raise DistributionRefusal("interpreter archive file is unavailable")
            with stream:
                files[name] = Member(stream.read(), name in allowed_native)
    required = {binary, license_name, f"{stdlib}/encodings/__init__.py", f"{stdlib}/sqlite3/__init__.py"}
    if target == "win32-x64":
        required.update(f"python/DLLs/{name}" for name in ("_sqlite3.pyd", "sqlite3.dll", "_ssl.pyd", "_ctypes.pyd"))
    if not required.issubset(files) or b"PYTHON SOFTWARE FOUNDATION" not in files[license_name].data.upper():
        raise DistributionRefusal("interpreter, native extension or CPython license is missing")
    check_names(files)
    return files


def _is_notice(name: str) -> bool:
    return any(name.rsplit("/", 1)[-1].casefold().startswith(prefix) for prefix in _NOTICE)


def wheel_payload(data: bytes, locked: Artifact) -> tuple[dict[str, Member], dict]:
    files = {}
    with ZipFile(io.BytesIO(data)) as wheel:
        items = wheel.infolist()
        if len(items) > 5000 or sum(item.file_size for item in items) > 20 * MIB:
            raise DistributionRefusal("locked wheel exceeds the diagnostic limits")
        check_names([item.filename for item in items if not item.is_dir()])
        for item in items:
            name = item.filename.rstrip("/")
            safe_name(name)
            kind = stat.S_IFMT(item.external_attr >> 16)
            if item.is_dir() and kind in {0, stat.S_IFDIR}:
                continue
            if item.orig_filename != item.filename or kind not in {0, stat.S_IFREG} or not allowed_wheel_file(name):
                raise DistributionRefusal(f"unexpected native code or installation hook in {locked.name}")
            contents = wheel.read(item)
            if contents.startswith((b"MZ", b"\x7fELF", b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe")):
                raise DistributionRefusal(f"unexpected binary image in the pure wheel {locked.name}")
            files[f"dependencies/{locked.name}/{name}"] = Member(contents)
    report = wheel_notice(files, locked)
    return files, report


def wheel_notice(files: dict[str, Member], locked: Artifact) -> dict:
    metadata = [name for name in files if name.endswith(".dist-info/METADATA")]
    if len(metadata) != 1:
        raise DistributionRefusal(f"ambiguous METADATA for {locked.name}")
    message = BytesParser().parsebytes(files[metadata[0]].data)
    name = str(message.get("Name", "")).lower().replace("_", "-").replace(".", "-")
    if name != locked.name or message.get("Version") != locked.version:
        raise DistributionRefusal(f"locked wheel identity differs from METADATA for {locked.name}")
    notices = sorted(name for name, item in files.items() if _is_notice(name) and item.data.strip())
    if not notices:
        raise DistributionRefusal(f"locked wheel has no bundled notice for {locked.name}")
    return {"name": locked.name, "version": locked.version, "kind": "python-wheel",
            "origin": locked.url, "input_sha256": locked.sha256,
            "license_declared": message.get("License-Expression"),
            "notices": {name: files[name].record()["sha256"] for name in notices}}
