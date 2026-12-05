"""Assemble and independently verify the versioned diagnostic runtime manifest."""

from dataclasses import dataclass
from pathlib import Path
import platform
import re
import zlib

from . import native_binary, runtime_inputs, runtime_payload, source
from .runtime_archive import Member, checked_file, open_package, write_package


FORMAT = "elnox-runtime-v1"
SCOPE = "native-runtime-rehearsal"
BLOCKERS = [
    "canonical-runtime-source-and-enrollment-unapproved",
    "native-redistribution-review-pending",
    "trusted-sqlite-artifact-unresolved",
]
LOCK_PREFIX = "provenance/"


@dataclass(frozen=True)
class RuntimePackage:
    manifest: dict
    files: dict[str, Member]


def source_identity(repo: Path, commit: str, package: bytes, pin: str) -> dict:
    verified = source.verify_bytes(package, pin)
    if verified.commit != commit or verified.files != source.files_from_commit(repo, commit):
        raise source.DistributionRefusal("source package differs from the selected Git tree")
    return {"repository": source.REPOSITORY, "commit": commit,
            "tree": source.git(repo, "rev-parse", f"{commit}^{{tree}}").decode().strip(),
            "archive_sha256": source.digest(package), "manifest_sha256": verified.manifest_sha256}


def _source_record(record: object) -> None:
    if (not isinstance(record, dict) or set(record) != {"repository", "commit", "tree", "archive_sha256", "manifest_sha256"}
            or record["repository"] != source.REPOSITORY):
        raise source.DistributionRefusal("runtime source provenance is missing or foreign")
    for key, length in (("commit", 40), ("tree", 40), ("archive_sha256", 64), ("manifest_sha256", 64)):
        if not isinstance(record[key], str) or not re.fullmatch(rf"[0-9a-f]{{{length}}}", record[key]):
            raise source.DistributionRefusal("invalid runtime source revision or artifact digest")


def _native(files: dict[str, Member], target: str, version: str) -> dict:
    allowed = runtime_payload.permitted_native(version, target)
    executable, _, _ = runtime_payload.python_layout(version, target)
    result = {}
    for name, member in files.items():
        image = native_binary.inspect(member.data)
        if image is None and not member.executable:
            continue
        if image is None or image.target != target or name not in allowed or not member.executable:
            raise source.DistributionRefusal(f"unexpected or cross-architecture native file {name}")
        record = {"role": "interpreter" if name == executable else "native-library-or-extension",
                  "architecture": image.arch, "sha256": source.digest(member.data)}
        if image.system == "win32":
            record["imports"] = native_binary.pe_imports(member.data)
        result[name] = record
    if executable not in result:
        raise source.DistributionRefusal("verified runtime lacks its native interpreter")
    return result


def _inventory(files, interpreter, wheels, target):
    binary, stdlib, python_license = runtime_payload.python_layout(interpreter.version, target)
    for name in (binary, python_license, f"{stdlib}/encodings/__init__.py", f"{stdlib}/sqlite3/__init__.py"):
        if name not in files:
            raise source.DistributionRefusal(f"runtime payload or interpreter notice is missing: {name}")
    if b"PYTHON SOFTWARE FOUNDATION" not in files[python_license].data.upper():
        raise source.DistributionRefusal("CPython notice content does not identify its license record")
    upstream_notices = [f"notices/source/{name}" for name in source.NOTICES]
    if (any(name not in files or not files[name].data.strip() for name in upstream_notices)
            or b"Nous Research" not in files[upstream_notices[0]].data
            or b"https://github.com/NousResearch/hermes-agent" not in files[upstream_notices[1]].data):
        raise source.DistributionRefusal("Hermes-derived source notices or provenance are missing")
    components = [{"name": "cpython", "kind": "interpreter", "version": interpreter.version,
                   "origin": interpreter.url, "input_sha256": interpreter.sha256,
                   "notices": {python_license: source.digest(files[python_license].data)}}]
    for wheel in wheels:
        prefix = f"dependencies/{wheel.name}/"
        components.append(runtime_payload.wheel_notice({name: item for name, item in files.items()
                                                        if name.startswith(prefix)}, wheel))
    components.append({"name": "elnox", "kind": "source-attribution",
                       "notices": {name: source.digest(files[name].data) for name in upstream_notices}})
    return components


def _check_layout(files, interpreter, wheels, target, native):
    expected = {LOCK_PREFIX + name for name in runtime_inputs.LOCKS}
    expected.update(f"notices/source/{name}" for name in source.NOTICES)
    if {name for name in files if name.startswith(("provenance/", "notices/"))} != expected:
        raise source.DistributionRefusal("runtime provenance or notice paths differ from the declared layout")
    deps = {item.name for item in wheels}
    for name in files.keys() - expected - native.keys():
        if name.startswith("python/") and runtime_payload.allowed_python_file(name, interpreter.version, target):
            continue
        parts = name.split("/", 2)
        if (len(parts) == 3 and parts[0] == "dependencies" and parts[1] in deps
                and runtime_payload.allowed_wheel_file(parts[2])):
            continue
        raise source.DistributionRefusal(f"runtime contains an undeclared payload member: {name}")


def _manifest(provenance, target, files, toolchain):
    _source_record(provenance)
    if (not isinstance(toolchain, dict) or set(toolchain) != {"python", "zlib"}
            or any(not isinstance(value, str) or not re.fullmatch(r"[0-9.]{3,24}", value)
                   for value in toolchain.values())):
        raise source.DistributionRefusal("invalid runtime assembly toolchain provenance")
    locks = {name: files[LOCK_PREFIX + name].data for name in runtime_inputs.LOCKS}
    interpreter, wheels = runtime_inputs.select(locks, target)
    names = {"python", "dependencies", "notices", "provenance"}
    deps = {item.name for item in wheels}
    if any(name.split("/")[0] not in names for name in files) or {
        name.split("/")[1] for name in files if name.startswith("dependencies/")
    } != deps:
        raise source.DistributionRefusal("runtime contains an undeclared component")
    binary, stdlib, _ = runtime_payload.python_layout(interpreter.version, target)
    native = _native(files, target, interpreter.version)
    _check_layout(files, interpreter, wheels, target, native)
    sqlite = native.get("python/DLLs/sqlite3.dll")
    return {
        "schema": 1, "format": FORMAT, "product": "elnox", "scope": SCOPE, "source": provenance,
        "target": target, "activation": "unavailable", "enrollment_schema": 1, "blockers": BLOCKERS,
        "runtime_review_commit": runtime_inputs.WINDOWS_RUNTIME_REVIEW,
        "toolchain": toolchain, "lock_digests": {name: source.digest(raw) for name, raw in locks.items()},
        "interpreter": {"path": binary, "version": interpreter.version, "sha256": native[binary]["sha256"],
                        "input": interpreter.record()},
        "dependency_inputs": [item.record() for item in wheels],
        "loader": {"stdlib": stdlib, "dependency_roots": [f"dependencies/{item.name}" for item in wheels],
                   "native_paths": sorted(native), "requires_isolated_startup": True},
        "native": native, "sqlite": {"status": "stock-diagnostic", "observed_version": "native-evidence-required",
                                     "diagnostic_dll_sha256": sqlite["sha256"] if sqlite else None,
                                     "trusted_artifact_sha256": None},
        "components": _inventory(files, interpreter, wheels, target),
        "redistribution": {"status": "owner-review-required", "excluded": [
            "canonical gateway runtime", "Electron and Chromium", "Node and native modules",
            "optional plugins, fonts, models and graphical assets", "upstream publication and update defaults",
        ]},
        "files": {name: item.record() for name, item in files.items()},
    }


def prepare(repo: Path, commit: str, target: str, source_path: Path, source_pin: str,
            inputs: Path, output: Path) -> str:
    raw = checked_file(source_path, source.MAX_PACKAGE)
    provenance = source_identity(repo, commit, raw, source_pin)
    verified = source.verify_bytes(raw, source_pin)
    locks = runtime_inputs.commit_locks(repo, commit)
    python, wheels = runtime_inputs.select(locks, target)
    artifacts = runtime_inputs.read_inputs(inputs, (python, *wheels))
    files = runtime_payload.python_payload(artifacts["cpython"], python.version, target)
    for wheel in wheels:
        payload, _ = runtime_payload.wheel_payload(artifacts[wheel.name], wheel)
        files.update(payload)
    files.update({LOCK_PREFIX + name: Member(data) for name, data in locks.items()})
    files.update({f"notices/source/{name}": Member(verified.files[name]) for name in source.NOTICES})
    toolchain = {"python": platform.python_version(), "zlib": zlib.ZLIB_RUNTIME_VERSION}
    return write_package(output, _manifest(provenance, target, files, toolchain), files)


def verify_bytes(data: bytes, pin: str) -> RuntimePackage:
    manifest, files = open_package(data, pin)
    if manifest.get("format") != FORMAT or manifest.get("product") != "elnox":
        raise source.DistributionRefusal("unexpected runtime manifest format or product")
    expected = _manifest(manifest.get("source"), manifest.get("target"), files, manifest.get("toolchain"))
    if source.canonical_json(manifest) != source.canonical_json(expected):
        raise source.DistributionRefusal("runtime metadata differs from the approved diagnostic contract")
    return RuntimePackage(manifest, files)


def verify(path: Path, pin: str) -> RuntimePackage:
    return verify_bytes(checked_file(path), pin)
