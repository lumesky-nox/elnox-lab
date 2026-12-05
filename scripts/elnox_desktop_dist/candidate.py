"""Bind Desktop inputs, verified source and Python runtime to a separate trust record."""

from dataclasses import dataclass
import json
from pathlib import Path
import re

from scripts.elnox_dist import runtime, runtime_candidate, source
from scripts.elnox_dist.runtime_archive import MIB, Member, atomic_output, checked_file, open_package, write_package
from . import application, asar, asset_review, electron, identity, inputs, linux_build, modules


FORMAT = "elnox-desktop-candidate-v1"
TRUST = "elnox-desktop-trust-v1"
ARCHIVE_LIMIT = 384 * MIB
_BUILD_LIMIT = 160 * MIB
_FIELDS = {"format", "schema", "product", "target", "identity", "source_commit", "source_tree", "source_manifest_sha256",
           "runtime_manifest_sha256", "electron_sha256", "desktop_build_manifest_sha256", "native_evidence_sha256",
           "linux_pty_build_sha256", "pnpm_lock_sha256", "desktop_package_sha256"}


@dataclass(frozen=True)
class DesktopCandidate:
    manifest: dict
    distribution: source.SourcePackage
    python: runtime.RuntimePackage
    inventory: dict


def _record(raw: bytes, pin: str) -> dict:
    if source.digest(raw) != pin:
        raise source.DistributionRefusal("Desktop trust record differs from its independent pin")
    trust = json.loads(raw)
    if (not isinstance(trust, dict) or set(trust) - {"asset_review_sha256"} != _FIELDS or raw != source.canonical_json(trust)
            or trust["format"] != TRUST or type(trust["schema"]) is not int or trust["schema"] != 1 or trust["product"] != "elnox"
            or not isinstance(trust["target"], str) or trust["target"] not in inputs.PINNED_ELECTRON
            or trust["electron_sha256"] != inputs.PINNED_ELECTRON[trust["target"]]):
        raise source.DistributionRefusal("Desktop trust has an unsupported schema, identity or upstream artifact")
    identity.validate(trust["identity"])
    for key in ("source_commit", "source_tree"):
        if not isinstance(trust[key], str) or not re.fullmatch(r"[0-9a-f]{40}", trust[key]):
            raise source.DistributionRefusal("Desktop trust requires full source Git object identities")
    required = {"source_manifest_sha256", "runtime_manifest_sha256", "pnpm_lock_sha256", "desktop_package_sha256"}
    optional = {"desktop_build_manifest_sha256", "native_evidence_sha256", "linux_pty_build_sha256"}
    if (not all(asar.valid_pin(trust[key]) for key in required)
            or not all(trust[key] is None or asar.valid_pin(trust[key]) for key in optional)
            or trust["linux_pty_build_sha256"] is not None and not trust["target"].startswith("linux-")):
        raise source.DistributionRefusal("Desktop trust contains invalid digest fields")
    if "asset_review_sha256" in trust and (not asar.valid_pin(trust["asset_review_sha256"])
                                          or trust["desktop_build_manifest_sha256"] is None):
        raise source.DistributionRefusal("Desktop asset review must pin a complete Desktop build")
    return trust


def read_trust(path: Path, pin: str) -> dict:
    return _record(checked_file(path, MIB), pin)


def trust_from_git(repo: Path, commit: str, target: str, source_pin: str, runtime_pin: str,
                   application_pin: str | None, evidence_pin: str | None, linux_pty_pin: str | None, output: Path, *,
                   asset_review_pin: str | None = None) -> str:
    inputs.electron_url(target)
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise source.DistributionRefusal("specify the full trusted distribution Git commit")
    tree = source.git(repo, "rev-parse", "--verify", f"{commit}^{{tree}}").decode().strip()
    locks = inputs.lock_identity(repo, commit)
    record = {"format": TRUST, "schema": 1, "product": "elnox", "target": target, "identity": identity.IDENTITY,
              "source_commit": commit, "source_tree": tree, "source_manifest_sha256": source_pin,
              "runtime_manifest_sha256": runtime_pin, "electron_sha256": inputs.PINNED_ELECTRON[target],
              "desktop_build_manifest_sha256": application_pin, "native_evidence_sha256": evidence_pin,
              "linux_pty_build_sha256": linux_pty_pin, **locks}
    if asset_review_pin is not None:
        record["asset_review_sha256"] = asset_review_pin
    raw = source.canonical_json(record)
    pin = source.digest(raw)
    _record(raw, pin)
    with atomic_output(output) as result:
        result.write(raw)
    return pin


def _names(trust: dict) -> set:
    names = {"source.zip", "runtime.zip", "electron.zip", "node-pty.tgz", "get-windows.tgz"}
    if trust["target"] == "win32-x64":
        names.add("get-windows-binding.tgz")
    if trust["desktop_build_manifest_sha256"] is not None:
        names.add("desktop-build.zip")
    if "asset_review_sha256" in trust:
        names.add("asset-review.json")
    if trust["native_evidence_sha256"] is not None:
        names.add("native-evidence.json")
    if trust["linux_pty_build_sha256"] is not None:
        names.add("linux-pty.node")
    return names


def _bound_source(data: dict, trust: dict) -> tuple:
    verified = runtime.verify_bytes(data["runtime.zip"], trust["runtime_manifest_sha256"])
    package = runtime_candidate._bound_source(data["source.zip"], verified)
    if (verified.manifest["target"] != trust["target"] or package.commit != trust["source_commit"]
            or package.manifest_sha256 != trust["source_manifest_sha256"]
            or verified.manifest["source"]["tree"] != trust["source_tree"]):
        raise source.DistributionRefusal("Desktop source and Python runtime target or revision do not match trusted inputs")
    return package, verified


def _app(data: dict, trust: dict, native: dict, prior: dict, package: source.SourcePackage) -> dict | None:
    pin = trust["desktop_build_manifest_sha256"]
    if pin is None:
        return None
    notices = {"notices/source/LICENSE": source.digest(package.files["LICENSE"]),
               "notices/source/UPSTREAM.md": source.digest(package.files["docs/internal/UPSTREAM.md"])}
    for name, inventory in prior["packages"].items():
        notices.update({f"notices/npm/{name}/{key}": value for key, value in inventory["notices"].items()})
    if trust["linux_pty_build_sha256"] is not None:
        notices["notices/npm/node-addon-api/LICENSE.md"] = linux_build.API_NOTICE
    review_pin = trust.get("asset_review_sha256")
    review = asset_review.read(data["asset-review.json"], review_pin) if review_pin else None
    app = application.open_build(data["desktop-build.zip"], pin, native, notices, reviewed_assets=review)
    provenance = app["provenance"]
    if any(provenance[key] != trust[key] for key in ("source_commit", "source_tree", "target", "pnpm_lock_sha256", "desktop_package_sha256")):
        raise source.DistributionRefusal("Desktop input has a different source tree, dependency lock or architecture")
    return app


def _evidence(raw: bytes | None, trust: dict, native: dict) -> dict | None:
    if raw is None:
        return None
    if source.digest(raw) != trust["native_evidence_sha256"]:
        raise source.DistributionRefusal("Desktop native evidence differs from the independent pin")
    report = json.loads(raw)
    if (not isinstance(report, dict) or set(report) != {"schema", "scope", "activation", "result", "electron_sha256",
                                                         "observed", "native_dependencies", "selected_modules"}
            or report["schema"] != 1 or report["result"] != "passed" or report["activation"] != "unavailable"
            or report["scope"] != "electron-node-mode" or report["electron_sha256"] != trust["electron_sha256"]
            or report["observed"]["target"] != trust["target"] or report["observed"]["electron"] != inputs.ELECTRON
            or report["selected_modules"] != native["native"]):
        raise source.DistributionRefusal("Desktop native evidence does not attest to the approved input set")
    bindings = report["observed"]["bindings"]
    recorded = {"elnox-native-diagnostic/" + name for name in native["native"] if name.endswith(".node")}
    if (not isinstance(bindings, dict) or bindings.keys() != recorded
            or any(not isinstance(entry, dict) or entry.get("result") not in {"loaded", "refused"} for entry in bindings.values())):
        raise source.DistributionRefusal("Desktop ABI observations do not cover the selected bindings")
    return report


def _manifest(members: dict, trust: dict, trust_pin: str) -> DesktopCandidate:
    if set(members) != _names(trust) or any(name != "linux-pty.node" and member.executable for name, member in members.items()):
        raise source.DistributionRefusal("Desktop candidate is missing a pinned component or contains unexpected files")
    data = {name: item.data for name, item in members.items()}
    package, python = _bound_source(data, trust)
    shell = electron.inspect(data["electron.zip"], trust["target"])
    selected, native = modules.select(trust["target"], data, data.get("linux-pty.node"), trust["linux_pty_build_sha256"])
    app = _app(data, trust, native, selected, package)
    evidence = _evidence(data.get("native-evidence.json"), trust, selected)
    blockers = ["requires-signing", "missing-owner-approval", "requires-native-runtime-integration"]
    if app is None:
        blockers.append("missing-required-desktop-build")
    if not native or evidence is None or any(row["result"] != "loaded" for row in evidence["observed"]["bindings"].values()):
        blockers.append("native-node-qualification-required")
    inventory = {"electron": shell, "node": selected, "desktop": app, "native_evidence": evidence,
                 "python": python.manifest["components"], "platform_metadata": identity.metadata(trust["target"])}
    manifest = {"format": FORMAT, "schema": 1, "product": "elnox", "identity": trust["identity"], "target": trust["target"],
                "source": python.manifest["source"], "trust_sha256": trust_pin, "runtime_manifest_sha256": trust["runtime_manifest_sha256"],
                "desktop_build_manifest_sha256": trust["desktop_build_manifest_sha256"], "activation": "unavailable", "signing": "unsigned",
                "status": "missing-required-artifact" if app is None else "verified", "blockers": blockers,
                "inventory_sha256": source.digest(source.canonical_json(inventory)), "files": {name: member.record() for name, member in members.items()}}
    return DesktopCandidate(manifest, package, python, inventory)


def prepare(trust: dict, pin: str, source_path: Path, runtime_path: Path, input_directory: Path, output: Path,
            build_path: Path | None, evidence_path: Path | None, linux_pty_path: Path | None, inputs_only: bool, *,
            asset_review_path: Path | None = None) -> str:
    if not inputs_only and build_path is None:
        raise source.DistributionRefusal("missing required independently pinned renderer, main and preload Desktop build")
    if inputs_only and build_path is not None:
        raise source.DistributionRefusal("an inputs-only Desktop rehearsal cannot include a complete build")
    if build_path is not None and (asset_review_path is None or not asar.valid_pin(trust.get("asset_review_sha256"))):
        raise source.DistributionRefusal("complete Desktop assembly requires an independently pinned asset review")
    data = inputs.read_inputs(input_directory, trust["target"])
    data.update({"source.zip": checked_file(source_path, source.MAX_PACKAGE), "runtime.zip": checked_file(runtime_path)})
    for name, path, limit in (("desktop-build.zip", build_path, _BUILD_LIMIT), ("native-evidence.json", evidence_path, MIB),
                              ("linux-pty.node", linux_pty_path, 8 * MIB), ("asset-review.json", asset_review_path, 4 * MIB)):
        if path is not None:
            data[name] = checked_file(path, limit)
    members = {name: Member(raw) for name, raw in data.items()}
    verified = _manifest(members, trust, pin)
    return write_package(output, verified.manifest, members)


def verify_bytes(data: bytes, pin: str, trust: dict, trust_pin: str) -> tuple[DesktopCandidate, dict]:
    selected, members = open_package(data, pin)
    observed = _manifest(members, trust, trust_pin)
    if source.canonical_json(selected) != source.canonical_json(observed.manifest):
        raise source.DistributionRefusal("Desktop candidate manifest differs from the verified staged artifacts")
    return observed, members


def verify(path: Path, pin: str, trust: dict, trust_pin: str) -> DesktopCandidate:
    return verify_bytes(checked_file(path, ARCHIVE_LIMIT), pin, trust, trust_pin)[0]


def sbom(verified: DesktopCandidate) -> dict:
    inventory = verified.inventory
    app = inventory["desktop"]
    shell = inventory["electron"]
    components = [{"type": "framework", "name": "Electron", "version": shell["version"],
                   "hashes": [{"alg": "SHA-256", "content": shell["sha256"]}],
                   "properties": [{"name": f"elnox:notice-sha256:{name}", "value": value} for name, value in shell["notices"].items()]}]
    for item in [*inventory["node"]["packages"].values(), *inventory["python"]]:
        notices = [{"name": f"elnox:notice-sha256:{name}", "value": value} for name, value in item["notices"].items()]
        component = {"type": "library", "name": item["name"], "properties": notices}
        if item.get("version"):
            component["version"] = item["version"]
        license_name = item.get("license_declared") or item.get("license")
        if license_name:
            component["licenses"] = [{"license": {"name": license_name}}]
        components.append(component)
    if inventory["node"]["linux_pty_build_sha256"]:
        components.append({"type": "library", "name": "node-addon-api", "version": linux_build.API,
                           "licenses": [{"license": {"id": "MIT"}}],
                           "properties": [{"name": "elnox:notice-sha256:LICENSE.md", "value": linux_build.API_NOTICE}]})
    for item in app["notices"] if app else []:
        components.append({"type": "file", "name": item["name"], "version": item["version"],
                           "licenses": [{"license": {"name": item["license"]}}],
                           "properties": [{"name": "elnox:notice-sha256", "value": item["notice_sha256"]}]})
    return {"bomFormat": "CycloneDX", "specVersion": "1.5", "version": 1,
            "metadata": {"component": {"type": "application", "name": "elnox Desktop rehearsal",
                                       "version": verified.distribution.commit}}, "components": components}
