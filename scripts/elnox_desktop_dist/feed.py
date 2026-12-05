"""Read-only Desktop selection using a sealed local record and the existing Git policy."""

from datetime import datetime, UTC
from pathlib import Path

from scripts.elnox_dist import runtime_feed, source, upgrade
from scripts.elnox_dist.runtime_archive import checked_file
from . import asar, candidate, identity, inputs


FORMAT = "elnox-desktop-feed-v1"


def _selection(path: Path, pin: str, target: str, now: datetime) -> dict:
    index = runtime_feed._json_file(path, pin)
    if (set(index) != {"format", "schema", "product", "channel", "publisher", "signature", "expires", "ref", "entry", "revoked"}
            or index["format"] != FORMAT or type(index["schema"]) is not int or index["schema"] != 1
            or index["product"] != "elnox" or index["channel"] != identity.IDENTITY["channel"]
            or index["publisher"] is not None or index["signature"] != {"status": "unsigned-rehearsal"}):
        raise source.DistributionRefusal("unapproved Desktop feed, publisher or signature metadata")
    runtime_feed._ref(index["ref"])
    if now >= runtime_feed._expiration(index["expires"]):
        raise source.DistributionRefusal("Desktop channel metadata has expired")
    entry = index["entry"]
    if (not isinstance(entry, dict) or set(entry) != {"target", "commit", "archive_sha256", "manifest_sha256", "trust_sha256"}
            or entry["target"] != target or not all(asar.valid_pin(entry[key]) for key in ("archive_sha256", "manifest_sha256", "trust_sha256"))
            or not isinstance(index["revoked"], list) or not all(asar.valid_pin(item) for item in index["revoked"])):
        raise source.DistributionRefusal("conflicting, incomplete or incompatible Desktop feed selection")
    if entry["archive_sha256"] in index["revoked"]:
        raise source.DistributionRefusal("Desktop candidate digest has been revoked")
    return index


def fixture(package: Path, pin: str, trusted: dict, trust_pin: str, ref: str, expires: str, output: Path) -> str:
    runtime_feed._ref(ref)
    runtime_feed._expiration(expires)
    selected = candidate.verify(package, pin, trusted, trust_pin)
    entry = {"target": selected.manifest["target"], "commit": selected.distribution.commit,
             "archive_sha256": source.digest(checked_file(package, candidate.ARCHIVE_LIMIT)), "manifest_sha256": pin,
             "trust_sha256": trust_pin}
    raw = source.canonical_json({"format": FORMAT, "schema": 1, "product": "elnox", "channel": identity.IDENTITY["channel"],
                                 "publisher": None, "signature": {"status": "unsigned-rehearsal"}, "expires": expires,
                                 "ref": ref, "entry": entry, "revoked": []})
    runtime_feed._write(output, raw)
    return source.digest(raw)


def _changes(before: candidate.DesktopCandidate, after: candidate.DesktopCandidate) -> list[dict]:
    def subjects(value):
        app = value.inventory["desktop"] or {}
        sqlite = value.python.manifest["native"].get("python/DLLs/sqlite3.dll") or value.python.manifest["interpreter"]
        return {"electron": value.inventory["electron"]["sha256"], "renderer": app.get("renderer"),
                "main": app.get("main"), "preload": app.get("preload"), "python": value.manifest["runtime_manifest_sha256"],
                "native-node": value.inventory["node"]["native"], "sqlite": sqlite["sha256"], "application-resources": app.get("contents"),
                "licenses": candidate.sbom(value)["components"], "identity": value.manifest["identity"],
                "source": value.distribution.commit}

    old, new = subjects(before), subjects(after)
    return [{"component": field, "exclusive_shutdown": field != "licenses",
             "native_receipt_transition": field != "licenses", "owner_approval": True}
            for field in old if old[field] != new[field]]


def plan(*, feed: Path, feed_pin: str, repo: Path, target: str, installed: candidate.DesktopCandidate,
         package: Path, trust: dict, trust_pin: str, now: datetime | None = None) -> dict:
    index = _selection(feed, feed_pin, target, now or datetime.now(UTC))
    entry = index["entry"]
    if (index["entry"]["trust_sha256"] != trust_pin
            or entry["archive_sha256"] != source.digest(checked_file(package, candidate.ARCHIVE_LIMIT))):
        raise source.DistributionRefusal("Desktop candidate archive or trust record differs from local feed selection")
    selected = candidate.verify(package, entry["manifest_sha256"], trust, trust_pin)
    commit = selected.distribution.commit
    pinned_commit = source.git(repo, "rev-parse", "--verify", f"{index['ref']}^{{commit}}").decode().strip()
    if (installed.manifest["target"] != target or selected.manifest["target"] != target
            or commit != pinned_commit or commit != entry["commit"]):
        raise source.DistributionRefusal("Desktop candidate differs from the exact approved target or revision")
    tree = source.git(repo, "rev-parse", f"{commit}^{{tree}}").decode().strip()
    if tree != trust["source_tree"] or any(trust[key] != value for key, value in inputs.lock_identity(repo, commit).items()):
        raise source.DistributionRefusal("Desktop candidate tree or lock differs from the trusted local Git revision")
    upgrade._validate_lineage(repo, installed.distribution, selected.distribution)
    changes = _changes(installed, selected)
    complete = selected.manifest["status"] == "verified"
    return {"schema": 1, "product": "elnox", "activation": "unavailable", "result": selected.manifest["status"],
            "channel": identity.IDENTITY["channel"], "target": target, "architecture_supported": True,
            "installed_version": installed.distribution.commit, "candidate_version": commit, "candidate_verified": complete,
            "upgrade_available": complete and bool(changes), "requires_restart": any(item["exclusive_shutdown"] for item in changes),
            "missing_component": None if complete else "desktop-build", "changes": changes, "blockers": selected.manifest["blockers"]}
