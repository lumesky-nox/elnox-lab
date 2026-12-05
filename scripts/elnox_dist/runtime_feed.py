"""A sealed, file-only development feed for read-only candidate selection."""

from datetime import datetime, timezone, UTC
import json
from pathlib import Path
import re

from . import runtime_candidate as candidate
from . import runtime_inputs, source, upgrade
from .runtime_archive import MIB, atomic_output, checked_file


INDEX = "index.json"
ARTIFACT = "elnox-candidate.zip"


def _ref(value: str) -> None:
    if (not re.fullmatch(r"refs/(?:heads|tags)/[A-Za-z0-9_-]+(?:[/.-][A-Za-z0-9_-]+)*", value)
            or any(part.endswith(".lock") for part in value.split("/"))):
        raise source.DistributionRefusal("the local rehearsal channel requires an exact permitted Git ref")


def _expiration(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)


def _json_file(path: Path, expected: str) -> dict:
    raw = checked_file(path, MIB)
    if source.digest(raw) != expected:
        raise source.DistributionRefusal("local feed metadata does not match the independent trust record")
    value = json.loads(raw)
    if not isinstance(value, dict) or source.canonical_json(value) != raw:
        raise source.DistributionRefusal("local feed metadata must be a canonical JSON object")
    return value


def _write(path: Path, data: bytes) -> None:
    with atomic_output(path) as stream:
        stream.write(data)


def fixture(package_path: Path, pin: str, ref: str, expires: str, directory: Path, trust_output: Path) -> str:
    """Generate synthetic authority for a disposable trial, never a live feed."""
    _ref(ref)
    _expiration(expires)
    if (directory.absolute().parent != directory.parent.resolve(strict=True)
            or trust_output.absolute().is_relative_to(directory.absolute())):
        raise source.DistributionRefusal("keep the diagnostic trust record separate from the candidate feed")
    data = checked_file(package_path)
    selected = candidate.verify_bytes(data, pin)
    target = selected.manifest["target"]
    entry = {"artifact": ARTIFACT, "target": target, "commit": selected.distribution.commit, "ref": ref}
    index = source.canonical_json({"schema": 1, "product": "elnox", "channel": source.CHANNEL,
                                   "expires": expires, "candidates": [entry]})
    trust = source.canonical_json({"schema": 1, "product": "elnox", "channel": source.CHANNEL,
                                   "ref": ref, "target": target, "index_sha256": source.digest(index),
                                   "candidate_sha256": source.digest(data), "candidate_manifest_sha256": pin,
                                   "revoked": []})
    directory.mkdir(mode=0o700)
    _write(directory / ARTIFACT, data)
    _write(directory / INDEX, index)
    _write(trust_output, trust)
    return source.digest(trust)


def _common(value: dict, fields: str) -> None:
    if (set(value) != set(fields.split()) or type(value.get("schema")) is not int or value["schema"] != 1
            or value["product"] != "elnox" or value["channel"] != source.CHANNEL):
        raise source.DistributionRefusal("unapproved distribution channel, product or feed schema")


def _selection(directory: Path, trust_path: Path, trust_pin: str, target: str, now: datetime) -> tuple[dict, dict]:
    if (directory.absolute() != directory.resolve(strict=True)
            or trust_path.resolve(strict=True).is_relative_to(directory)):
        raise source.DistributionRefusal("use an unaliased feed and an independent local trust record")
    trust = _json_file(trust_path, trust_pin)
    _common(trust, "schema product channel ref target index_sha256 candidate_sha256 candidate_manifest_sha256 revoked")
    if trust["target"] != target:
        raise source.DistributionRefusal("the approved candidate is for a different architecture")
    _ref(trust["ref"])
    revocations = trust["revoked"]
    if not isinstance(revocations, list) or any(not isinstance(pin, str) or not re.fullmatch(r"[0-9a-f]{64}", pin)
                                                for pin in revocations):
        raise source.DistributionRefusal("invalid candidate revocation record")
    if trust["candidate_sha256"] in revocations:
        raise source.DistributionRefusal("the approved candidate digest has been revoked")
    index = _json_file(directory / INDEX, trust["index_sha256"])
    _common(index, "schema product channel expires candidates")
    if now >= _expiration(index["expires"]):
        raise source.DistributionRefusal("local candidate metadata has expired")
    entries = index["candidates"]
    if not isinstance(entries, list) or len(entries) != 1 or not isinstance(entries[0], dict):
        raise source.DistributionRefusal("missing or conflicting local candidate metadata")
    entry = entries[0]
    if (set(entry) != {"artifact", "target", "commit", "ref"} or entry["artifact"] != ARTIFACT
            or entry["target"] != target or entry["ref"] != trust["ref"]):
        raise source.DistributionRefusal("candidate selection differs from its approved target or ref")
    return trust, entry


def plan(directory: Path, trust_path: Path, trust_pin: str, repo: Path, installed: source.SourcePackage,
         *, target: str, installation_id: str | None = None, prefix: Path | None = None,
         now: datetime | None = None) -> dict:
    trust, entry = _selection(directory, trust_path, trust_pin, target, now or datetime.now(UTC))
    data = checked_file(directory / ARTIFACT)
    if source.digest(data) != trust["candidate_sha256"]:
        raise source.DistributionRefusal("candidate archive digest differs from the approved selection")
    verified = candidate.verify_bytes(data, trust["candidate_manifest_sha256"])
    commit = verified.distribution.commit
    if verified.manifest["target"] != target or entry["commit"] != commit:
        raise source.DistributionRefusal("candidate architecture or source revision differs from the selection")
    if source.git(repo, "rev-parse", "--verify", f"{trust['ref']}^{{commit}}").decode().strip() != commit:
        raise source.DistributionRefusal("candidate revision differs from the approved local ref")
    tree = source.git(repo, "rev-parse", f"{commit}^{{tree}}").decode().strip()
    locked = {name: source.digest(raw) for name, raw in runtime_inputs.commit_locks(repo, commit).items()}
    if tree != verified.manifest["source"]["tree"] or locked != verified.manifest["lock_digests"]:
        raise source.DistributionRefusal("candidate source tree or dependency locks differ from local Git")
    if prefix is not None:
        if installation_id is None or source.host_target() != target:
            raise source.DistributionRefusal("an exact native installation ID and host target are required")
        upgrade.plan(prefix, installation_id, repo, installed, verified.distribution, other_prefixes=[], rehearse=False)
    else:
        upgrade._validate_lineage(repo, installed, verified.distribution)
    changed = commit != installed.commit
    return {"schema": 1, "product": "elnox", "result": "verified", "activation": "unavailable",
            "channel": source.CHANNEL, "target": target, "architecture_supported": True,
            "installed_version": installed.commit, "candidate_version": commit, "candidate_verified": True,
            "upgrade_available": changed, "requires_restart": changed, "missing_component": None,
            "runtime_manifest_sha256": verified.manifest["runtime_manifest_sha256"],
            "candidate_sha256": trust["candidate_sha256"], "blockers": verified.manifest["blockers"]}
