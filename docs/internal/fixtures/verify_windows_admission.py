"""Exercise the elnox receipt gate on disposable, unelevated Windows."""

import argparse
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory


SOURCE = Path(__file__).resolve().parents[3]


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


def _setup(root, prefix, *arguments, interrupted=False):
    script = SOURCE / "scripts/install_elnox.py"
    if interrupted:
        command = ("import os, pathlib, runpy, sys; "
                   "pathlib.Path.rename = lambda *args: os._exit(73); "
                   "sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')")
        entry = ["-c", command, script]
    else:
        entry = [script]
    return subprocess.run(
        [sys.executable, "-I", "-S", "-B", *entry, "--prefix", prefix, *arguments],
        cwd=root, capture_output=True, text=True, check=False, timeout=30,
    )


def _require_setup(result, outcome):
    if result.returncode != 0 or not result.stdout.strip().endswith(f"({outcome})"):
        raise RuntimeError(f"unexpected source setup result: {result.stdout.strip()} {result.stderr.strip()}")


def verify_source_install(root):
    peer = root / "Windows Hermes"
    peer.mkdir(mode=0o700)
    survivor = peer / "config.yaml"
    sentinel = b"# independent stock Hermes state\n"
    survivor.write_bytes(sentinel)
    prefix = root / "Private elnox"
    peer_arg = ("--foreign-root", peer)
    interrupted = _setup(root, prefix, *peer_arg, interrupted=True)
    if interrupted.returncode != 73 or prefix.exists():
        raise RuntimeError(f"interrupted installation published a prefix: {interrupted.stderr}")
    stages = list(root.glob(".elnox-windows-stage-*"))
    if len(stages) != 1 or not (stages[0] / "code/.elnox-install.json").is_file():
        raise RuntimeError("interruption did not reach the prepublication boundary")

    _require_setup(_setup(root, prefix, *peer_arg), "windows-installation-published")
    context = _admitted(prefix, "desktop")
    data = prefix / "elnox"
    profiles = data / "profiles"
    expected = ["fenko", "scout", "echo", "null"]
    marker = json.loads((data / ".elnox-default-agents.json").read_bytes())
    if (marker["defaults"] != expected or sorted(p.name for p in profiles.iterdir()) != sorted(expected)
            or context["profile"] != "fenko" or context["home_agent"] != "fenko"
            or context["identity"]["principal"] != marker["principal"]
            or Path(context["desktop_user_data"]) != prefix / "desktop-state"
            or _admitted(prefix, "gateway")["profile"] != "fenko"
            or any((profiles / name / ".env").read_bytes() for name in expected)):
        raise RuntimeError("Windows source setup did not install the protected Fenko roster and desktop scope")

    changed = profiles / "echo/config.yaml"
    changed.write_bytes(b'{"operator_edit": true}\n')
    state = prefix / "desktop-state"
    (state / "sentinel").write_text("desktop state survives setup", encoding="utf-8")
    _require_setup(_setup(root, prefix, *peer_arg), "windows-installation-verified")
    if (_admitted(prefix, "desktop") != context or changed.read_bytes() != b'{"operator_edit": true}\n'
            or (state / "sentinel").read_text(encoding="utf-8") != "desktop state survives setup"
            or survivor.read_bytes() != sentinel or list(peer.iterdir()) != [survivor]
            or list(root.glob(".elnox-windows-stage-*")) != stages):
        raise RuntimeError("repeat Windows setup changed retained, interrupted, or peer state")

    disabled = profiles / "fenko/.elnox-disabled"
    disabled.touch()
    _refused(prefix, "permanent home agent is disabled", "desktop")
    disabled.unlink()
    home = profiles / "fenko"
    home.rename(profiles / "old-home")
    home.mkdir(mode=0o700)
    _refused(prefix, "directory changed after resolution", "desktop")
    home.rmdir()
    (profiles / "old-home").rename(home)

    state.rename(prefix / "previous-desktop-state")
    _refused(prefix, "desktop_user_data:", "desktop", "--profile", "default")
    state.mkdir(mode=0o700)
    _refused(prefix, "desktop_user_data:", "desktop")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    if sys.platform != "win32":
        parser.error("a native unelevated Windows test account is required")
    with TemporaryDirectory(prefix="elnox-windows-admission-") as scratch:
        root = Path(scratch).resolve(strict=True)
        verify(root)
        verify_source_install(root)
    print("Windows receipt admission and source installation checks passed")


if __name__ == "__main__":
    main()
