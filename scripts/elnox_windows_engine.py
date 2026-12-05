"""Prepare or inspect the reviewed Windows application runtime rehearsal bundle."""

import argparse
from pathlib import Path
import sys


def main() -> int:
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        print("Use trusted Python with -I -S -B", file=sys.stderr)
        return 2
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from scripts.elnox_dist import source
    from scripts.elnox_winengine import runtime

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for action in ("acquire", "prepare", "verify", "stage"):
        command = commands.add_parser(action)
        command.add_argument("--application", required=True, type=Path)
        if action in {"acquire", "prepare"}:
            command.add_argument("--inputs", required=True, type=Path)
        if action != "acquire":
            command.add_argument("--package", required=True, type=Path)
        if action in {"verify", "stage"}:
            command.add_argument("--pin", required=True)
        if action == "stage":
            command.add_argument("--directory", required=True, type=Path)
    args = parser.parse_args()
    if args.command == "acquire":
        runtime.acquire(args.application, args.inputs)
    elif args.command == "prepare":
        print(runtime.build(args.application, args.inputs, args.package))
    elif args.command == "verify":
        record, _, _ = runtime.verify(args.application, args.package, args.pin)
        print(source.canonical_json(record).decode(), end="")
    else:
        runtime.stage(args.application, args.package, args.pin, args.directory)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
