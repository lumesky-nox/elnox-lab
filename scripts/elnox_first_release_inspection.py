#!/usr/bin/env python3
"""Inspect compiled Desktop components without assembling an installable application."""

import argparse
import json
from pathlib import Path
import re
import stat
import struct
import subprocess
import sys


if __name__ == "__main__":
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        sys.exit("Use trusted Python with -I -S -B for Desktop build inspection.")
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.elnox_desktop_dist import asar, electron, inputs
from scripts.elnox_dist import source
from scripts.elnox_dist.runtime_archive import MIB, Member, check_names, checked_file


FORMAT = "elnox-desktop-source-inspection-v1"
PORTABLE_FORMAT = "elnox-desktop-portable-inspection-v1"
TARGET = "linux-x64"
INHERITED = {"electron-main.mjs", "electron-preload.js", "preview-guest-preload.js"}
RESTRICTED = {"electron-main.mjs", "electron-elnox-chat-preload.cjs", "electron-elnox-launch.mjs"}
ICON = "apps/desktop/assets/icon.png"
BUILD_RECORD = "hermes-build.json"


def _files(directory: Path) -> dict[str, Member]:
    if directory.absolute() != directory.resolve(strict=True) or not directory.is_dir():
        raise source.DistributionRefusal("compiled input must be an unaliased directory")
    members = {}
    for path in sorted(directory.rglob("*")):
        info = path.lstat()
        if stat.S_ISDIR(info.st_mode):
            continue
        members[path.relative_to(directory).as_posix()] = Member(checked_file(path, 32 * MIB), bool(info.st_mode & 0o100))
    check_names(members)
    return members


def inspect_outputs(inherited: dict, restricted: dict) -> dict:
    if INHERITED - inherited.keys() or RESTRICTED != restricted.keys() or (RESTRICTED - INHERITED) & inherited.keys():
        raise source.DistributionRefusal("expected separate inherited Desktop and restricted admission bundles")
    if not {"index.html", "renderer-manifest.json"} <= inherited.keys():
        raise source.DistributionRefusal("compiled renderer index or build manifest is missing")
    renderer = json.loads(inherited["renderer-manifest.json"].data)
    if (not isinstance(renderer, dict) or not renderer or any(
            not isinstance(item, dict) or item.get("file") not in inherited for item in renderer.values())):
        raise source.DistributionRefusal("renderer build manifest refers to absent output")
    entry = renderer.get("index.html", {})
    script = entry.get("file", "")
    if (entry.get("isEntry") is not True or not script.startswith("assets/") or not script.endswith(".js")
            or f'src="./{script}"'.encode() not in inherited["index.html"].data):
        raise source.DistributionRefusal("renderer index lacks its declared local JavaScript entry")
    natives = {}
    for path, member in inherited.items():
        targets = electron.architectures(member.data)
        if not targets:
            if path.endswith((".node", ".so", ".dylib", ".dll", ".exe")):
                raise source.DistributionRefusal(f"invalid native build output {path}")
            continue
        if targets != {TARGET}:
            raise source.DistributionRefusal(f"native build output has wrong architecture at {path}")
        natives[path] = {**member.record(), "target": TARGET}
    if "node_modules/node-pty/build/Release/pty.node" not in natives:
        raise source.DistributionRefusal("compiled Desktop is missing its Linux node-pty binding")
    return {"renderer_entry": entry, "native": natives, "inherited": {name: item.record() for name, item in inherited.items()},
            "restricted": {name: item.record() for name, item in restricted.items()}}


def _selected_source(repo: Path, commit: str, stamp: Path) -> dict:
    if (not re.fullmatch(r"[0-9a-f]{40}", commit) or source.git(repo, "rev-parse", "HEAD").decode().strip() != commit
            or source.git(repo, "status", "--porcelain")):
        raise source.DistributionRefusal("use a clean source checkout at the selected full Git commit")
    stamped = json.loads(checked_file(stamp, MIB))
    if stamped.get("commit") != commit or stamped.get("dirty") is not False:
        raise source.DistributionRefusal("build stamp does not bind the reviewed source revision")
    return {"commit": commit, "tree": source.git(repo, "rev-parse", f"{commit}^{{tree}}").decode().strip(),
            **inputs.lock_identity(repo, commit), "stamp": stamped}


def _icon_record(icon: bytes) -> dict:
    if len(icon) < 33 or icon[:16] != b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" or not all(struct.unpack_from(">II", icon, 16)):
        raise source.DistributionRefusal("selected source icon has no valid PNG dimensions")
    return {"path": ICON, "sha256": source.digest(icon)}


def inspect(repo: Path, commit: str, stamp: Path, dist: Path, admission: Path, archive: Path | None) -> dict:
    selected = _selected_source(repo, commit, stamp)
    inherited, restricted = _files(dist), _files(admission)
    observed = inspect_outputs(inherited, restricted)
    notices = {name: source.digest(source.git(repo, "show", f"{commit}:{name}")) for name in source.NOTICES}
    icon = _icon_record(source.git(repo, "show", f"{commit}:{ICON}"))
    result = {"format": FORMAT, "schema": 1, "product": "elnox", "target": TARGET,
              "source": selected, "electron": {"version": inputs.ELECTRON, "input_sha256": inputs.PINNED_ELECTRON[TARGET]},
              "source_notices": notices, "source_icon": icon, "outputs": observed,
              "status": "missing-required-artifact", "activation": "unavailable", "signing": "unsigned",
              "scope": "inspection-only", "blockers": ["portable-elnox-startup-entry-required",
                                                          "inherited-navigation-runtime-contract-required",
                                                          "approved-application-and-notice-inventory-required"]}
    if archive is not None:
        outer = checked_file(archive, 128 * MIB)
        siblings = _files(archive.with_name(archive.name + ".unpacked"))
        content = asar.inspect(outer, siblings)
        expected = {f"inherited/{name}": item.data for name, item in inherited.items()}
        expected.update({f"restricted/{name}": item.data for name, item in restricted.items()})
        if content.keys() != expected.keys() or any(item.data != expected[name] for name, item in content.items()):
            raise source.DistributionRefusal("inspection ASAR differs from the compiled component inventories")
        result["inspection_asar"] = {"sha256": source.digest(outer), "members": len(content),
                                     "unpacked": {name: item.record() for name, item in siblings.items()}}
    return result


def portable_record(report: dict, raw: bytes) -> dict:
    """Normalize the prepared paths only after their original build record is observed."""
    outputs = report["outputs"]
    files = outputs["inherited"]
    original = files[BUILD_RECORD]
    if source.digest(raw) != original["sha256"]:
        raise source.DistributionRefusal("Desktop build record changed during inspection")
    record = json.loads(raw)
    inputs = record["inputs"]
    prepared = inputs["prepared"]
    if (record.get("schema") != 1 or record.get("product") != "desktop"
            or not isinstance(prepared, list) or not all(
                isinstance(item, dict) and set(item) == {"name", "path", "hash"} and isinstance(item["path"], str)
                and asar.valid_pin(item["hash"]) for item in prepared)
            or sorted(item["name"] for item in prepared) != ["icons", "nativeDeps", "stamp"]
            or not asar.valid_pin(record.get("outputHash")) or not asar.valid_pin(inputs.get("sourceHash"))):
        raise source.DistributionRefusal("unrecognized Desktop build record for portable inspection")
    identities = [{"name": item["name"], "hash": item["hash"]} for item in prepared]
    normalized = source.canonical_json({**record, "inputs": {**inputs, "prepared": identities}})
    files = {**files, BUILD_RECORD: Member(normalized, original["executable"]).record()}
    result = {**report, "format": PORTABLE_FORMAT, "outputs": {**outputs, "inherited": files}}
    if "inspection_asar" in result:
        # The archive envelope contains the original host-specific record. The
        # raw report retains its exact digest, and the member hashes stay here.
        result["inspection_asar"] = {key: value for key, value in result["inspection_asar"].items() if key != "sha256"}
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("repo", "stamp", "dist", "admission"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--inspection-asar", type=Path)
    parser.add_argument("--portable-record", action="store_true", help="Omit host paths from comparable build evidence")
    parser.add_argument("--commit", required=True)
    parser.add_argument("--pin", help="Independently retained SHA-256 of the inspection report")
    args = parser.parse_args()
    try:
        result = inspect(args.repo, args.commit, args.stamp, args.dist, args.admission, args.inspection_asar)
        if args.portable_record:
            result = portable_record(result, checked_file(args.dist / BUILD_RECORD, MIB))
        raw = source.canonical_json(result)
        if args.pin is not None and source.digest(raw) != args.pin:
            raise source.DistributionRefusal("compiled Desktop inputs differ from the independent inspection pin")
    except (ValueError, OSError, KeyError, TypeError, struct.error, subprocess.SubprocessError) as exc:
        print(f"elnox Desktop build inspection refused: {exc}", file=sys.stderr)
        return 2
    sys.stdout.buffer.write(raw)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
