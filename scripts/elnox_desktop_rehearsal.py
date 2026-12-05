#!/usr/bin/env python3
"""Run the native Desktop input and independent candidate verification chain."""

import argparse
from datetime import datetime, timedelta, UTC
from hashlib import file_digest
import os
from pathlib import Path
import sys


def _sha(path: Path) -> str:
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def main() -> None:
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        sys.exit("Use trusted Python with -I -S -B for Desktop distribution diagnostics.")
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from scripts.elnox_desktop_dist import candidate, electron, feed, inputs, linux_build, modules
    from scripts.elnox_dist import runtime, runtime_inputs, source

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--ref", required=True)
    parser.add_argument("--reproduce", action="store_true")
    args = parser.parse_args()
    target = args.target
    if source.host_target() != target:
        parser.error("Desktop rehearsal needs the matching native host")
    out = args.output.resolve()
    out.mkdir(mode=0o700)
    desktop_inputs, python_inputs = out / "desktop-inputs", out / "python-inputs"
    inputs.acquire(desktop_inputs, target)
    pty = out / "pty.node" if target.startswith("linux-") else None
    build = linux_build.build(args.repo, args.commit, target, desktop_inputs / "node-pty.tgz", out / "build-inputs", pty) if pty else None
    pty_pin = build["sha256"] if build else None
    external = inputs.read_inputs(desktop_inputs, target)
    native_modules, binaries = modules.select(target, external, pty.read_bytes() if pty else None, pty_pin)
    # Deliberately populate an unrelated product sentinel, then verify the native
    # subprocess remained isolated from inherited Desktop state variables.
    foreign = out / "foreign-product-sentinel"
    foreign.mkdir(mode=0o700)
    survivor = foreign / "state.json"
    survivor.write_bytes(b'{"product":"Hermes","fixture":true}\n')
    preserved = _sha(survivor)
    os.environ["HERMES_DESKTOP_USER_DATA"] = str(foreign)
    report = electron.smoke(external.pop("electron.zip"), target, binaries)
    del external, binaries
    if _sha(survivor) != preserved or sorted(path.name for path in foreign.iterdir()) != [survivor.name]:
        raise source.DistributionRefusal("disposable stock-product sentinel changed")
    report["selected_modules"] = native_modules["native"]
    evidence = out / "native-evidence.json"
    evidence.write_bytes(source.canonical_json(report))
    source_path, runtime_path = out / "source.zip", out / "runtime.zip"
    source_pin = source.prepare(args.repo, args.commit, source_path)
    runtime_inputs.acquire(args.repo, args.commit, target, python_inputs)
    runtime_pin = runtime.prepare(args.repo, args.commit, target, source_path, source_pin, python_inputs, runtime_path)
    record = out / "trust.json"
    trust_pin = candidate.trust_from_git(args.repo, args.commit, target, source_pin, runtime_pin, None, _sha(evidence), pty_pin, record)
    trusted = candidate.read_trust(record, trust_pin)
    artifact = out / "desktop-candidate.zip"
    pin = candidate.prepare(trusted, trust_pin, source_path, runtime_path, desktop_inputs, artifact, None, evidence, pty, True)
    verified = candidate.verify(artifact, pin, trusted, trust_pin)
    artifact_digest = _sha(artifact)
    if args.reproduce:
        repeated = out / "repeat.zip"
        repeat_pin = candidate.prepare(trusted, trust_pin, source_path, runtime_path, desktop_inputs, repeated, None, evidence, pty, True)
        if repeat_pin != pin or _sha(repeated) != artifact_digest:
            raise source.DistributionRefusal("repeated Desktop assembly produced different archives")
        repeated.unlink()
    expiration = (datetime.now(UTC) + timedelta(minutes=15)).strftime("%Y-%m-%dT%H:%M:%SZ")
    local_index = out / "feed.json"
    feed_pin = feed.fixture(artifact, pin, trusted, trust_pin, args.ref, expiration, local_index)
    selected = feed.plan(feed=local_index, feed_pin=feed_pin, repo=args.repo, target=target, installed=verified,
                         package=artifact, trust=trusted, trust_pin=trust_pin)
    refusals = {}
    for description, check in {
        "missing-desktop-app": lambda: candidate.prepare(trusted, trust_pin, source_path, runtime_path, desktop_inputs,
                                                         out / "invalid.zip", None, evidence, pty, False),
        "substituted-manifest-pin": lambda: candidate.verify(artifact, "0" * 64, trusted, trust_pin),
        "substituted-feed-pin": lambda: feed._selection(local_index, "0" * 64, target, datetime.now(UTC)),
    }.items():
        try:
            check()
        except source.DistributionRefusal as exc:
            refusals[description] = str(exc)
        else:
            raise RuntimeError(f"Desktop rehearsal unexpectedly accepted {description}")
    proof = {"schema": 1, "target": target, "source_manifest_sha256": source_pin, "runtime_manifest_sha256": runtime_pin,
             "trust_sha256": trust_pin, "candidate_manifest_sha256": pin, "candidate_archive_sha256": artifact_digest,
             "reproduced": args.reproduce, "native": report, "linux_pty_build": build, "manifest": verified.manifest,
             "electron": verified.inventory["electron"], "selection": selected, "refusals": refusals,
             "foreign_fixture_survived": True, "sbom": candidate.sbom(verified)}
    (out / "verification.json").write_bytes(source.canonical_json(proof))
    print(source.canonical_json({"target": target, "status": verified.manifest["status"], "electron": report["observed"],
                                 "candidate_manifest_sha256": pin, "candidate_archive_sha256": artifact_digest,
                                 "reproduced": args.reproduce}).decode(), end="")


if __name__ == "__main__":
    main()
