"""Validate owner-selected identities before a future binary packaging step."""

from dataclasses import dataclass
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from .source import DistributionRefusal, NOTICES, TARGETS, _read_package, digest


_FORMATS = {
    "win32": {"msix": "authenticode", "exe": "authenticode"},
    "darwin": {"dmg": "developer-id-notarization", "zip": "developer-id-notarization"},
    "linux": {"appimage": "detached-signature", "deb": "detached-signature", "rpm": "detached-signature"},
}
_BASELINE = "a6d60eda2aa6d0bf59189a79647ca8e35600a141"
_APP_ID = r"[a-z][a-z0-9-]*(?:\.[a-z][a-z0-9-]*){2,}"


@dataclass(frozen=True)
class PackageIdentity:
    target: str
    format: str
    artifact: str
    package_id: str
    publisher: str
    signing: str
    signing_identity: str


@dataclass(frozen=True)
class DistributionIdentity:
    product: str
    application_id: str
    executable: str
    repository: str
    refs: tuple[str, ...]
    channel: str
    feed: str
    upstream_commit: str
    notices: tuple[str, ...]
    packages: tuple[PackageIdentity, ...]
    config_sha256: str


def _object(value: object, fields: str, label: str) -> dict:
    if not isinstance(value, dict) or value.keys() != set(fields.split()):
        raise DistributionRefusal(f"{label} configuration fields do not match the release schema")
    return value


def _text(record: dict, key: str, pattern: str) -> str:
    value = record[key]
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        raise DistributionRefusal(f"missing or invalid owner-selected {key}")
    return value


def _binary_identity(target: str, value: object, app_id: str) -> PackageIdentity:
    if target not in TARGETS:
        raise DistributionRefusal("unknown binary packaging target")
    system = target.split("-", 1)[0]
    config = _object(value, "format artifact package_id publisher signing signing_identity", target)
    package_format = _text(config, "format", "|".join(_FORMATS[system]))
    # Names are filenames only, and extensions must match the packaging lane.
    artifact = _text(config, "artifact", rf"elnox-[A-Za-z0-9._-]{{1,120}}\.(?i:{package_format})")
    package_pattern = {"win32": r"[A-Za-z0-9][A-Za-z0-9.-]{2,49}", "darwin": _APP_ID,
                       "linux": r"elnox(?:[-+][a-z0-9]+)*"}[system]
    package_id = _text(config, "package_id", package_pattern)
    if (system == "darwin" and package_id != app_id) or "hermes" in package_id.casefold():
        raise DistributionRefusal("package identifier does not match elnox product identity")
    publisher = _text(config, "publisher", r"CN=[^\r\n]{1,120}" if system == "win32" else r"[^\r\n]{1,120}")
    if not publisher.strip() or "nous research" in publisher.casefold() or "nousresearch" in publisher.casefold():
        raise DistributionRefusal("upstream publisher is outside the elnox distribution")
    signing = _text(config, "signing", _FORMATS[system][package_format])
    signing_identity = _text(config, "signing_identity", r"[^\x00-\x20]{1,160}")
    return PackageIdentity(target, package_format, artifact, package_id, publisher, signing, signing_identity)


def _git_authority(config: object) -> tuple[str, tuple[str, ...]]:
    src = _object(config, "repository refs", "source")
    repository = _text(src, "repository", r"https://github\.com/[a-z0-9-]+/[a-z0-9][a-z0-9-]*\.git")
    if "elnox" not in repository.rsplit("/", 1)[-1] or repository.startswith("https://github.com/nousresearch/"):
        raise DistributionRefusal("source repository does not identify an independently owned elnox distribution")
    refs = src["refs"]
    if (not isinstance(refs, list) or not refs
            or any(not isinstance(ref, str) or not re.fullmatch(r"refs/(heads|tags)/[A-Za-z0-9_-]+(?:[/.-][A-Za-z0-9_-]+)*",
                                                                ref)
                   or any(part.endswith(".lock") for part in ref.split("/")) for ref in refs)
            or len(refs) != len(set(refs))):
        raise DistributionRefusal("select explicit, distinct source branch or tag refs")
    return repository, tuple(refs)


def _feed_authority(config: object) -> tuple[str, str]:
    selected = _object(config, "name feed", "channel")
    channel = _text(selected, "name", r"[a-z][a-z0-9-]{0,39}")
    feed = _text(selected, "feed", r"https://[a-z0-9][a-z0-9.-]+(?:/[a-zA-Z0-9._/-]+)?")
    url = urlsplit(feed)
    host = url.hostname or ""
    if (host in {"localhost", "nousresearch.com"} or host.endswith(".nousresearch.com")
            or not re.fullmatch(r"(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z][a-z0-9-]*", host)
            or any(part in {".", ".."} for part in url.path.split("/"))):
        raise DistributionRefusal("select an independent canonical HTTPS update feed")
    return channel, feed


def validate(path: Path, expected_sha256: str) -> DistributionIdentity:
    raw = _read_package(path)
    sha = digest(raw)
    if len(raw) > 64 * 1024 or sha != expected_sha256:
        raise DistributionRefusal("an independently approved release configuration SHA-256 is required")
    data = _object(json.loads(raw, object_pairs_hook=_unique), "schema product application_id executable source channel provenance packages",
                   "product")
    if type(data["schema"]) is not int or data["schema"] != 1 or data["product"] != "elnox":
        raise DistributionRefusal("unknown elnox binary release configuration schema or product")
    app_id = _text(data, "application_id", _APP_ID)
    if app_id.startswith("com.nousresearch.") or not app_id.endswith(".elnox"):
        raise DistributionRefusal("select an independent elnox application identifier")
    executable = _text(data, "executable", r"elnox")
    repository, refs = _git_authority(data["source"])
    channel, feed = _feed_authority(data["channel"])
    provenance = _object(data["provenance"], "upstream_commit notices", "provenance")
    upstream_commit = _text(provenance, "upstream_commit", _BASELINE)
    if provenance["notices"] != list(NOTICES):
        raise DistributionRefusal("source license and upstream attribution records are required")
    if not isinstance(data["packages"], dict) or not data["packages"]:
        raise DistributionRefusal("select at least one approved packaging target")
    packages = tuple(_binary_identity(target, cfg, app_id) for target, cfg in sorted(data["packages"].items()))
    if len({item.artifact.casefold() for item in packages}) != len(packages):
        raise DistributionRefusal("artifact filenames must be distinct across targets")
    return DistributionIdentity("elnox", app_id, executable, repository, refs, channel, feed,
                                upstream_commit, NOTICES, packages, sha)


def _unique(pairs: list[tuple[str, object]]) -> dict:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise DistributionRefusal("duplicate release configuration key")
    return result
