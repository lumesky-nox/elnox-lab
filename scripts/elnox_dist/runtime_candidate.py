"""Offline candidate assembly bound to the source, runtime and native evidence."""

from dataclasses import dataclass
import json
from pathlib import Path
import re

from . import runtime, runtime_inputs, source
from .runtime_archive import MIB, Member, checked_file, open_package, write_package


FORMAT = "elnox-native-candidate-v1"
SOURCE = "source.zip"
RUNTIME = "runtime.zip"
EVIDENCE = "rehearsal.json"
INVENTORY = "components.json"
IDENTITY = "product-identity.json"
_NAMES = {SOURCE, RUNTIME, EVIDENCE, INVENTORY, IDENTITY}
_DEVELOPMENT_IDENTITY = {
    "schema": 1, "product": "elnox", "channel": source.CHANNEL,
    "purpose": "diagnostic", "publisher": None, "application_id": None, "feed": None,
}


@dataclass(frozen=True)
class NativeCandidate:
    manifest: dict
    distribution: source.SourcePackage
    runtime: runtime.RuntimePackage
    evidence: dict


def _evidence(record: object, verified: runtime.RuntimePackage, runtime_pin: str) -> None:
    manifest = verified.manifest
    if (not isinstance(record, dict)
            or set(record) != {"schema", "product", "target", "result", "activation",
                               "runtime_manifest_sha256", "native_dependencies", "observed"}
            or type(record["schema"]) is not int or record["schema"] != 1
            or record["product"] != "elnox" or record["result"] != "passed"
            or record["activation"] != "unavailable" or record["target"] != manifest["target"]
            or record["runtime_manifest_sha256"] != runtime_pin
            or not isinstance(record["native_dependencies"], dict)
            or set(record["native_dependencies"]) != set(manifest["native"])):
        raise source.DistributionRefusal("native rehearsal evidence is missing or refers to different bytes")
    observed = record["observed"]
    if (not isinstance(observed, dict) or set(observed) != {"python", "openssl_version", "origins", "sqlite_version",
                                                            "sqlite_source_id", "sqlite_origin"}
            or not isinstance(observed["origins"], dict)
            or set(observed["origins"]) != set(runtime_inputs.IMPORTS.values())
            or any(not isinstance(observed[key], str) or not observed[key].strip()
                   for key in ("openssl_version", "sqlite_version", "sqlite_source_id"))
            or not re.fullmatch(r"\d+\.\d+\.\d+(?:\.\d+)?", observed["sqlite_version"])
            or observed["python"] != manifest["interpreter"]["version"].split("+")[0]):
        raise source.DistributionRefusal("native rehearsal observations are incomplete")
    for package, module in runtime_inputs.IMPORTS.items():
        location = observed["origins"][module]
        if not isinstance(location, str) or location not in verified.files or not location.startswith(f"dependencies/{package}/"):
            raise source.DistributionRefusal("native import evidence points outside the verified dependency inventory")
    if manifest["target"] == "win32-x64":
        expected_imports = {name: item["imports"] for name, item in manifest["native"].items()}
        if record["native_dependencies"] != expected_imports or observed["sqlite_origin"] != "python/DLLs/sqlite3.dll":
            raise source.DistributionRefusal("PE loader or SQLite evidence differs from the verified inventory")
    elif observed["sqlite_origin"] != "built-in":
        raise source.DistributionRefusal("rehearsal SQLite identity differs from the pinned interpreter layout")


def _bound_source(data: bytes, verified: runtime.RuntimePackage) -> source.SourcePackage:
    identity = verified.manifest["source"]
    if source.digest(data) != identity["archive_sha256"]:
        raise source.DistributionRefusal("candidate source archive does not match the runtime source identity")
    package = source.verify_bytes(data, identity["manifest_sha256"])
    if package.commit != identity["commit"] or any(
        package.files[notice] != verified.files[f"notices/source/{notice}"].data for notice in source.NOTICES
    ):
        raise source.DistributionRefusal("source revision or attribution differs across candidate packages")
    return package


def _manifest(files, verified: runtime.RuntimePackage, runtime_pin: str) -> dict:
    manifest = verified.manifest
    return {"schema": 1, "format": FORMAT, "product": "elnox", "channel": source.CHANNEL,
            "target": manifest["target"], "source": manifest["source"], "activation": "unavailable",
            "runtime_manifest_sha256": runtime_pin, "blockers": manifest["blockers"],
            "lock_digests": manifest["lock_digests"], "toolchain": manifest["toolchain"],
            "files": {name: item.record() for name, item in files.items()}}


def _component_inventory(verified: runtime.RuntimePackage, evidence: dict) -> dict:
    return {
        "schema": 1, "product": "elnox", "scope": "diagnostic-component-inventory",
        "components": verified.manifest["components"], "native_files": verified.manifest["native"],
        "redistribution": verified.manifest["redistribution"],
        "sqlite": {"version": evidence["observed"]["sqlite_version"], "origin": evidence["observed"]["sqlite_origin"],
                   "status": "stock-diagnostic", "trusted_artifact_sha256": None},
        "openssl": {"version": evidence["observed"]["openssl_version"], "status": "redistribution-review-required"},
    }


def sbom(selected: NativeCandidate) -> dict:
    """Export CycloneDX JSON from the verified artifact inventory and observations."""
    inventory = _component_inventory(selected.runtime, selected.evidence)
    components = []
    for item in inventory["components"]:
        kind = item["kind"]
        if kind == "source-attribution":
            continue
        location = "python/" if kind == "interpreter" else f"dependencies/{item['name']}/"
        component = {"type": "application" if kind == "interpreter" else "library",
                     "name": item["name"], "version": item["version"],
                     "externalReferences": [{"type": "distribution", "url": item["origin"],
                                             "hashes": [{"alg": "SHA-256", "content": item["input_sha256"]}]}],
                     "properties": [{"name": "elnox:staged-destination", "value": location}]}
        component["properties"].extend(
            {"name": f"elnox:notice-sha256:{name}", "value": digest} for name, digest in item["notices"].items()
        )
        if item.get("license_declared"):
            component["licenses"] = [{"expression": item["license_declared"]}]
        components.append(component)
    for name in ("sqlite", "openssl"):
        info = inventory[name]
        components.append({"type": "library", "name": name, "version": info["version"],
                           "properties": [{"name": "elnox:verification-scope", "value": info["status"]}]})
    attribution = next(item for item in inventory["components"] if item["name"] == "elnox")
    return {"bomFormat": "CycloneDX", "specVersion": "1.5", "version": 1,
            "metadata": {"component": {"type": "application", "name": "elnox runtime rehearsal",
                                       "version": selected.distribution.commit,
                                       "properties": [{"name": f"elnox:notice-sha256:{name}", "value": digest}
                                                      for name, digest in attribution["notices"].items()]}},
            "components": components}


def prepare(source_path: Path, runtime_path: Path, runtime_pin: str, evidence_path: Path, output: Path) -> str:
    data = checked_file(runtime_path)
    verified = runtime.verify_bytes(data, runtime_pin)
    selected = checked_file(source_path, source.MAX_PACKAGE)
    _bound_source(selected, verified)
    evidence = json.loads(checked_file(evidence_path, MIB))
    _evidence(evidence, verified, runtime_pin)
    members = {SOURCE: Member(selected), RUNTIME: Member(data), EVIDENCE: Member(source.canonical_json(evidence)),
               INVENTORY: Member(source.canonical_json(_component_inventory(verified, evidence))),
               IDENTITY: Member(source.canonical_json(_DEVELOPMENT_IDENTITY))}
    return write_package(output, _manifest(members, verified, runtime_pin), members)


def verify_bytes(data: bytes, pin: str) -> NativeCandidate:
    manifest, files = open_package(data, pin)
    if (manifest.get("format") != FORMAT or set(files) != _NAMES
            or any(item.executable for item in files.values())
            or files[IDENTITY].data != source.canonical_json(_DEVELOPMENT_IDENTITY)):
        raise source.DistributionRefusal("candidate has incomplete files or an unapproved identity")
    runtime_pin = manifest["runtime_manifest_sha256"]
    verified = runtime.verify_bytes(files[RUNTIME].data, runtime_pin)
    package = _bound_source(files[SOURCE].data, verified)
    evidence = json.loads(files[EVIDENCE].data)
    _evidence(evidence, verified, runtime_pin)
    if (source.canonical_json(manifest) != source.canonical_json(_manifest(files, verified, runtime_pin))
            or files[INVENTORY].data != source.canonical_json(_component_inventory(verified, evidence))):
        raise source.DistributionRefusal("candidate metadata or component inventory differs from its verified contents")
    return NativeCandidate(manifest, package, verified, evidence)
