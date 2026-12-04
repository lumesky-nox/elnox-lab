"""Exercise the elnox receipt gate on disposable, unelevated Windows."""

import argparse
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory


def _run(bundle, *arguments):
    return subprocess.run(
        [sys.executable, "-I", "-S", "-B", bundle / "code/elnox_bootstrap.py", *arguments],
        cwd=bundle, env={name: os.environ[name] for name in ("SystemRoot", "WINDIR") if name in os.environ},
        capture_output=True, text=True, check=False, timeout=25,
    )


def _admitted(bundle, surface):
    result = _run(bundle, surface)
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    return json.loads(result.stdout)


def _refused(bundle, expected, *arguments):
    result = _run(bundle, *arguments)
    if result.returncode != 1 or result.stdout or expected not in result.stderr:
        raise RuntimeError(f"admission did not refuse {expected!r}: {result.stderr.strip()}")


def verify(root):
    peer = root / "stock-hermes"
    peer.mkdir()
    survivor = peer / "config.yaml"
    survivor.write_bytes(b"# Independent Hermes fixture\n")
    provision = runpy.run_path(str(Path(__file__).with_name("packaged_bootstrap.py")))["provision"]
    bundle = provision(root, foreign_roots=(str(peer),))
    receipt = bundle / "code/.elnox-install.json"
    original = receipt.read_bytes()

    desktop = _admitted(bundle, "desktop")
    cli = _admitted(bundle, "cli")
    identity = desktop["identity"]
    if (desktop != _admitted(bundle, "desktop") or cli["identity"] != identity
            or identity["product"] != "elnox" or not identity["principal"].startswith("S-1-")
            or Path(desktop["data_root"]) != bundle / "elnox"
            or Path(desktop["desktop_user_data"]) != bundle / "desktop-state"):
        raise RuntimeError("Windows admission changed or selected an unexpected installation")

    # Each refusal exercises a disposable prefix and preserves the peer.
    marker = bundle / "code/.hermes-update-zip-swap"
    marker.write_text("pending", encoding="utf-8")
    _refused(bundle, "interrupted archive update", "desktop")
    marker.unlink()

    record = json.loads(original)
    record["foreign_roots"].append(desktop["data_root"])
    receipt.write_text(json.dumps(record), encoding="utf-8")
    _refused(bundle, "overlaps a foreign root", "desktop")
    receipt.write_bytes(original)
    if _admitted(bundle, "desktop") != desktop:
        raise RuntimeError("the admitted Windows receipt changed after restoring the fixture")

    icacls = Path(os.environ["SystemRoot"]) / "System32/icacls.exe"
    subprocess.run([icacls, receipt, "/grant", "*S-1-1-0:(W)"],
                   capture_output=True, check=True, timeout=20)
    _refused(bundle, "foreign SID", "desktop")
    _refused(bundle, "packaged launch probes require verified native platform tests", "desktop", "--launch-probe")

    if (list(peer.iterdir()) != [survivor] or survivor.read_bytes() != b"# Independent Hermes fixture\n"
            or any((bundle / name).exists() for name in ("runtime", "desktop-state", "payload.started"))):
        raise RuntimeError("Windows admission modified the peer or created runtime state")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    if sys.platform != "win32":
        parser.error("a native unelevated Windows test account is required")
    with TemporaryDirectory(prefix="elnox-windows-admission-") as scratch:
        verify(Path(scratch).resolve(strict=True))
    print("Windows receipt admission checks passed")


if __name__ == "__main__":
    main()
