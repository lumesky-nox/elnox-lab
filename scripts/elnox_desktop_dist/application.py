"""Validate and seal an approved Main-supplied Desktop build without compiling it."""

import json
from pathlib import Path, PurePosixPath
import re
import stat

from scripts.elnox_dist.runtime_archive import MIB, Member, checked_file, open_package, write_package
from scripts.elnox_dist.source import DistributionRefusal, canonical_json, digest
from . import asar, asset_review, electron, identity, inputs


FORMAT = "elnox-desktop-build-v1"
ASAR = "app.asar"
UNPACKED = "app.asar.unpacked/"
PROVENANCE = "desktop-build.json"
NATIVE_ROOT = "dist/node_modules/"
MAIN = "dist/electron-main.mjs"
PRELOAD = "dist/electron-elnox-chat-preload.cjs"
HTML = "dist/index.html"
ASSETS = {".png", ".svg", ".ico", ".icns", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".woff", ".woff2", ".ttf", ".otf", ".mp3", ".mp4", ".wav", ".webm"}
OPTIONAL_PAYLOADS = {".safetensors", ".onnx", ".gguf"}


def _package(raw: bytes) -> dict:
    info = json.loads(raw)
    expected = {"name": identity.NAME, "productName": identity.IDENTITY["application_name"],
                "private": True, "type": "module", "main": MAIN}
    if (not isinstance(info, dict) or set(info) != expected.keys() | {"version"}
            or any(info.get(field) != value for field, value in expected.items())
            or not isinstance(info["version"], str) or not re.fullmatch(r"\d+\.\d+\.\d+-rehearsal(?:\.\d+)?", info["version"])):
        raise DistributionRefusal("ASAR package.json has missing rehearsal metadata or extra authority")
    return info


def _index(files: dict) -> list[str]:
    if {MAIN, PRELOAD, HTML, "package.json"} - files.keys() or any(not files[path].data for path in (MAIN, PRELOAD, HTML)):
        raise DistributionRefusal("required renderer, main, preload or package artifact is missing")
    index = files[HTML].data.decode("utf-8")
    references = set(re.findall(r'''<script\b[^>]*\bsrc\s*=\s*["']([^"']+)["']''', index, flags=re.IGNORECASE))
    paths = {"dist/" + ref.removeprefix("./").removeprefix("/") for ref in references}
    if not paths or any(not path.startswith("dist/assets/") or path not in files or not path.endswith(".js") for path in paths):
        raise DistributionRefusal("renderer index lacks matching local JavaScript entry assets")
    return sorted(paths)


def _native(files: dict, unpacked: dict, build: dict, expected: dict | None) -> dict:
    inventory = {}
    approved = build["native"]
    target = build["target"]
    if not isinstance(approved, dict):
        raise DistributionRefusal("Desktop build requires an exact native component map")
    for name, member in files.items():
        native = electron.architectures(member.data)
        if not native:
            if name.endswith((".node", ".dylib", ".so", ".dll", ".exe")):
                raise DistributionRefusal(f"expected native binary header is missing at {name}")
            continue
        if target not in native or name not in unpacked or name not in approved:
            raise DistributionRefusal(f"undeclared, cross-target or ASAR-packed native component at {name}")
        if native != {target} and name != f"{NATIVE_ROOT}get-windows/main":
            raise DistributionRefusal(f"unexpected multi-architecture application binary at {name}")
        node = approved[name]
        if (not isinstance(node, dict) or set(node) != {"component", "origin", "sha256"}
                or node["sha256"] != digest(member.data) or not isinstance(node["origin"], str) or not node["origin"]
                or node["component"] not in {"node-pty", "get-windows", "elnox-desktop"}):
            raise DistributionRefusal(f"native binary is missing approved attribution or digest at {name}")
        inventory[name] = {**node, "architectures": sorted(native)}
    if inventory.keys() != approved.keys() or not any(name.startswith(f"{NATIVE_ROOT}node-pty/") and name.endswith("/pty.node") for name in inventory):
        raise DistributionRefusal("Desktop application is missing declared native components or node-pty")
    if expected is not None:
        shipped = {name.removeprefix(NATIVE_ROOT): files[name].data for name in inventory if name.startswith(NATIVE_ROOT)}
        if (expected.keys() != shipped.keys() or any(shipped[name] != raw for name, raw in expected.items())):
            raise DistributionRefusal("ASAR native-module bytes differ from the independently selected native inputs")
    return inventory


def _notices(files: dict, build: dict) -> list[dict]:
    inventory = build["components"]
    expected_assets = {path for path in files if PurePosixPath(path).suffix.lower() in ASSETS}
    covered = set()
    reviews = []
    if not isinstance(inventory, list) or not inventory:
        raise DistributionRefusal("missing Desktop component or asset notice inventory")
    for item in inventory:
        if (not isinstance(item, dict) or set(item) != {"name", "version", "origin", "license", "notice", "files"}
                or any(not isinstance(item[key], str) or not item[key] for key in ("name", "version", "origin", "license", "notice"))
                or not isinstance(item["files"], list) or not item["files"] or item["notice"] not in files
                or not item["notice"].startswith("notices/") or not files[item["notice"]].data.strip()):
            raise DistributionRefusal("missing Desktop component provenance or notice")
        if not all(isinstance(path, str) and path in files for path in item["files"]):
            raise DistributionRefusal("Desktop notice inventory points outside the verified application")
        if item["license"].upper() in {"UNKNOWN", "NOASSERTION", "UNLICENSED", "UNRESOLVED"}:
            raise DistributionRefusal("Desktop component or asset has unresolved redistribution evidence")
        covered.update(item["files"])
        reviews.append({**item, "notice_sha256": digest(files[item["notice"]].data)})
    if not expected_assets or expected_assets - covered or not files.keys() >= {"notices/source/LICENSE", "notices/source/UPSTREAM.md"}:
        raise DistributionRefusal("Desktop asset or upstream notice inventory is incomplete")
    if any(PurePosixPath(path).suffix.lower() in OPTIONAL_PAYLOADS or path.startswith(("plugins/", "models/")) for path in files):
        raise DistributionRefusal("optional model or plugin payload is outside the Desktop candidate interface")
    return reviews


def manifest(members: dict, expected_native: dict | None = None, exact_notices: dict | None = None, *,
             reviewed_assets: dict | None = None) -> dict:
    if not {ASAR, PROVENANCE} <= members.keys() or any(path not in {ASAR, PROVENANCE} and not path.startswith(UNPACKED) for path in members):
        raise DistributionRefusal("Desktop input requires app.asar, desktop-build.json and only declared unpacked files")
    build = json.loads(members[PROVENANCE].data)
    required = {"schema", "product", "target", "source_commit", "source_tree", "pnpm_lock_sha256", "desktop_package_sha256",
                "electron", "build_id", "native", "components", "platform_icon"}
    if (not isinstance(build, dict) or set(build) != required or type(build["schema"]) is not int or build["schema"] != 1
            or build["product"] != "elnox" or build["target"] not in inputs.PINNED_ELECTRON or build["electron"] != inputs.ELECTRON
            or not all(isinstance(build[key], str) and re.fullmatch(r"[0-9a-f]{40}", build[key]) for key in ("source_commit", "source_tree"))
            or not all(asar.valid_pin(build[key]) for key in ("pnpm_lock_sha256", "desktop_package_sha256", "build_id"))):
        raise DistributionRefusal("Desktop build provenance is incomplete or unrecognized")
    unpacked = {name.removeprefix(UNPACKED): member for name, member in members.items() if name.startswith(UNPACKED)}
    files = asar.inspect(members[ASAR].data, unpacked)
    entries = _index(files)
    icon = build["platform_icon"]
    extension = {"darwin": ".icns", "linux": ".png", "win32": ".ico"}[build["target"].split("-")[0]]
    if not isinstance(icon, str) or icon not in files or not icon.endswith(extension) or not files[icon].data:
        raise DistributionRefusal("the build lacks its declared platform icon asset")
    renderer = {path for path in files if path.startswith("dist/") and not path.startswith((NATIVE_ROOT, "dist/native/", "dist/electron-"))}
    package = _package(files["package.json"].data)
    native = _native(files, unpacked, build, expected_native)
    notices = _notices(files, build)
    if reviewed_assets is not None:
        asset_review.verify(files, build, reviewed_assets)
    if exact_notices is not None and any(name not in files or digest(files[name].data) != pin for name, pin in exact_notices.items()):
        raise DistributionRefusal("source or native-module notice differs from independently approved bytes")
    return {"schema": 1, "format": FORMAT, "product": "elnox", "target": build["target"], "provenance": build,
            "version": package["version"], "main": files[MAIN].record(), "preload": files[PRELOAD].record(),
            "renderer": {path: files[path].record() for path in sorted(renderer)}, "renderer_entries": entries,
            "native": native, "notices": notices,
            "contents": {path: member.record() for path, member in files.items()},
            "files": {path: member.record() for path, member in members.items()}}


def open_build(data: bytes, pin: str, native: dict | None = None, notices: dict | None = None, *,
               reviewed_assets: dict | None = None) -> dict:
    selected, files = open_package(data, pin)
    observed = manifest(files, native, notices, reviewed_assets=reviewed_assets)
    if canonical_json(selected) != canonical_json(observed):
        raise DistributionRefusal("Desktop build manifest differs from the observed contents")
    return observed


def seal(root: Path, output: Path) -> str:
    if root.absolute() != root.resolve(strict=True) or not root.is_dir():
        raise DistributionRefusal("Desktop application input must be an unaliased directory")
    files = {}
    for path in sorted(root.rglob("*")):
        info = path.lstat()
        if getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
            raise DistributionRefusal("Desktop build data contains a reparse point")
        if stat.S_ISDIR(info.st_mode):
            continue
        name = path.relative_to(root).as_posix()
        files[name] = Member(checked_file(path, 160 * MIB), bool(info.st_mode & 0o100))
    return write_package(output, manifest(files), files)
