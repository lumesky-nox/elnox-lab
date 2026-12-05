"""Build and independently verify the pinned Windows x64 application runtime."""

from collections import defaultdict
from email.parser import BytesParser
import io
import json
from pathlib import Path, PurePosixPath
import re
import stat
import tarfile
import tomllib
from urllib.parse import urlsplit
from urllib.request import urlopen
from zipfile import ZipFile

from scripts import elnox_sqlite_candidate as sqlite_candidate, elnox_sqlite_pe
from scripts.elnox_dist import engine_payload, native_binary, runtime_archive as archive, source
from scripts.elnox_dist.runtime_inputs import select


FORMAT = "elnox-application-runtime-v1"
TARGET = "win32-x64"
ABI = "cp314"
COMMIT = "3e0db16ef73f236fb03ca2595e5f1f4dea0de0ca"
TREE = "31fe14fd27dce582b298f36628b9b539c2cc1b5c"
APP_ZIP = "7cac542de88efb6a03a4c15666d36c4dddc37470c9c24d8fdee90e2d9c808f32"
APP_PIN = "8ead47b94a871c892d09238afee60d4b6819317f51b4a0618f8b7c04b98a69cc"
PYTHON = "3.14.9+20261021"
SQLITE_DLL = "python/DLLs/sqlite3.dll"
SQLITE_EXT = "python/DLLs/_sqlite3.pyd"
STARTUP_PATH = "python/python314._pth"
STARTUP = b"Lib\nDLLs\n"
NATIVE_SUFFIXES = (".dll", ".exe", ".pyd", ".drv", ".ocx", ".so", ".dylib")
WHEEL_REVIEW = Path(__file__).with_name("wheels.json")
LOCKS = ("pyproject.toml", "uv.lock", "pm/pyproject.toml", "pm/uv.lock", "pm/lock.json")
MAX_WHEEL = 24 * archive.MIB


def app_payload(path: Path) -> tuple[dict, dict]:
    if source.digest(archive.checked_file(path)) != APP_ZIP:
        raise source.DistributionRefusal("application ZIP differs from the reviewed source archive")
    manifest, members = engine_payload.verify(path, APP_PIN, COMMIT)
    if manifest["source"]["tree"] != TREE:
        raise source.DistributionRefusal("application tree differs from the review")
    return manifest, members


def _locked_wheels(lock: bytes) -> dict:
    available = {}
    for entry in tomllib.loads(lock.decode())["package"]:
        if entry.get("source") != {"registry": "https://pypi.org/simple"}:
            continue
        for wheel in entry.get("wheels", ()):
            url = urlsplit(wheel["url"])
            if url.scheme == "https" and url.netloc == "files.pythonhosted.org" and not (url.query or url.fragment):
                key = (PurePosixPath(url.path).name, wheel["hash"], wheel["size"])
                available[key] = {"name": entry["name"], "version": entry["version"], **wheel}
    chosen = {}
    for filename, digest, size in json.loads(WHEEL_REVIEW.read_bytes()):
        if ((filename, digest, size) not in available or filename in chosen
                or not re.fullmatch(r"[A-Za-z0-9_.-]+-(?:any|win_amd64)\.whl", filename)):
            raise source.DistributionRefusal(f"wheel is absent from the applicable reviewed lock: {filename}")
        chosen[filename] = available[(filename, digest, size)]
    if len({wheel["name"] for wheel in chosen.values()}) != len(chosen):
        raise source.DistributionRefusal("ambiguous reviewed wheel selection")
    return chosen


def _inputs(members: dict) -> tuple[dict, dict, dict]:
    interpreter, _ = select({name: members[name].data for name in ("pm/lock.json", "uv.lock")}, TARGET)
    if interpreter.version != PYTHON:
        raise source.DistributionRefusal("unexpected Windows CPython ABI pin")
    tools = json.loads(members["pm/lock.json"].data)["packages"]
    tools = {name: {"version": tools[name]["version"], **tools[name]["artifacts"][TARGET]}
             for name in ("uv", "git")}
    files = {
        "cpython.tar.gz": {"url": interpreter.url, "hash": "sha256:" + interpreter.sha256,
                          "limit": 96 * archive.MIB},
        "sqlite.zip": {"url": sqlite_candidate.URL, "hash": "sha256:" + sqlite_candidate.ARCHIVE_SHA256,
                       "limit": sqlite_candidate.LIMIT},
        "uv.zip": {"url": tools["uv"]["url"], "hash": "sha256:" + tools["uv"]["sha256"],
                   "limit": 48 * archive.MIB},
    }
    wheels = _locked_wheels(members["uv.lock"].data)
    files.update({name: {**wheel, "limit": MAX_WHEEL} for name, wheel in wheels.items()})
    return files, wheels, tools


def _check_input(name: str, item: archive.Member, spec: dict) -> None:
    if (item.executable or len(item.data) > spec["limit"] or len(item.data) != spec.get("size", len(item.data))
            or "sha256:" + source.digest(item.data) != spec["hash"]):
        raise source.DistributionRefusal(f"reviewed input changed: {name}")


def acquire(application: Path, directory: Path) -> None:
    _, members = app_payload(application)
    specs, _, _ = _inputs(members)
    directory.mkdir()
    for name, spec in specs.items():
        with urlopen(spec["url"], timeout=90) as response:
            if urlsplit(response.url).scheme != "https":
                raise source.DistributionRefusal("an artifact redirected outside HTTPS")
            item = archive.Member(response.read(spec["limit"] + 1))
        _check_input(name, item, spec)
        with archive.atomic_output(directory / name) as stream:
            stream.write(item.data)


def _python_files(raw: bytes) -> dict:
    files = {}
    seen = set()
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as reader:
        for item in reader:
            name = archive.safe_name(item.name)
            if name in seen or not name.startswith("python/") or not item.isfile():
                raise source.DistributionRefusal(f"invalid Windows interpreter tar entry: {name}")
            seen.add(name)
            if len(seen) > 5000 or item.size > 64 * archive.MIB:
                raise source.DistributionRefusal("Windows interpreter exceeds extraction limits")
            if name.startswith("python/Lib/site-packages/") or name.endswith(".pdb"):
                continue
            stream = reader.extractfile(item)
            if stream is None:
                raise source.DistributionRefusal(f"could not read interpreter entry: {name}")
            with stream:
                files[name] = archive.Member(stream.read(), name.lower().endswith(NATIVE_SUFFIXES))
    archive.check_names(files)
    required = {"python/python.exe", "python/python314.dll", SQLITE_DLL, SQLITE_EXT, "python/LICENSE.txt",
                "python/Lib/os.py", "python/Lib/encodings/__init__.py"}
    if required - files.keys():
        raise source.DistributionRefusal("required Windows interpreter, SQLite or license file is missing")
    if STARTUP_PATH in files:
        raise source.DistributionRefusal("unexpected Windows interpreter path override in CPython input")
    files[STARTUP_PATH] = archive.Member(STARTUP)
    return files


def _wheel_path(name: str) -> str:
    parts = name.split("/")
    if parts[0].endswith(".data"):
        if len(parts) < 3 or parts[1] not in {"purelib", "platlib", "scripts", "data", "headers"}:
            raise source.DistributionRefusal(f"invalid wheel installation scheme: {name}")
        if parts[1] in {"purelib", "platlib"}:
            return "/".join(parts[2:])
        return "/".join(("@wheel", *parts))
    return name


def _wheel_files(raw: bytes, wheel: dict) -> tuple[dict, dict]:
    native = {}
    notices = {}
    metadata = []
    with ZipFile(io.BytesIO(raw)) as reader:
        entries = reader.infolist()
        if len(entries) > 15000 or sum(info.file_size for info in entries) > 96 * archive.MIB:
            raise source.DistributionRefusal("wheel expands beyond the reviewed limits")
        archive.check_names([info.filename for info in entries if not info.is_dir()])
        for info in entries:
            name = archive.safe_name(info.filename.rstrip("/"))
            kind = stat.S_IFMT(info.external_attr >> 16)
            if info.orig_filename != info.filename or kind not in {0, stat.S_IFREG, stat.S_IFDIR}:
                raise source.DistributionRefusal(f"unexpected wheel entry: {name}")
            if info.is_dir():
                continue
            data = reader.read(info)
            if name.lower().endswith(NATIVE_SUFFIXES) or data.startswith((b"MZ", b"\x7fELF")):
                target = "site/" + _wheel_path(name)
                native[target] = archive.Member(data, True)
            if name.endswith(".dist-info/METADATA"):
                metadata.append(BytesParser().parsebytes(data))
            if PurePosixPath(name).name.casefold().startswith(("license", "licence", "copying", "notice", "copyright")):
                notices[name] = source.digest(data)
    if len(metadata) != 1:
        raise source.DistributionRefusal("wheel does not have unique package metadata")
    meta = metadata[0]
    name = re.sub(r"[-_.]+", "-", str(meta.get("Name", ""))).lower()
    if name != wheel["name"] or meta["Version"] != wheel["version"]:
        raise source.DistributionRefusal("wheel package metadata disagrees with the lock")
    license_text = meta["License-Expression"] or meta["License"] or meta.get_all("Classifier", [])
    return native, {"license": license_text, "noticeFiles": notices}


def _sqlite_files(files: dict, raw: bytes) -> dict:
    selected = sqlite_candidate._inputs(raw)
    metadata = sqlite_candidate._manifest(selected)
    extension = files[SQLITE_EXT]
    imports = elnox_sqlite_pe.sqlite_imports(extension.data)
    if imports - set(metadata["exports"]):
        raise source.DistributionRefusal("SQLite 3.54.1 is missing a CPython 3.14 extension import")
    original = files[SQLITE_DLL].record()
    files[SQLITE_DLL] = selected["sqlite3.dll"]
    files["python/SQLITE-PUBLIC-DOMAIN-NOTICE.txt"] = selected["PUBLIC-DOMAIN-NOTICE.txt"]
    return {"version": sqlite_candidate.VERSION, "archive": metadata["archive"], "path": SQLITE_DLL,
            "dll": files[SQLITE_DLL].record(), "extensionPath": SQLITE_EXT, "extension": extension.record(),
            "interpreterBundledDll": original, "requiredExports": sorted(imports)}


def _images(files: dict, origin: str) -> dict:
    inventory = {}
    for name, item in files.items():
        if not item.executable and not item.data.startswith((b"MZ", b"\x7fELF")):
            continue
        if native_binary.inspect(item.data) != native_binary.Image("win32", "x64"):
            raise source.DistributionRefusal(f"unexpected native architecture or format: {name}")
        inventory[name] = {**item.record(), "arch": "x64", "origin": origin,
                           "imports": native_binary.pe_imports(
                               item.data, suffixes=(".dll", ".pyd", ".exe", ".drv"), extra_name_chars="+")}
    return inventory


def _manifest(app: dict, app_files: dict, files: dict) -> dict:
    specs, wheels, tools = _inputs(app_files)
    if set(files) != set(specs):
        raise source.DistributionRefusal("Windows runtime inputs differ from the reviewed inventory")
    for name, item in files.items():
        _check_input(name, item, specs[name])
    interpreter = _python_files(files["cpython.tar.gz"].data)
    sqlite = _sqlite_files(interpreter, files["sqlite.zip"].data)
    native = _images(interpreter, "cpython.tar.gz")
    native[SQLITE_DLL]["origin"] = "sqlite.zip"
    native.update(_images(_uv_files(files["uv.zip"].data), "uv.zip"))
    reports = {}
    for name, wheel in wheels.items():
        images, notices = _wheel_files(files[name].data, wheel)
        if native.keys() & images.keys():
            raise source.DistributionRefusal(f"duplicate installed native wheel paths: {name}")
        native.update(_images(images, name))
        reports[name] = {**wheel, **notices}
    locations = defaultdict(list)
    for name in sorted(native):
        locations[PurePosixPath(name).name.lower()].append(name)
    for image in native.values():
        image["bundledImports"] = {name: locations[name] for name in image["imports"] if name in locations}
        image["systemImports"] = [name for name in image["imports"] if name not in locations]
    return {"format": FORMAT, "product": "elnox", "target": TARGET, "activation": "unavailable",
            "publication": "unavailable", "source": app["source"], "stamp": app["stamp"],
            "application": {"archiveSha256": APP_ZIP, "manifestSha256": APP_PIN},
            "interpreter": {"version": PYTHON, "abi": ABI, "path": "python/python.exe",
                            "searchPath": {"path": STARTUP_PATH, **interpreter[STARTUP_PATH].record()},
                            "notice": interpreter["python/LICENSE.txt"].record(),
                            "origin": specs["cpython.tar.gz"]["url"]},
            "locks": {name: app_files[name].record() for name in LOCKS},
            "wheelReviewSha256": source.digest(WHEEL_REVIEW.read_bytes()), "wheels": reports,
            "native": native, "sqlite": sqlite, "tools": tools,
            "files": {name: member.record() for name, member in files.items()}}


def build(application: Path, directory: Path, output: Path) -> str:
    app, app_files = app_payload(application)
    specs, _, _ = _inputs(app_files)
    if set(path.name for path in directory.iterdir()) != specs.keys():
        raise source.DistributionRefusal("Windows input directory must contain only the reviewed archives")
    files = {name: archive.Member(archive.checked_file(directory / name, spec["limit"]))
             for name, spec in specs.items()}
    return archive.write_package(output, _manifest(app, app_files, files), files, stored=True)


def verify(application: Path, package: Path, pin: str) -> tuple[dict, dict, dict]:
    if not engine_payload.HEX64.fullmatch(pin):
        raise source.DistributionRefusal("an independent Windows runtime manifest SHA-256 is required")
    app, app_files = app_payload(application)
    record, files = archive.open_package(archive.checked_file(package), pin, canonical=True)
    if record != _manifest(app, app_files, files):
        raise source.DistributionRefusal("Windows runtime manifest differs from reviewed inputs")
    return record, files, {**app_files, source.MANIFEST: archive.Member(source.canonical_json(app))}


def _uv_files(raw: bytes) -> dict:
    with ZipFile(io.BytesIO(raw)) as uv:
        if set(uv.namelist()) != {"uv.exe", "uvx.exe", "uvw.exe"}:
            raise source.DistributionRefusal("unexpected contents in the locked Windows uv tools archive")
        return {"tools/uv.exe": archive.Member(uv.read("uv.exe"), True)}


def stage(application: Path, package: Path, pin: str, directory: Path) -> dict:
    """Populate an already private and empty rehearsal stage; do not run anything here."""
    if ({".hermes", ".elnox", "hermes"} & {part.casefold() for part in directory.parts}
            or any((parent / "code/.elnox-install.json").exists() for parent in directory.parents)):
        raise source.DistributionRefusal("refusing to stage inside an existing product or peer root")
    record, files, app = verify(application, package, pin)
    interpreter = _python_files(files["cpython.tar.gz"].data)
    _sqlite_files(interpreter, files["sqlite.zip"].data)
    materials = {**interpreter, "manifest.json": archive.Member(source.canonical_json(record))}
    materials.update({"application/" + name: member for name, member in app.items()})
    materials.update({"inputs/" + name: item for name, item in files.items() if name.endswith(".whl")})
    materials.update(_uv_files(files["uv.zip"].data))
    archive.materialize(materials, directory)
    return record
