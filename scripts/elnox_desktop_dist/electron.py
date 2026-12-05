"""Structural inspection and native smoke of the exact upstream Electron archive."""

from contextlib import contextmanager
import io
import json
import os
from pathlib import Path, PurePosixPath
import plistlib
import posixpath
import re
import shutil
import stat
import struct
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from scripts.elnox_dist import native_binary, source
from scripts.elnox_dist.runtime_archive import MIB, check_names, safe_name
from .inputs import ELECTRON, PINNED_ELECTRON, electron_url


_NOTICES = {"LICENSE", "LICENSES.chromium.html"}
_MAC = "Electron.app/Contents"
_EXEC = {"darwin": f"{_MAC}/MacOS/Electron", "linux": "electron", "win32": "electron.exe"}
PE_RUNTIME_SUFFIXES = (".dll", ".drv", ".cpl", ".exe")


def architectures(raw: bytes) -> set[str]:
    # get-windows intentionally ships a universal macOS helper. Verify actual slices.
    if raw[:4] not in {b"\xca\xfe\xba\xbe", b"\xca\xfe\xba\xbf"}:
        image = native_binary.inspect(raw)
        return {image.target} if image else set()
    wide = raw[3] == 0xBF
    size, layout = (32, ">IIQQII") if wide else (20, ">IIIII")
    count, = struct.unpack_from(">I", raw, 4)
    start = 8 + count * size
    if not 0 < count <= 2 or start > len(raw):
        raise source.DistributionRefusal("invalid universal Mach-O table")
    targets = set()
    for index in range(count):
        machine, _, offset, length, *_ = struct.unpack_from(layout, raw, 8 + size * index)
        image = native_binary.inspect(raw[offset:offset + min(length, 64)])
        if (offset < start or length < 32 or offset + length > len(raw) or image is None
                or image.system != "darwin" or {0x01000007: "x64", 0x0100000C: "arm64"}.get(machine) != image.arch):
            raise source.DistributionRefusal("invalid universal Mach-O slice")
        targets.add(image.target)
    if len(targets) != count:
        raise source.DistributionRefusal("duplicate Mach-O slice")
    return targets


def _kind(entry) -> str:
    mode = entry.external_attr >> 16
    if entry.is_dir() and stat.S_IFMT(mode) in {0, stat.S_IFDIR}:
        return "directory"
    if stat.S_ISLNK(mode):
        return "link"
    if not entry.is_dir() and stat.S_IFMT(mode) in {0, stat.S_IFREG}:
        return "file"
    raise source.DistributionRefusal("unsupported Electron ZIP member type")


def _entries(archive: ZipFile, target: str) -> dict:
    entries = archive.infolist()
    if len(entries) > 5000 or sum(item.file_size for item in entries) > 800 * MIB:
        raise source.DistributionRefusal("Electron archive exceeds its inventory limits")
    result = {}
    paths = set()
    for item in entries:
        name = safe_name(item.filename.rstrip("/"))
        if (name.casefold() in paths or item.orig_filename != item.filename or item.flag_bits & 1
                or item.external_attr >> 16 & (stat.S_ISUID | stat.S_ISGID | stat.S_ISVTX)):
            raise source.DistributionRefusal("unsafe or duplicate Electron ZIP entry")
        paths.add(name.casefold())
        kind = _kind(item)
        if kind == "link" and (not target.startswith("darwin-") or not name.startswith(f"{_MAC}/Frameworks/")
                               or not 0 < item.file_size < 260):
            raise source.DistributionRefusal("unexpected Electron symbolic link")
        if kind != "directory":
            result[name] = (item, kind)
    check_names(result)
    return result


def _links(links: dict, files: set[str]) -> dict:
    known = files | {str(parent) for name in files for parent in PurePosixPath(name).parents}
    for name, raw in links.items():
        safe_name(raw)
        target = posixpath.join(posixpath.dirname(name), raw)
        # Framework aliases can resolve through their own Versions/Current link.
        for _ in range(len(links) + 1):
            match = next((key for key in links if target == key or target.startswith(key + "/")), None)
            if match is None:
                break
            target = posixpath.join(posixpath.dirname(match), links[match]) + target[len(match):]
        else:
            raise source.DistributionRefusal("cyclic Electron framework link")
        if target not in known:
            raise source.DistributionRefusal("dangling Electron framework link")
    return links


def _record(archive: ZipFile, entries: dict, target: str, archive_digest: str) -> dict:
    executable = _EXEC[target.split("-")[0]]
    needed = {*_NOTICES, "version", executable}
    if not needed <= entries.keys() or archive.read("version").decode("ascii").strip() != ELECTRON:
        raise source.DistributionRefusal("Electron executable, version or attribution is incomplete")
    links = {}
    binaries = {}
    files = set()
    for name, (entry, kind) in entries.items():
        if kind == "link":
            links[name] = archive.read(entry).decode("utf-8")
            continue
        files.add(name)
        with archive.open(entry) as stream:
            head = stream.read(4096)
            if head[:4] in {b"\xca\xfe\xba\xbe", b"\xca\xfe\xba\xbf"}:
                head += stream.read()
            targets = architectures(head)
            if not targets:
                continue
            if targets != {target}:
                raise source.DistributionRefusal(f"unexpected Electron binary architecture at {name}")
            raw = head + stream.read()
        binaries[name] = {"sha256": source.digest(raw), "size": len(raw), "target": target,
                          "imports": native_binary.pe_imports(raw, suffixes=PE_RUNTIME_SUFFIXES) if target == "win32-x64" else None}
    if executable not in binaries or not entries[executable][0].external_attr >> 16 & 0o100:
        raise source.DistributionRefusal("Electron's declared executable is not a native executable")
    metadata = {"upstream_executable": executable}
    if target.startswith("darwin-"):
        info = plistlib.loads(archive.read(f"{_MAC}/Info.plist"))
        if info.get("CFBundleExecutable") != "Electron" or info.get("CFBundlePackageType") != "APPL":
            raise source.DistributionRefusal("upstream Electron .app layout is invalid")
        metadata["upstream_bundle_id"] = info.get("CFBundleIdentifier")
    return {"version": ELECTRON, "target": target, "origin": electron_url(target), "sha256": archive_digest,
            "native": binaries, "framework_links": _links(links, files), "metadata": metadata,
            "notices": {name: source.digest(archive.read(name)) for name in sorted(_NOTICES)}, "file_count": len(files)}


@contextmanager
def _verified_archive(data: bytes, target: str):
    electron_url(target)
    archive_digest = source.digest(data)
    if archive_digest != PINNED_ELECTRON[target]:
        raise source.DistributionRefusal("Electron ZIP differs from its independent upstream SHA-256 pin")
    with ZipFile(io.BytesIO(data)) as archive:
        entries = _entries(archive, target)
        yield archive, entries, _record(archive, entries, target, archive_digest)


def inspect(data: bytes, target: str) -> dict:
    with _verified_archive(data, target) as (_, _, record):
        return record


def _materialize(archive: ZipFile, entries: dict, record: dict, root: Path) -> None:
    for name, (item, kind) in entries.items():
        if kind == "file":
            path = root / name
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with archive.open(item) as stream, path.open("xb") as output:
                shutil.copyfileobj(stream, output)
            path.chmod(0o700 if item.external_attr >> 16 & 0o100 else 0o600)
    for name, destination in record["framework_links"].items():
        (root / name).symlink_to(destination)


def _system_imports(root: Path, native: dict, target: str) -> dict:
    if target == "win32-x64":
        return {name: item["imports"] for name, item in native.items()}
    command = ["/usr/bin/otool", "-L"] if target.startswith("darwin-") else ["/usr/bin/readelf", "-dW"]
    result = {}
    for name in native:
        text = subprocess.run([*command, str(root / name)], text=True, check=True, capture_output=True, timeout=30).stdout
        if target.startswith("darwin-"):
            imports = [line.strip().split(" (", 1)[0] for line in text.splitlines()[1:] if line.startswith("\t")]
            if any(not value.startswith(("/usr/lib/", "/System/Library/", "@rpath/", "@loader_path/", "@executable_path/"))
                   for value in imports):
                raise source.DistributionRefusal(f"unexpected macOS native dependency in {name}")
            result[name] = imports
        else:
            imports = re.findall(r"\(NEEDED\).*?\[([^\]]+)\]", text)
            search = re.findall(r"\((?:RUNPATH|RPATH)\).*?\[([^\]]+)\]", text)
            if any("/" in value for value in imports) or any(value != "$ORIGIN" for part in search for value in part.split(":")):
                raise source.DistributionRefusal(f"unexpected Linux native dependency or loader path in {name}")
            result[name] = {"needed": imports, "search_paths": search}
    return result


def _probe(root: Path, executable: str, target: str, binding_paths: list[str]) -> dict:
    home = root / "private-home"
    home.mkdir(mode=0o700)
    env = {key: os.environ[key] for key in ("SystemRoot", "WINDIR") if key in os.environ}
    env.update(ELECTRON_RUN_AS_NODE="1", PATH="", HOME=str(home), USERPROFILE=str(home),
               APPDATA=str(home), LOCALAPPDATA=str(home), XDG_CONFIG_HOME=str(home), XDG_CACHE_HOME=str(home),
               TMPDIR=str(home), TMP=str(home), TEMP=str(home))
    script = """
const fs = require('node:fs');
const path = require('node:path');
const bindings = {};
for (const name of JSON.parse(process.argv[1])) {
    const selected = path.join(process.cwd(), '..', name);
    try {
        if (require.resolve(selected) !== fs.realpathSync(selected)) throw Error('module path differs');
        const loaded = require(selected);
        bindings[name] = {result: 'loaded', exports: Object.keys(loaded).sort()};
    } catch (error) {
        bindings[name] = {result: 'refused', message: error.message.replaceAll(process.cwd(), '<scratch>')};
    }
}
console.log(JSON.stringify({electron:process.versions.electron,node:process.versions.node,
    modules:process.versions.modules,napi:process.versions.napi,target:process.platform+'-'+process.arch,
    execPath:fs.realpathSync(process.execPath),bindings}));
"""
    path = root / executable
    child = subprocess.run([str(path), "-e", script, json.dumps(binding_paths)], cwd=home, env=env,
                           capture_output=True, text=True, timeout=45, check=False)
    if child.returncode:
        raise source.DistributionRefusal(f"pinned Electron Node-mode check failed ({child.returncode}): {child.stderr.strip()}")
    record = json.loads(child.stdout)
    if record.get("electron") != ELECTRON or record.get("target") != target or Path(record.pop("execPath")) != path.resolve():
        raise source.DistributionRefusal("running Electron does not match the staged version, target or executable")
    return record


def smoke(data: bytes, target: str, modules: dict | None = None) -> dict:
    if source.host_target() != target:
        raise source.DistributionRefusal("Electron native smoke needs the matching native host")
    with _verified_archive(data, target) as (archive, entries, record), TemporaryDirectory(prefix="elnox-electron-") as temp:
        root = Path(temp).resolve()
        _materialize(archive, entries, record, root)
        inventory = dict(record["native"])
        binding_paths = []
        for relative, payload in (modules or {}).items():
            name = "elnox-native-diagnostic/" + safe_name(relative)
            path = root / name
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with path.open("xb") as output:
                output.write(payload)
            if relative.endswith(".node"):
                binding_paths.append(name)
            inventory[name] = {"imports": native_binary.pe_imports(payload, suffixes=PE_RUNTIME_SUFFIXES)
                               if target == "win32-x64" else None}
        imports = _system_imports(root, inventory, target)
        observed = _probe(root, record["metadata"]["upstream_executable"], target, sorted(binding_paths))
    return {"schema": 1, "scope": "electron-node-mode", "activation": "unavailable", "result": "passed",
            "electron_sha256": record["sha256"], "observed": observed, "native_dependencies": imports}
