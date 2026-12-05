"""Independently pinned redistribution evidence for assets in a Desktop build."""

import base64
import json
from pathlib import PurePosixPath
import posixpath
import re
from urllib.parse import unquote, unquote_to_bytes, urlsplit

from scripts.elnox_dist.source import DistributionRefusal, canonical_json, digest
from .asar import valid_pin


FORMAT = "elnox-desktop-asset-review-v1"
ASSETS = {".css", ".png", ".svg", ".ico", ".icns", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".apng", ".bmp",
          ".woff", ".woff2", ".ttf", ".otf", ".eot", ".mp3", ".mp4", ".wav", ".webm", ".ogg", ".flac", ".m4a", ".mov"}
_IDENTITY = ("source_commit", "source_tree", "target", "platform_icon")
_COMPONENT = ("name", "version", "origin", "license")
_REVIEW = {"sha256", "component", "author", "notices", "evidence", "redistribution", "release"}
_CSS_TOKENS = re.compile(
    rb'''/\*.*?\*/|\\(?:[0-9a-f]{1,6}\s?|.)|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|(?<![\w-])(?P<url>url\()|'''
    rb'''(?P<unsupported>@import\b|(?<![\w-])(?:-webkit-)?image-set\(|(?<![\w-])src\()''', re.IGNORECASE | re.DOTALL)
_CSS_URL = re.compile(rb'''\s*(?:"([^"\\]*)"|'([^'\\]*)'|([^\s'"()\\]+))\s*\)''')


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


def _check_component(path: str, info: dict, notices: dict, files: dict, declarations: list) -> None:
    if (not isinstance(info, dict) or set(info) != set(_COMPONENT)
            or not all(isinstance(info[key], str) and info[key].strip() for key in _COMPONENT)
            or info["license"].strip().upper() in {"UNKNOWN", "NOASSERTION", "UNLICENSED", "UNRESOLVED"}):
        raise DistributionRefusal(f"Desktop asset has incomplete component provenance at {path}")
    if not isinstance(notices, dict) or not notices:
        raise DistributionRefusal(f"Desktop asset is missing its required notice pins at {path}")
    for notice, pin in notices.items():
        if (not notice.startswith("notices/") or notice not in files or not valid_pin(pin)
                or digest(files[notice].data) != pin):
            raise DistributionRefusal(f"Desktop asset notice differs from independently reviewed bytes at {notice}")
    if not any(association["notice"] in notices and all(association[key] == info[key] for key in _COMPONENT)
               for association in declarations):
        raise DistributionRefusal(f"Desktop asset component or version differs from its reviewed declaration at {path}")


def _check_asset(path: str, raw: bytes, item: dict, files: dict, declarations: list) -> None:
    if not isinstance(item, dict) or not _REVIEW <= item.keys() or item["sha256"] != digest(raw):
        raise DistributionRefusal(f"Desktop asset differs from verified source bytes at {path}")
    if item["redistribution"] != "supported" or item["release"] != "eligible-after-owner-approval":
        raise DistributionRefusal(f"Desktop asset has unresolved redistribution evidence at {path}")
    evidence = item["evidence"]
    if (not isinstance(item["author"], str) or not item["author"].strip() or not isinstance(evidence, list)
            or not evidence or not all(isinstance(link, str) and link.strip() for link in evidence)):
        raise DistributionRefusal(f"Desktop asset has incomplete component provenance at {path}")
    _check_component(path, item["component"], item["notices"], files, declarations)


def _css_urls(css: bytes, path: str):
    end = 0
    for token in _CSS_TOKENS.finditer(css):
        if token.start() < end:
            continue
        if token["unsupported"]:
            raise DistributionRefusal(f"unsupported CSS resource reference in {path}")
        if token["url"]:
            match = _CSS_URL.match(css, token.end())
            if not match:
                raise DistributionRefusal(f"unrecognized CSS URL in {path}")
            end = match.end()
            yield next(part for part in match.groups() if part is not None)


def _css_references(path: str, raw: bytes, files: dict) -> dict:
    references = {}
    for value in _css_urls(raw, path):
        if value.lower().startswith((b"data:", b"#")):
            continue
        url = urlsplit(value.decode("utf-8"))
        relative = unquote(url.path, errors="strict")
        target = posixpath.normpath(posixpath.join(posixpath.dirname(path), relative))
        if (url.scheme or url.netloc or not relative or relative.startswith("/") or "\\" in relative
                or not target.startswith("dist/") or target not in files or PurePosixPath(target).suffix.lower() not in ASSETS):
            raise DistributionRefusal(f"unexpected CSS asset reference in {path}")
        references[target] = digest(files[target].data)
    return references


def _component_key(component: dict) -> tuple:
    return tuple(component[key] for key in _COMPONENT)


def _check_stylesheet(path: str, raw: bytes, review: dict, files: dict, declarations: list, inline: set) -> None:
    if (not isinstance(review, dict) or review.get("status") != "complete" or review.get("unresolved") != []
            or not isinstance(review.get("contributors"), list) or not review["contributors"]):
        raise DistributionRefusal(f"Desktop CSS source attribution is incomplete at {path}")
    if review.get("references") != _css_references(path, raw, files):
        raise DistributionRefusal(f"Desktop CSS asset references differ from the reviewed inventory at {path}")
    claimed = set()
    attributed = set(inline)
    for contributor in review["contributors"]:
        sources = contributor.get("sources") if isinstance(contributor, dict) else None
        if (not isinstance(sources, dict) or not sources or claimed.intersection(sources)
                or not all(isinstance(locator, str) and locator.strip() and valid_pin(pin) for locator, pin in sources.items())):
            raise DistributionRefusal(f"Desktop CSS source mapping is ambiguous or incomplete at {path}")
        claimed.update(sources)
        _check_component(path, contributor.get("component"), contributor.get("notices"), files, declarations)
        attributed.add(_component_key(contributor["component"]))
    if attributed != {_component_key(component) for component in declarations}:
        raise DistributionRefusal(f"Desktop CSS declaration is missing component attribution at {path}")


def _embedded(files: dict, paths: set[str]):
    for path in sorted(paths):
        if PurePosixPath(path).suffix.lower() != ".css":
            continue
        embedded = (value for value in _css_urls(files[path].data, path) if value.lower().startswith(b"data:"))
        for index, value in enumerate(embedded, start=1):
            header, separator, payload = value.partition(b",")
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
    embedded = {key: (path, raw) for key, path, raw in _embedded(files, paths)}
    reviews = record.get("embedded_assets", {})
    if not isinstance(reviews, dict) or reviews.keys() != embedded.keys():
        raise DistributionRefusal("Desktop CSS inline assets differ from the reviewed inventory")
    inline = {}
    for key, (path, raw) in embedded.items():
        _check_asset(key, raw, reviews[key], files, declarations.get(path, []))
        inline.setdefault(path, set()).add(_component_key(reviews[key]["component"]))
    for path, item in reviewed.items():
        _check_asset(path, files[path].data, item, files, declarations.get(path, []))
        if PurePosixPath(path).suffix.lower() == ".css":
            _check_stylesheet(path, files[path].data, item.get("stylesheet"), files, declarations.get(path, []), inline.get(path, set()))
