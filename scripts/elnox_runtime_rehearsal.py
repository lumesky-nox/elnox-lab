"""Exercise the offline runtime and candidate chain on a native CI host."""

import argparse
from datetime import datetime, timedelta, timezone, UTC
from hashlib import file_digest
from pathlib import Path
import sys


def _file_hash(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from scripts.elnox_dist import native_check, runtime, runtime_candidate, runtime_feed, source
    from scripts.elnox_dist.runtime_archive import checked_file

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--target", required=True)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--inputs", type=Path)
    selection.add_argument("--prepared", type=Path, help="Input and native evidence produced by separate jobs or principals")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--ref", required=True)
    parser.add_argument("--reproduce", action="store_true")
    args = parser.parse_args()
    if source.host_target() != args.target:
        parser.error("requested target does not match this native runner")
    output = args.output
    output.mkdir(mode=0o700)
    candidate_zip = output / "candidate.zip"
    payload = args.prepared or output
    source_zip = payload / "source.zip"
    runtime_zip = payload / "runtime.zip"
    evidence_path = payload / "native-evidence.json"
    if args.prepared:
        if args.reproduce:
            parser.error("--reproduce requires runtime inputs")
        source_pin = (payload / "source.pin").read_text(encoding="ascii").strip()
        runtime_pin = (payload / "runtime.pin").read_text(encoding="ascii").strip()
    else:
        source_pin = source.prepare(args.repo, args.commit, source_zip)
        runtime_pin = runtime.prepare(args.repo, args.commit, args.target, source_zip, source_pin,
                                      args.inputs, runtime_zip)
    runtime_hash = _file_hash(runtime_zip)
    if args.reproduce:
        repeated = output / "repeat.zip"
        repeat_pin = runtime.prepare(args.repo, args.commit, args.target, source_zip, source_pin,
                                     args.inputs, repeated)
        if repeat_pin != runtime_pin or _file_hash(repeated) != runtime_hash:
            raise source.DistributionRefusal("repeated runtime assembly produced different bytes")
        repeated.unlink()
    verified = runtime.verify(runtime_zip, runtime_pin)
    if verified.manifest["target"] != args.target or verified.manifest["source"]["commit"] != args.commit:
        raise source.DistributionRefusal("prepared runtime does not bind the requested target and commit")
    if not args.prepared:
        evidence = native_check.run(verified, runtime_pin)
        evidence_path.write_bytes(source.canonical_json(evidence))
    candidate_pin = runtime_candidate.prepare(source_zip, runtime_zip, runtime_pin, evidence_path, candidate_zip)
    validated = runtime_candidate.verify_bytes(checked_file(candidate_zip), candidate_pin)
    expires = (datetime.now(UTC) + timedelta(minutes=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
    feed = output / "feed"
    trust = output / "trust.json"
    trust_pin = runtime_feed.fixture(candidate_zip, candidate_pin, args.ref, expires, feed, trust)
    baseline = source.verify(source_zip, source_pin)
    selected = runtime_feed.plan(feed, trust, trust_pin, args.repo, baseline, target=args.target)
    try:
        runtime_candidate.verify_bytes(checked_file(candidate_zip), "0" * 64)
    except source.DistributionRefusal:
        pass
    else:
        raise RuntimeError("candidate verifier accepted an untrusted manifest")
    diagnostics = {
        "schema": 1, "target": args.target, "source_commit": args.commit, "source_manifest_sha256": source_pin,
        "runtime_archive_sha256": runtime_hash, "runtime_manifest_sha256": runtime_pin,
        "candidate_archive_sha256": _file_hash(candidate_zip), "candidate_manifest_sha256": candidate_pin,
        "reproduced": args.reproduce, "native": validated.evidence, "candidate": validated.manifest, "selected": selected,
        "sbom": runtime_candidate.sbom(validated),
    }
    (output / "verification.json").write_bytes(source.canonical_json(diagnostics))
    print(f"Verified elnox runtime and local candidate for {args.target}.")


if __name__ == "__main__":
    main()
