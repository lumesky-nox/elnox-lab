"""Assemble independently pinned macOS application runtime inputs."""

from concurrent.futures import ThreadPoolExecutor
from email.parser import BytesParser
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import tarfile
import tomllib
from urllib.parse import urlsplit
from urllib.request import urlopen
from zipfile import ZipFile

from scripts.elnox_dist import engine_payload, runtime_archive as archive, source, staging
from scripts.elnox_dist.runtime_inputs import select
from scripts.elnox_macengine import macho
from scripts.elnox_winengine.runtime import APP_PIN, APP_ZIP, LOCKS, app_payload, _check_input, _wheel_path


FORMAT = "elnox-application-runtime-v1"
PREFLIGHT = "elnox-macos-interpreter-preflight-v1"
ARCHES = {"darwin-arm64": "arm64", "darwin-x64": "x64"}
PYTHON = "3.14.9+20261021"
BINARY = "python/bin/python3.14"
LIBRARY = "python/lib/libpython3.14.dylib"
LICENSE = "python/lib/python3.14/LICENSE.txt"
SQLITE_VERSION = "3.53.1"
SQLITE_SOURCE = "2026-05-05 10:34:17 c88b22011a54b4f6fbd149e9f8e4de77658ce58143a1af0e3785e4e6475127e9"
_NOTICES = ("license", "licence", "copying", "notice", "copyright")


def _compatible(tags, arch):
    python, abi, platform = tags.split("-")
    if abi == "none" and platform == "any":
        return bool({"py3", "py314", "cp314"} & set(python.split(".")))
    supported = abi == "cp314" and python == "cp314"
    if abi == "abi3" and re.fullmatch(r"cp3\d+", python):
        supported = int(python[3:]) <= 14
    if not supported:
        return False
    machine = "arm64" if arch == "arm64" else "x86_64"
    for tag in platform.split("."):
        match = re.fullmatch(r"macosx_(\d+)_(\d+)_(.+)", tag)
        if match and match[3] in {machine, "universal2"} and (int(match[1]), int(match[2])) <= (15, 0):
            return True
    return False


def _review(target, raw):
    path = Path(__file__).with_name(f"{target}-wheels.json")
    review = path.read_bytes()
    data = json.loads(review)
    available = {}
    for entry in tomllib.loads(raw.decode())["package"]:
        if entry.get("source") != {"registry": "https://pypi.org/simple"}:
            continue
        for wheel in entry.get("wheels", ()):
            url = urlsplit(wheel["url"])
            if url.scheme == "https" and url.netloc == "files.pythonhosted.org" and not (url.query or url.fragment):
                key = (PurePosixPath(url.path).name, wheel["hash"], wheel["size"])
                available[key] = {"name": entry["name"], "version": entry["version"], **wheel}
    chosen = {}
    for filename, digest, size in data["wheels"]:
        key = (filename, digest, size)
        if (key not in available or filename in chosen or not re.fullmatch(r"[A-Za-z0-9_.-]+\.whl", filename)
                or not _compatible("-".join(filename[:-4].split("-")[-3:]), ARCHES[target])):
            raise source.DistributionRefusal(f"no applicable locked wheel for {target}: {filename}")
        chosen[filename] = available[key]
    if len({wheel["name"] for wheel in chosen.values()}) != len(chosen):
        raise source.DistributionRefusal("ambiguous macOS wheel selection")
    for name, version in data["blocked"].items():
        candidates = (filename for (filename, _, _), entry in available.items()
                      if (entry["name"], entry["version"]) == (name, version))
        if any(_compatible("-".join(filename[:-4].split("-")[-3:]), ARCHES[target]) for filename in candidates):
            raise source.DistributionRefusal(f"recorded wheel blocker has a compatible lock entry: {name}")
    return chosen, data["blocked"], source.digest(review)


def _inputs(target, app):
    if target not in ARCHES:
        raise source.DistributionRefusal("unsupported macOS runtime architecture")
    interpreter, _ = select({name: app[name].data for name in ("pm/lock.json", "uv.lock")}, target)
    if interpreter.version != PYTHON:
        raise source.DistributionRefusal("unexpected macOS CPython toolchain")
    tool = json.loads(app["pm/lock.json"].data)["packages"]["uv"]
    uv = {"version": tool["version"], **tool["artifacts"][target]}
    specs = {
        "cpython.tar.gz": {"url": interpreter.url, "hash": "sha256:" + interpreter.sha256, "limit": 96 * archive.MIB},
        "uv.tar.gz": {"url": uv["url"], "hash": "sha256:" + uv["sha256"], "limit": 48 * archive.MIB},
    }
    wheels, blocked, review = _review(target, app["uv.lock"].data)
    specs.update({name: {**wheel, "limit": 24 * archive.MIB} for name, wheel in wheels.items()})
    return specs, wheels, blocked, review, uv


def _download(directory, name, spec):
    with urlopen(spec["url"], timeout=90) as response:
        if urlsplit(response.url).scheme != "https":
            raise source.DistributionRefusal("an artifact redirected outside HTTPS")
        item = archive.Member(response.read(spec["limit"] + 1))
    _check_input(name, item, spec)
    with archive.atomic_output(directory / name) as stream:
        stream.write(item.data)


def acquire(application, target, directory):
    _, app = app_payload(application)
    specs, _, _, _, _ = _inputs(target, app)
    directory.mkdir(mode=0o700)
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(_download, directory, name, spec) for name, spec in specs.items()]
        for future in futures:
            future.result()


def _python_member(name):
    if name == BINARY:
        return True
    if not name.startswith("python/lib/") or name.startswith("python/lib/pkgconfig/"):
        return False
    return (not name.endswith((".a", ".pyc")) and not {
        "site-packages", "ensurepip", "__pycache__"} & set(name.split("/")))


def _tar_files(raw, choose):
    files, seen, expanded = {}, set(), 0
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as reader:
        for item in reader:
            name = archive.safe_name(item.name)
            expanded += item.size
            if name in seen or len(seen) >= archive.MAX_MEMBERS or expanded > 256 * archive.MIB:
                raise source.DistributionRefusal("duplicate or oversize macOS toolchain archive")
            seen.add(name)
            selected = choose(name)
            if not selected or item.isdir():
                continue
            if not item.isfile() or item.size > 64 * archive.MIB:
                raise source.DistributionRefusal(f"unexpected selected macOS tar object: {name}")
            with reader.extractfile(item) as stream:
                files[selected] = archive.Member(data := stream.read(), macho.is_macho(data))
    archive.check_names(files)
    return files


def _toolchain(target, inputs):
    python = _tar_files(inputs["cpython.tar.gz"].data, lambda name: name if _python_member(name) else None)
    prefix = "uv-aarch64-apple-darwin" if target == "darwin-arm64" else "uv-x86_64-apple-darwin"
    uv = _tar_files(inputs["uv.tar.gz"].data, lambda name: "tools/uv" if name == f"{prefix}/uv" else None)
    required = {BINARY, LIBRARY, LICENSE, "python/lib/python3.14/os.py",
                "python/lib/python3.14/encodings/__init__.py", "python/lib/python3.14/sqlite3/__init__.py",
                "python/lib/python3.14/ssl.py", "python/lib/python3.14/lib-dynload/.empty", "tools/uv"}
    files = {**python, **uv}
    if required - files.keys() or not {BINARY, LIBRARY, "tools/uv"} <= {
        name for name, item in files.items() if item.executable}:
        raise source.DistributionRefusal("incomplete macOS interpreter or toolchain")
    for name in (BINARY, LIBRARY):
        if SQLITE_SOURCE.encode() not in files[name].data or SQLITE_VERSION.encode() not in files[name].data:
            raise source.DistributionRefusal(f"macOS CPython SQLite identity changed: {name}")
    return files


def _images(files, target, origin):
    inventory = {}
    for name, member in files.items():
        if member.executable or name.endswith((".dylib", ".so")):
            metadata = macho.inspect(member.data, ARCHES[target])
            if metadata.get("minimumMacOS", [0]) > [15, 0, 0]:
                raise source.DistributionRefusal(f"native image exceeds the macOS 15 deployment boundary: {name}")
            inventory[name] = {**member.record(), **metadata, "origin": origin}
    return inventory


def _wheel(raw, wheel, target):
    metadata, tags, notices, images = [], [], {}, {}
    with ZipFile(io.BytesIO(raw)) as reader:
        entries = reader.infolist()
        if len(entries) > 15000 or sum(info.file_size for info in entries) > 96 * archive.MIB:
            raise source.DistributionRefusal("wheel expands beyond reviewed limits")
        archive.check_names([info.filename for info in entries if not info.is_dir()])
        for info in entries:
            name = archive.safe_name(info.filename.rstrip("/"))
            if info.orig_filename != info.filename or stat.S_IFMT(info.external_attr >> 16) not in {
                0, stat.S_IFREG, stat.S_IFDIR}:
                raise source.DistributionRefusal(f"unexpected macOS wheel object: {name}")
            if info.is_dir():
                continue
            data = reader.read(info)
            if name.endswith((".so", ".dylib")) or macho.is_macho(data):
                installed = "site/" + _wheel_path(name)
                if installed in images or installed.startswith("site/@wheel/"):
                    raise source.DistributionRefusal(f"unexpected native wheel installation path: {name}")
                images[installed] = archive.Member(data, True)
            if name.endswith(".dist-info/METADATA"):
                metadata.append(BytesParser().parsebytes(data))
            if name.endswith(".dist-info/WHEEL"):
                tags.append(BytesParser().parsebytes(data).get_all("Tag", []))
            if PurePosixPath(name).name.casefold().startswith(_NOTICES):
                notices[name] = source.digest(data)
    if len(metadata) != 1 or len(tags) != 1 or not any(_compatible(tag, ARCHES[target]) for tag in tags[0]):
        raise source.DistributionRefusal("wheel METADATA or compatible WHEEL tags are missing")
    meta = metadata[0]
    if (re.sub(r"[-_.]+", "-", str(meta.get("Name", ""))).lower(), meta["Version"]) != (wheel["name"], wheel["version"]):
        raise source.DistributionRefusal("wheel metadata differs from locked name or version")
    return images, {**wheel, "tags": tags[0], "noticeFiles": notices,
                    "license": meta["License-Expression"] or meta["License"] or meta.get_all("Classifier", [])}


def _manifest(target, app, members, inputs):
    specs, wheels, blocked, review, uv = _inputs(target, members)
    if set(inputs) != set(specs):
        raise source.DistributionRefusal("macOS inputs differ from the reviewed inventory")
    for name, item in inputs.items():
        _check_input(name, item, specs[name])
    toolchain = _toolchain(target, inputs)
    native = _images({name: item for name, item in toolchain.items() if name.startswith("python/")}, target, "cpython.tar.gz")
    native.update(_images({"tools/uv": toolchain["tools/uv"]}, target, "uv.tar.gz"))
    reports = {}
    for name, wheel in wheels.items():
        images, reports[name] = _wheel(inputs[name].data, wheel, target)
        if native.keys() & images.keys():
            raise source.DistributionRefusal(f"overlapping native wheel members: {name}")
        native.update(_images(images, target, name))
    macho.resolve(native, BINARY)
    notices = {name: item.record() for name, item in toolchain.items()
               if PurePosixPath(name).name.casefold().startswith(_NOTICES)}
    return {"format": PREFLIGHT if blocked else FORMAT, "product": "elnox", "target": target,
            "activation": "unavailable", "publication": "unavailable", "source": app["source"], "stamp": app["stamp"],
            "application": {"archiveSha256": APP_ZIP, "manifestSha256": APP_PIN},
            "locks": {name: members[name].record() for name in LOCKS},
            "interpreter": {"version": PYTHON, "abi": "cp314", "extensionSuffix": ".cpython-314-darwin.so",
                            "path": BINARY, "stdlib": "python/lib/python3.14", "origin": specs["cpython.tar.gz"]["url"],
                            "notices": notices, "nativeMinimum": native[BINARY].get("minimumMacOS")},
            "loader": {"nativeHostRequired": True, "qualificationFloor": [15, 0, 0], "search": ["application", "site"],
                       "nativeMinimum": max(image.get("minimumMacOS", [0, 0, 0]) for image in native.values()),
                       "sqlite": {"extension": "_sqlite3", "candidateImages": [BINARY, LIBRARY],
                                  "version": SQLITE_VERSION, "sourceId": SQLITE_SOURCE,
                                  "linkedLayout": "interpreter-built-in", "runtimeIdentityRequired": True}},
            "tools": {"uv": uv, "git": {"path": "/usr/bin/git", "origin": "Apple command line tools", "hostProvided": True}},
            "wheelReviewSha256": review, "blockedWheels": blocked, "wheels": reports, "native": native,
            "files": {name: member.record() for name, member in inputs.items()}}, toolchain


def _load(application, target, directory):
    app, members = app_payload(application)
    specs, _, _, _, _ = _inputs(target, members)
    if set(path.name for path in directory.iterdir()) != specs.keys():
        raise source.DistributionRefusal("macOS input directory differs from the reviewed inventory")
    inputs = {name: archive.Member(archive.checked_file(directory / name, spec["limit"])) for name, spec in specs.items()}
    record, toolchain = _manifest(target, app, members, inputs)
    return record, toolchain, inputs, {**members, source.MANIFEST: archive.Member(source.canonical_json(app))}


def build(application, target, directory, output):
    record, _, inputs, _ = _load(application, target, directory)
    if record["blockedWheels"]:
        raise source.DistributionRefusal(f"no complete {target} runtime: {record['blockedWheels']}")
    return archive.write_package(output, record, inputs, stored=True)


def verify(application, target, package, pin, zip_pin):
    if not (engine_payload.HEX64.fullmatch(pin) and engine_payload.HEX64.fullmatch(zip_pin)):
        raise source.DistributionRefusal("independent macOS runtime manifest and ZIP SHA-256 pins are required")
    data = archive.checked_file(package)
    if source.digest(data) != zip_pin:
        raise source.DistributionRefusal("macOS runtime archive differs from its ZIP pin")
    app, members = app_payload(application)
    record, inputs = archive.open_package(data, pin, canonical=True)
    expected, toolchain = _manifest(target, app, members, inputs)
    if record != expected or record["format"] != FORMAT:
        raise source.DistributionRefusal("macOS application runtime differs from the reviewed complete input set")
    return record, toolchain, inputs, {**members, source.MANIFEST: archive.Member(source.canonical_json(app))}


def _stage(result, directory, protected):
    if os.name != "posix":
        raise source.DistributionRefusal("macOS runtime staging requires POSIX ownership checks")
    if {part.casefold() for part in directory.parts} & {".hermes", "hermes", ".elnox", "hermes agent", "hermes.app", "elnox.app"}:
        raise source.DistributionRefusal("refusing to stage inside an existing product or peer root")
    staging._check_stage(directory, protected)
    info = directory.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:  # windows-footgun: ok — POSIX required above
        raise source.DistributionRefusal("staging requires a private directory owned by the current account")
    record, files, inputs, app = result
    files = {**files, "manifest.json": archive.Member(source.canonical_json(record))}
    files.update({"application/" + name: item for name, item in app.items()})
    files.update({"inputs/" + name: item for name, item in inputs.items() if name.endswith(".whl")})
    archive.materialize(files, directory)


def stage(application, target, package, pin, zip_pin, directory, protected):
    _stage(verify(application, target, package, pin, zip_pin), directory, protected)


def preflight(application, target, inputs, directory, protected):
    result = _load(application, target, inputs)
    if not result[0]["blockedWheels"]:
        raise source.DistributionRefusal("preflight staging is reserved for an explicitly blocked runtime")
    _stage(result, directory, protected)
