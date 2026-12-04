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


def _run(bundle, *arguments):
    return subprocess.run(
        [sys.executable, "-I", "-S", "-B", bundle / "code/elnox_bootstrap.py", "desktop", *arguments],
        cwd=bundle, env={}, capture_output=True, text=True, check=False, timeout=20,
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arch", choices=("arm64", "x86_64"), required=True)
    args = parser.parse_args()
    if sys.platform != "darwin" or not os.getuid() or os.getuid() != os.geteuid():
        parser.error("native unelevated macOS is required")
    if platform.machine() != args.arch or os.uname().machine != args.arch:
        parser.error(f"expected native {args.arch} macOS, got {platform.machine()}")
    with TemporaryDirectory(prefix="elnox-macos-receipt-") as scratch:
        verify(Path(scratch).resolve(strict=True))
    print(f"macOS {args.arch} receipt admission checks passed")


if __name__ == "__main__":
    main()
