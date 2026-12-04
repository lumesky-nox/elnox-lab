"""Exercise existing Darwin receipt admission on a disposable native host."""

import argparse
import json
import os
from pathlib import Path
import platform
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory

SOURCE = Path(__file__).resolve().parents[3]


def _run(bundle, *arguments, descriptors=()):
    return subprocess.run(
        [sys.executable, "-I", "-S", "-B", bundle / "code/elnox_bootstrap.py", "desktop", *arguments],
        cwd=bundle, env={}, pass_fds=descriptors, capture_output=True, text=True, check=False, timeout=20,
    )


def _refused(bundle, expected, *arguments):
    result = _run(bundle, *arguments)
    if result.returncode != 1 or result.stdout or expected not in result.stderr:
        raise RuntimeError(f"macOS admission did not refuse {expected!r}: {result.stderr.strip()}")


def verify(root):
    peer = root / "stock-hermes"
    peer.mkdir(mode=0o700)
    sentinel = peer / "settings"
    sentinel.write_bytes(b"independent macOS state")
    provision = runpy.run_path(str(Path(__file__).with_name("packaged_bootstrap.py")))["provision"]
    bundle = provision(root, foreign_roots=(str(peer),))
    first, repeat = _run(bundle), _run(bundle)
    if first.returncode or repeat.returncode or first.stdout != repeat.stdout:
        raise RuntimeError(f"macOS receipt admission did not repeat: {first.stderr} {repeat.stderr}")
    context = json.loads(first.stdout)
    if (context["identity"]["principal"] != f"uid:{os.getuid()}"
            or context["identity"]["product"] != "elnox" or Path(context["data_root"]) != bundle / ".elnox"
            or Path(context["desktop_user_data"]) != bundle / "desktop-state"):
        raise RuntimeError("macOS receipt selected an unexpected principal or installation")

    receipt = bundle / "code/.elnox-install.json"
    subprocess.run(["/bin/chmod", "+a", "everyone allow write", receipt], check=True, timeout=15)
    _refused(bundle, "extended ACL")
    _refused(bundle, "packaged launch probes require verified native platform tests", "--launch-probe")
    if list(peer.iterdir()) != [sentinel] or sentinel.read_bytes() != b"independent macOS state":
        raise RuntimeError("macOS admission modified its Hermes peer")
    if any((bundle / name).exists() for name in ("desktop-state", "runtime", "payload.started")):
        raise RuntimeError("read-only macOS admission created runtime state")


def verify_source_install(root):
    peer = root / "stock-hermes"
    sentinel = peer / "settings"
    original = sentinel.read_bytes()
    prefix = root / "installed"
    installer = [sys.executable, "-I", "-S", "-B", SOURCE / "scripts/install_elnox.py", "--prefix", prefix,
                 "--foreign-root", peer]

    def setup(*options):
        return subprocess.run([*installer, *options], cwd=root, env={}, check=True,
                              capture_output=True, text=True, timeout=35)

    setup()
    setup("--enroll-desktop-state")
    state = prefix / "desktop-state"
    saved = state / "retained"
    saved.write_bytes(b"macOS fixture preference")
    before = json.loads((prefix / "code/.elnox-install.json").read_bytes())
    setup()
    setup("--enroll-desktop-state")
    after = json.loads((prefix / "code/.elnox-install.json").read_bytes())
    profiles = (prefix / ".elnox/profiles").iterdir()
    if (before != after or saved.read_bytes() != b"macOS fixture preference"
            or {path.name for path in profiles} != {"fenko", "scout", "echo", "null"}):
        raise RuntimeError("macOS source setup changed the roster, receipt or desktop state")

    first = os.open(state, os.O_DIRECTORY | os.O_RDONLY)
    contender = os.open(state, os.O_DIRECTORY | os.O_RDONLY)
    try:
        lease = _run(prefix, "--lease-desktop-state", str(first), descriptors=(first,))
        if lease.returncode or json.loads(lease.stdout)["profile"] != "fenko":
            raise RuntimeError(f"macOS lease did not bind Fenko: {lease.stderr}")
        rejected = _run(prefix, "--lease-desktop-state", str(contender), descriptors=(contender,))
        if rejected.returncode != 1 or "already leased" not in rejected.stderr:
            raise RuntimeError(f"macOS accepted a competing state lease: {rejected.stderr}")
    finally:
        os.close(first)
        os.close(contender)

    retry = os.open(state, os.O_DIRECTORY | os.O_RDONLY)
    try:
        reopened = _run(prefix, "--lease-desktop-state", str(retry), descriptors=(retry,))
        if reopened.returncode:
            raise RuntimeError(f"macOS lease could not be reacquired: {reopened.stderr}")
        subprocess.run(["/bin/chmod", "+a", "everyone allow write", saved], check=True, timeout=15)
        rejected = _run(prefix, "--lease-desktop-state", str(retry), descriptors=(retry,))
        if rejected.returncode != 1 or "extended ACL" not in rejected.stderr:
            raise RuntimeError(f"macOS lease accepted a foreign-writable desktop entry: {rejected.stderr}")
    finally:
        os.close(retry)

    if list(peer.iterdir()) != [sentinel] or sentinel.read_bytes() != original:
        raise RuntimeError("macOS source setup modified the Hermes peer")
    print("macOS source installation, protected roster, enrolled lease and ACL refusal passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arch", choices=("arm64", "x86_64"), required=True)
    args = parser.parse_args()
    if sys.platform != "darwin" or not os.getuid() or os.getuid() != os.geteuid():
        parser.error("native unelevated macOS is required")
    if platform.machine() != args.arch or os.uname().machine != args.arch:
        parser.error(f"expected native {args.arch} macOS, got {platform.machine()}")
    with TemporaryDirectory(prefix="elnox-macos-receipt-") as scratch:
        root = Path(scratch).resolve(strict=True)
        verify(root)
        verify_source_install(root)
    print(f"macOS {args.arch} receipt admission checks passed")


if __name__ == "__main__":
    main()
