"""Independently pinned redistribution evidence for assets in a Desktop build."""

import base64
import json
from pathlib import PurePosixPath
import re
from urllib.parse import unquote_to_bytes

from scripts.elnox_dist.source import DistributionRefusal, canonical_json, digest
from .asar import valid_pin


FORMAT = "elnox-desktop-asset-review-v1"
ASSETS = {".css", ".png", ".svg", ".ico", ".icns", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".apng", ".bmp",
          ".woff", ".woff2", ".ttf", ".otf", ".eot", ".mp3", ".mp4", ".wav", ".webm", ".ogg", ".flac", ".m4a", ".mov"}
_IDENTITY = ("source_commit", "source_tree", "target", "platform_icon")
_COMPONENT = ("name", "version", "origin", "license")
_REVIEW = {"sha256", "component", "author", "notices", "evidence", "redistribution", "release"}
_INLINE_START = re.compile(rb'''url\(\s*["']?data:''', re.IGNORECASE)
_INLINE_URL = re.compile(rb'''url\(\s*(?:"(data:[^"]*)"|'(data:[^']*)'|(data:[^\s)]*))\s*\)''', re.IGNORECASE)


def asset_paths(files) -> set[str]:
    return {path for path in files if PurePosixPath(path).suffix.lower() in ASSETS and not path.startswith("notices/")}


def read(raw: bytes, pin: str) -> dict:
    if digest(raw) != pin:
        raise DistributionRefusal("Desktop asset review differs from its independent pin")
    record = json.loads(raw)
    if (not isinstance(record, dict) or record.get("format") != FORMAT or type(record.get("schema")) is not int
            or record["schema"] != 1 or record.get("product") != "elnox"
            or not isinstance(record.get("files"), dict) or canonical_json(record) != raw):
        raise DistributionRefusal("invalid canonical Desktop asset review")
    return record


def _check_asset(path: str, raw: bytes, item: dict, files: dict, declarations: list) -> None:
    if not isinstance(item, dict) or not _REVIEW <= item.keys() or item["sha256"] != digest(raw):
        raise DistributionRefusal(f"Desktop asset differs from verified source bytes at {path}")
    if item["redistribution"] != "supported" or item["release"] != "eligible-after-owner-approval":
        raise DistributionRefusal(f"Desktop asset has unresolved redistribution evidence at {path}")
    info = item["component"]
    evidence = item["evidence"]
    if (not isinstance(info, dict) or set(info) != set(_COMPONENT)
            or not all(isinstance(info[key], str) and info[key].strip() for key in _COMPONENT)
            or info["license"].strip().upper() in {"UNKNOWN", "NOASSERTION", "UNLICENSED", "UNRESOLVED"}
            or not isinstance(item["author"], str) or not item["author"].strip()
            or not isinstance(evidence, list) or not evidence
            or not all(isinstance(link, str) and link.strip() for link in evidence)):
        raise DistributionRefusal(f"Desktop asset has incomplete component provenance at {path}")
    notices = item["notices"]
    if not isinstance(notices, dict) or not notices:
        raise DistributionRefusal(f"Desktop asset is missing its required notice pins at {path}")
    for notice, pin in notices.items():
        if (not notice.startswith("notices/") or notice not in files or not valid_pin(pin)
                or digest(files[notice].data) != pin):
            raise DistributionRefusal(f"Desktop asset notice differs from independently reviewed bytes at {notice}")
    if not any(association["notice"] in notices and all(association[key] == info[key] for key in _COMPONENT)
               for association in declarations):
        raise DistributionRefusal(f"Desktop asset component or version differs from its reviewed declaration at {path}")


def _embedded(files: dict, paths: set[str]):
    for path in sorted(paths):
        if PurePosixPath(path).suffix.lower() != ".css":
            continue
        css = files[path].data
        matches = _INLINE_URL.findall(css)
        if len(matches) != len(_INLINE_START.findall(css)):
            raise DistributionRefusal(f"unrecognized inline asset URL in {path}")
        for index, match in enumerate(matches, start=1):
            header, separator, payload = next(part for part in match if part).partition(b",")
            if not separator:
                raise DistributionRefusal(f"malformed CSS data URL in {path}")
            raw = unquote_to_bytes(payload)
            if header.lower().endswith(b";base64"):
                raw = base64.b64decode(raw, validate=True)
            yield f"{path}#asset-data-uri-{index}", path, raw


def verify(files: dict, build: dict, record: dict) -> None:
    if record.get("status") != "evidence-complete":
        raise DistributionRefusal("Desktop asset review has unresolved redistribution evidence")
    if any(record.get(key) != build[key] for key in _IDENTITY):
        raise DistributionRefusal("Desktop asset review refers to a different source, target or platform icon")
    reviewed = record["files"]
    paths = asset_paths(files)
    if reviewed.keys() != paths:
        raise DistributionRefusal("Desktop artifact assets differ from the reviewed file inventory")
    declarations = {}
    for component in build["components"]:
        for path in component["files"]:
            declarations.setdefault(path, []).append(component)
    for path, item in reviewed.items():
        _check_asset(path, files[path].data, item, files, declarations.get(path, []))
    embedded = {key: (path, raw) for key, path, raw in _embedded(files, paths)}
    reviews = record.get("embedded_assets", {})
    if not isinstance(reviews, dict) or reviews.keys() != embedded.keys():
        raise DistributionRefusal("Desktop CSS inline assets differ from the reviewed inventory")
    for key, (path, raw) in embedded.items():
        _check_asset(key, raw, reviews[key], files, declarations.get(path, []))
