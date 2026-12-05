"""Prepare, verify and install pinned elnox source packages or preview upgrades."""

import argparse
from dataclasses import asdict
from pathlib import Path
import subprocess
import sys
import zipfile


def _engine_arguments(commands) -> None:
    build = commands.add_parser("prepare-engine", help="Build an immutable Python application archive")
    build.add_argument("--repo", type=Path, required=True)
    build.add_argument("--commit", required=True)
    build.add_argument("--output", type=Path, required=True)
    for verb in ("verify-engine", "stage-engine"):
        action = commands.add_parser(verb)
        action.add_argument("--package", type=Path, required=True)
        action.add_argument("--manifest-sha256", required=True)
        action.add_argument("--commit", required=True)
        if verb == "verify-engine":
            action.add_argument("--repo", type=Path, help="Also compare the complete inventory to this Git checkout")
        else:
            action.add_argument("--destination", type=Path, required=True)


def _engine_command(args) -> str:
    from scripts.elnox_dist import engine_payload, source

    if args.command == "prepare-engine":
        return engine_payload.build(args.repo, args.commit, args.output)
    if args.command == "stage-engine":
        engine_payload.stage(args.package, args.manifest_sha256, args.commit, args.destination)
        return str(args.destination)
    manifest, _ = engine_payload.verify(args.package, args.manifest_sha256, args.commit, repo=args.repo)
    return source.canonical_json(manifest).decode().rstrip("\n")


def main() -> int:
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
            and (3, 11) <= sys.version_info[:2] < (3, 15)):
        print("Use trusted Python >=3.11,<3.15 with -I -S -B for elnox distribution.", file=sys.stderr)
        return 2
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from scripts.elnox_dist import source

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("prepare", help="Build from a full, trusted local Git commit")
    prepare.add_argument("--repo", type=Path, required=True)
    prepare.add_argument("--commit", required=True)
    prepare.add_argument("--output", type=Path, required=True)
    engine = commands.add_parser("stage-engine-stamp", help="Stage reviewed plugin engine compatibility metadata")
    engine.add_argument("--repo", type=Path, required=True)
    engine.add_argument("--commit", required=True)
    engine.add_argument("--output", type=Path, required=True)
    _engine_arguments(commands)
    for command in ("verify", "install"):
        sub = commands.add_parser(command)
        sub.add_argument("--package", type=Path, required=True)
        sub.add_argument("--manifest-sha256", required=True)
        if command == "install":
            sub.add_argument("--prefix", type=Path, required=True)
            sub.add_argument("--foreign-root", type=Path, action="append", default=[])
    planner = commands.add_parser("plan", help="Compare a candidate with a receipt-bound elnox installation")
    planner.add_argument("--repo", type=Path, required=True)
    planner.add_argument("--prefix", type=Path, required=True)
    planner.add_argument("--installation-id", required=True)
    planner.add_argument("--installed-package", type=Path, required=True)
    planner.add_argument("--installed-manifest-sha256", required=True)
    planner.add_argument("--package", type=Path, required=True, help="Candidate package")
    planner.add_argument("--manifest-sha256", required=True, help="Trusted candidate manifest digest")
    planner.add_argument("--other-prefix", type=Path, action="append", default=[])
    planner.add_argument("--rehearse", action="store_true", help="Verify a private transient copy of the candidate")
    planner.add_argument("--json", action="store_true", help="Report the complete plan or refusal in JSON")
    packaging = commands.add_parser("validate-identity", help="Check an explicitly approved binary packaging config offline")
    packaging.add_argument("--config", type=Path, required=True)
    packaging.add_argument("--config-sha256", required=True)
    packaging.add_argument("--target", required=True)
    args = parser.parse_args()
    try:
        if args.command in {"prepare-engine", "verify-engine", "stage-engine"}:
            print(_engine_command(args))
            return 0
        if args.command == "prepare":
            print(source.prepare(args.repo, args.commit, args.output))
            return 0
        if args.command == "stage-engine-stamp":
            from scripts.elnox_dist import engine_stamp

            print(engine_stamp.write(args.repo, args.commit, args.output))
            return 0
        if args.command == "validate-identity":
            from scripts.elnox_dist import identity

            selected = identity.validate(args.config, args.config_sha256)
            if not any(package.target == args.target for package in selected.packages):
                raise source.DistributionRefusal("requested target has no approved package identity")
            print(source.canonical_json({"schema": 1, "validated_target": args.target,
                                         "identity": asdict(selected)}).decode(), end="")
            return 0
        package = source.verify(args.package, args.manifest_sha256)
        if args.command == "verify":
            print(source.canonical_json({"product": "elnox", "verified": True,
                                         "commit": package.commit, "manifest_sha256": package.manifest_sha256}).decode(),
                  end="")
            return 0
        if args.command == "plan":
            from scripts.elnox_dist import upgrade

            installed = source.verify(args.installed_package, args.installed_manifest_sha256)
            result = upgrade.plan(args.prefix, args.installation_id, args.repo, installed, package,
                                  other_prefixes=args.other_prefix, rehearse=args.rehearse)
            if args.json:
                print(source.canonical_json(result).decode(), end="")
            else:
                print(f"elnox source upgrade preview for {result['target']}")
                print(f"{installed.commit} → {package.commit}")
                print(f"Changed files: {', '.join(result['changed_files']) or 'none'}")
                if result["requires_exclusive_lease"]:
                    print("A future apply requires an exclusive runtime lease and restart.")
                print("Activation is unavailable.")
            return 0
        source.host_target()
        # Stage immutable verified bytes in a new account-owned directory.
        # The native installer still owns all admission and prefix writes.
        from scripts.elnox_dist.staging import private_stage

        with private_stage([args.prefix, *args.foreign_root]) as root:
            source.stage(package, root)
            command = [sys.executable, "-I", "-S", "-B", str(root / source.INSTALL_ENTRY), "--prefix", str(args.prefix)]
            for peer in args.foreign_root:
                command.extend(("--foreign-root", str(peer)))
            return subprocess.run(command, check=False, timeout=120).returncode
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
        if args.command == "plan" and args.json:
            print(source.canonical_json({"schema": 1, "product": "elnox", "result": "refused",
                                         "activation": "unavailable", "message": str(exc)}).decode(), end="")
        else:
            print(f"elnox distribution refused: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
