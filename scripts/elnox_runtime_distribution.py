"""Prepare and verify elnox native runtime diagnostics and local candidates."""

import argparse
from pathlib import Path
import struct
import subprocess
import sys
import tarfile
from zipfile import BadZipFile


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for verb in ("acquire", "prepare"):
        action = commands.add_parser(verb)
        action.add_argument("--repo", type=Path, required=True)
        action.add_argument("--commit", required=True)
        action.add_argument("--target", required=True)
        action.add_argument("--inputs", type=Path, required=True)
        if verb == "prepare":
            action.add_argument("--source-package", type=Path, required=True)
            action.add_argument("--source-pin", required=True)
            action.add_argument("--output", type=Path, required=True)
    for verb in ("verify", "native-check"):
        verify = commands.add_parser(verb)
        verify.add_argument("--package", type=Path, required=True)
        verify.add_argument("--pin", required=True)
    combine = commands.add_parser("prepare-candidate")
    combine.add_argument("--source-package", type=Path, required=True)
    combine.add_argument("--runtime-package", type=Path, required=True)
    combine.add_argument("--runtime-pin", required=True)
    combine.add_argument("--evidence", type=Path, required=True)
    combine.add_argument("--output", type=Path, required=True)
    for verb in ("verify-candidate", "sbom", "fixture-feed"):
        action = commands.add_parser(verb)
        action.add_argument("--package", type=Path, required=True)
        action.add_argument("--pin", required=True)
        if verb == "fixture-feed":
            action.add_argument("--ref", required=True)
            action.add_argument("--expires", required=True)
            action.add_argument("--feed", type=Path, required=True)
            action.add_argument("--trust", type=Path, required=True)
    plan = commands.add_parser("plan-feed")
    for name in ("feed", "trust", "repo", "installed-package"):
        plan.add_argument(f"--{name}", type=Path, required=True)
    for name in ("trust-pin", "installed-pin", "target"):
        plan.add_argument(f"--{name}", required=True)
    plan.add_argument("--prefix", type=Path)
    plan.add_argument("--installation-id")
    return parser.parse_args()


def _candidate_command(args):
    from scripts.elnox_dist import runtime_candidate, runtime_feed, source
    from scripts.elnox_dist.runtime_archive import checked_file

    if args.command == "prepare-candidate":
        return runtime_candidate.prepare(args.source_package, args.runtime_package, args.runtime_pin,
                                         args.evidence, args.output)
    if args.command in {"verify-candidate", "sbom"}:
        selected = runtime_candidate.verify_bytes(checked_file(args.package), args.pin)
        return runtime_candidate.sbom(selected) if args.command == "sbom" else selected.manifest
    if args.command == "fixture-feed":
        return runtime_feed.fixture(args.package, args.pin, args.ref, args.expires, args.feed, args.trust)
    installed = source.verify(args.installed_package, args.installed_pin)
    return runtime_feed.plan(args.feed, args.trust, args.trust_pin, args.repo, installed,
                             target=args.target, installation_id=args.installation_id, prefix=args.prefix)


def main() -> int:
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
            and (3, 11) <= sys.version_info[:2] < (3, 15)):
        print("Use trusted Python >=3.11,<3.15 with -I -S -B for runtime distribution.", file=sys.stderr)
        return 2
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from scripts.elnox_dist import runtime, runtime_inputs, source

    args = arguments()
    try:
        if args.command == "acquire":
            runtime_inputs.acquire(args.repo, args.commit, args.target, args.inputs)
        elif args.command == "prepare":
            print(runtime.prepare(args.repo, args.commit, args.target, args.source_package, args.source_pin,
                                  args.inputs, args.output))
        elif args.command in {"verify", "native-check"}:
            verified = runtime.verify(args.package, args.pin)
            if args.command == "native-check":
                from scripts.elnox_dist import native_check

                result = native_check.run(verified, args.pin)
            else:
                result = verified.manifest
            print(source.canonical_json(result).decode(), end="")
        else:
            result = _candidate_command(args)
            print(result if isinstance(result, str) else source.canonical_json(result).decode().rstrip("\n"))
    except (OSError, ValueError, KeyError, TypeError, BadZipFile, tarfile.TarError,
            struct.error, subprocess.SubprocessError) as exc:
        if args.command == "plan-feed":
            print(source.canonical_json({"schema": 1, "product": "elnox", "result": "refused",
                                         "target": args.target, "activation": "unavailable",
                                         "candidate_verified": False, "upgrade_available": False,
                                         "reason": str(exc)}).decode(), end="")
        else:
            print(f"elnox runtime distribution refused: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
