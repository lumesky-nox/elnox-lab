"""Prepare or independently verify a native macOS application runtime rehearsal."""

import argparse
from pathlib import Path
import sys


def main():
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        print("Use trusted Python with -I -S -B", file=sys.stderr)
        return 2
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from scripts.elnox_dist import source
    from scripts.elnox_macengine import runtime

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for action in ("acquire", "prepare", "verify", "stage", "preflight"):
        command = commands.add_parser(action)
        command.add_argument("--application", required=True, type=Path)
        command.add_argument("--target", required=True, choices=runtime.ARCHES)
        if action in {"acquire", "prepare", "preflight"}:
            command.add_argument("--inputs", required=True, type=Path)
        if action in {"prepare", "verify", "stage"}:
            command.add_argument("--package", required=True, type=Path)
        if action in {"verify", "stage"}:
            command.add_argument("--pin", required=True)
            command.add_argument("--zip-pin", required=True)
        if action in {"stage", "preflight"}:
            command.add_argument("--directory", required=True, type=Path)
            command.add_argument("--foreign-root", action="append", default=[], type=Path)
    args = parser.parse_args()
    common = args.application, args.target
    operations = {
        "acquire": lambda: runtime.acquire(*common, args.inputs),
        "prepare": lambda: print(runtime.build(*common, args.inputs, args.package)),
        "verify": lambda: print(source.canonical_json(runtime.verify(
            *common, args.package, args.pin, args.zip_pin)[0]).decode(), end=""),
        "stage": lambda: runtime.stage(*common, args.package, args.pin, args.zip_pin, args.directory, args.foreign_root),
        "preflight": lambda: runtime.preflight(*common, args.inputs, args.directory, args.foreign_root),
    }
    try:
        operations[args.command]()
    except (source.DistributionRefusal, OSError, ValueError) as exc:
        print(f"macOS runtime refused: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
