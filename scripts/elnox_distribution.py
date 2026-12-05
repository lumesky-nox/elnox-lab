"""Prepare, verify and install pinned elnox source rehearsal packages."""

import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile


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
    for command in ("verify", "install"):
        sub = commands.add_parser(command)
        sub.add_argument("--package", type=Path, required=True)
        sub.add_argument("--manifest-sha256", required=True)
        if command == "install":
            sub.add_argument("--prefix", type=Path, required=True)
            sub.add_argument("--foreign-root", type=Path, action="append", default=[])
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            print(source.prepare(args.repo, args.commit, args.output))
            return 0
        package = source.verify(args.package, args.manifest_sha256)
        if args.command == "verify":
            print(source.canonical_json({"product": "elnox", "verified": True,
                                         "commit": package.commit, "manifest_sha256": package.manifest_sha256}).decode(),
                  end="")
            return 0
        source.host_target()
        # Stage immutable verified bytes in a new account-owned directory.
        # The native installer still owns all admission and prefix writes.
        with tempfile.TemporaryDirectory(prefix="elnox-source-") as scratch:
            root = Path(scratch).resolve(strict=True)
            source.stage(package, root)
            command = [sys.executable, "-I", "-S", "-B", str(root / source.INSTALL_ENTRY), "--prefix", str(args.prefix)]
            for peer in args.foreign_root:
                command.extend(("--foreign-root", str(peer)))
            return subprocess.run(command, check=False, timeout=120).returncode
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
        print(f"elnox distribution refused: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
