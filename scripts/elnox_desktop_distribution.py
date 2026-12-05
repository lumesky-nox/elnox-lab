#!/usr/bin/env python3
"""Prepare and inspect independently pinned elnox Desktop rehearsal artifacts."""

import argparse
import json
from pathlib import Path
import struct
import subprocess
import sys
from tarfile import TarError
from zipfile import BadZipFile


if __name__ == "__main__":
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        sys.exit("Use trusted Python with -I -S -B for Desktop distribution diagnostics.")
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.elnox_dist.runtime_archive import MIB, checked_file
from scripts.elnox_dist.source import canonical_json
from scripts.elnox_desktop_dist import application, candidate, electron, feed, inputs, layout, modules


def _new(subcommands, name, handler, *, paths="", required="", optional_paths="", optional="", flags="") -> None:
    parser = subcommands.add_parser(name)
    parser.set_defaults(handler=handler)
    for names, settings in ((paths, {"type": Path, "required": True}), (required, {"required": True}),
                            (optional_paths, {"type": Path}), (optional, {}), (flags, {"action": "store_true"})):
        for field in names.split():
            parser.add_argument("--" + field, **settings)


def _selected(args):
    trust = candidate.read_trust(args.trust, args.trust_pin)
    return candidate.verify(args.package, args.pin, trust, args.trust_pin)


def _native(args) -> dict:
    raw = inputs.read_inputs(args.inputs, args.target)
    pty = checked_file(args.linux_pty, 8 * MIB) if args.linux_pty else None
    selected, native = modules.select(args.target, raw, pty, args.linux_pty_pin)
    report = electron.smoke(raw["electron.zip"], args.target, native)
    report["selected_modules"] = selected["native"]
    return report


def _trust(args) -> str:
    return candidate.trust_from_git(args.repo, args.commit, args.target, args.source_pin, args.runtime_pin,
                                    args.app_pin, args.evidence_pin, args.linux_pty_pin, args.output,
                                    asset_review_pin=args.asset_review_pin)


def _prepare(args) -> str:
    trust = candidate.read_trust(args.trust, args.trust_pin)
    return candidate.prepare(trust, args.trust_pin, args.source_package, args.runtime_package, args.inputs, args.output,
                             args.app, args.evidence, args.linux_pty, args.inputs_only, asset_review_path=args.asset_review)


def _plan(args) -> dict:
    trust = candidate.read_trust(args.trust, args.trust_pin)
    prior = candidate.read_trust(args.installed_trust, args.installed_trust_pin)
    installed = candidate.verify(args.installed_package, args.installed_pin, prior, args.installed_trust_pin)
    return feed.plan(feed=args.feed, feed_pin=args.feed_pin, repo=args.repo, target=trust["target"], installed=installed,
                     package=args.package, trust=trust, trust_pin=args.trust_pin)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    _new(commands, "acquire", lambda a: inputs.acquire(a.inputs, a.target), paths="inputs", required="target")
    _new(commands, "verify-electron", lambda a: electron.inspect(checked_file(a.electron, inputs.ELECTRON_LIMIT), a.target),
         paths="electron", required="target")
    _new(commands, "native-check", _native, paths="inputs", required="target", optional_paths="linux-pty", optional="linux-pty-pin")
    _new(commands, "seal-app", lambda a: application.seal(a.app, a.output), paths="app output")
    _new(commands, "trust-from-git", _trust, paths="repo output", required="commit target source-pin runtime-pin",
         optional="app-pin evidence-pin linux-pty-pin asset-review-pin")
    _new(commands, "prepare", _prepare, paths="trust inputs source-package runtime-package output", required="trust-pin",
         optional_paths="app evidence linux-pty asset-review", flags="inputs-only")
    _new(commands, "verify", lambda a: _selected(a).manifest, paths="trust package", required="trust-pin pin")
    _new(commands, "inventory", lambda a: _selected(a).inventory, paths="trust package", required="trust-pin pin")
    _new(commands, "sbom", lambda a: candidate.sbom(_selected(a)), paths="trust package", required="trust-pin pin")
    _new(commands, "stage-layout", lambda a: layout.prepare(a.package, a.pin, candidate.read_trust(a.trust, a.trust_pin),
                                                            a.trust_pin, a.output),
         paths="package trust output", required="pin trust-pin")
    _new(commands, "verify-layout", lambda a: layout.verify(a.package, a.pin), paths="package", required="pin")
    _new(commands, "fixture-feed", lambda a: feed.fixture(a.package, a.pin, candidate.read_trust(a.trust, a.trust_pin),
                                                          a.trust_pin, a.ref, a.expires, a.output),
         paths="package trust output", required="pin trust-pin ref expires")
    _new(commands, "plan-feed", _plan, paths="repo package trust feed installed-package installed-trust",
         required="trust-pin feed-pin installed-pin installed-trust-pin")
    args = parser.parse_args()
    try:
        result = args.handler(args)
        if isinstance(result, str):
            print(result)
        elif result is not None:
            print(canonical_json(result).decode(), end="")
    except (OSError, ValueError, KeyError, TypeError, struct.error, subprocess.SubprocessError, TarError, BadZipFile) as exc:
        if args.command == "plan-feed":
            print(json.dumps({"schema": 1, "product": "elnox", "activation": "unavailable", "result": "refused", "message": str(exc)}))
        else:
            print(f"elnox Desktop distribution refused: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
