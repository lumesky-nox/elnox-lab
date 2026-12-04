"""Run the sandboxed elnox window against disposable storage on an offline Linux guest."""

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import runpy
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory, TemporaryFile
import time


SOURCE = Path(__file__).resolve().parents[3]


def _run(phase, argv, cwd, env, *, timeout=95):
    started = time.monotonic()
    print(f"elnox native verification: {phase}", file=sys.stderr, flush=True)
    try:
        result = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"{phase} exceeded the {timeout}s fixture deadline") from exc
    if result.returncode:
        elapsed = time.monotonic() - started
        raise RuntimeError(f"{phase} exited {result.returncode} after {elapsed:.1f}s\n{result.stdout}\n{result.stderr}")
    return result.stdout


@contextmanager
def _installation(root, args, env, peer):
    fixture = SOURCE / "docs/internal/fixtures/packaged_bootstrap.py"
    installer = [sys.executable, "-I", "-S", "-B", SOURCE / "scripts/install_elnox.py"]
    if args.dependencies is None:
        prefix = root / "installed"
        _run("install the owned prefix", [*installer, "--prefix", prefix, "--foreign-root", peer], root, env)
        _run("enroll desktop state", [*installer, "--prefix", prefix, "--enroll-desktop-state"], root, env)
        yield prefix, None
        return

    from tests.fakes.fake_llm_provider import FakeLLMServer, Text

    provision = runpy.run_path(str(fixture))["provision_session"]
    with FakeLLMServer(script=Text("Owned retained window fixture."), api_key="elnox-disposable") as provider:
        prefix = provision(root, node=args.node, dependencies=args.dependencies, provider_port=provider.port,
                           model="fixture-model", retained=True)
        _run("enroll desktop state", [*installer, "--prefix", prefix, "--enroll-desktop-state", "--foreign-root", peer],
             root, env)
        _run("seed retained conversation", [prefix / "bin/elnox", "chat", "--prompt", "Retain this native window fixture"],
             root, env)
        stored = json.loads(_run("list retained sessions before launch", [prefix / "bin/elnox", "sessions"], root, env))
        yield prefix, stored["sessions"][0]["id"]
        restored = json.loads(_run("list retained sessions after launch", [prefix / "bin/elnox", "sessions"], root, env))
        if [row["id"] for row in restored["sessions"]] != [stored["sessions"][0]["id"]]:
            raise RuntimeError("the window changed retained session history")
        if len(provider.requests) != 1:
            raise RuntimeError("the read-only window reached the model provider")


def _await_marker(process, state, runtime, integrated):
    deadline = time.monotonic() + 70
    lock = state / "SingletonLock"
    while time.monotonic() < deadline and process.poll() is None:
        try:
            if (os.readlink(lock).endswith(f"-{process.pid}")
                    and (not integrated or any(runtime.glob("elnox-session-*/gateway.sock")))):
                return
        except FileNotFoundError:
            pass
        time.sleep(0.05)
    raise RuntimeError("native window did not publish its owned singleton or gateway")


def _assert_collision_and_crash(launch, root, env, state, runtime, integrated):
    with (TemporaryFile(mode="w+t", encoding="utf-8", errors="replace") as output,
          subprocess.Popen(launch, cwd=root, env=env, stdout=output, stderr=subprocess.STDOUT) as first):
        try:
            try:
                _await_marker(first, state, runtime, integrated)
            except RuntimeError as exc:
                output.seek(0)
                diagnostic = output.read(8192).strip()
                raise RuntimeError(f"{exc} (launcher exit status {first.poll()})\n{diagnostic}") from exc
            first.send_signal(signal.SIGSTOP)
            busy = subprocess.run(launch, cwd=root, env=env, text=True, capture_output=True, timeout=35, check=False)
            if busy.returncode != 1 or "already leased" not in busy.stderr:
                raise RuntimeError(f"competing window was not refused by the lease\n{busy.stderr}")
        finally:
            if first.poll() is None:
                first.kill()
            first.wait(timeout=10)
    runtime_deadline = time.monotonic() + 30
    while any(runtime.iterdir()) and time.monotonic() < runtime_deadline:
        time.sleep(0.1)
    if any(runtime.iterdir()):
        raise RuntimeError("abrupt window exit left an active broker generation")
    lock = state / "SingletonLock"
    if not lock.is_symlink():
        raise RuntimeError("abrupt native exit did not leave the expected singleton evidence")
    target = os.readlink(lock)
    stale = subprocess.run(launch, cwd=root, env=env, text=True, capture_output=True, timeout=35, check=False)
    if stale.returncode != 1 or "unverified Electron singleton" not in stale.stderr or os.readlink(lock) != target:
        raise RuntimeError(f"stale singleton was not preserved and refused\n{stale.stderr}")


def verify(args, root):
    peer = root / "peer"
    peer.mkdir(mode=0o700)
    sentinel = peer / "hermes-state"
    sentinel.write_bytes(b"untouched stock Hermes state\n")
    for name in ("account", "cache", "config", "tmp"):
        (root / name).mkdir(mode=0o700)
    env = {"HOME": str(root / "account"), "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8",
           "TMPDIR": str(root / "tmp"), "XDG_CACHE_HOME": str(root / "cache"), "XDG_CONFIG_HOME": str(root / "config"),
           "HERMES_HOME": str(peer), "HERMES_DESKTOP_USER_DATA_DIR": str(peer)}
    if args.esbuild:
        env["ESBUILD_BINARY_PATH"] = str(args.esbuild)
    integrated = args.dependencies is not None
    with _installation(root, args, env, peer) as (prefix, retained_id):
        builder = SOURCE / "apps/desktop/scripts/bundle-electron-main.mjs"
        bundle = root / "bundle"
        _run("build the owned Electron entry",
             [args.node, builder, "--elnox-install", prefix, "--elnox-python", sys.executable, "--out", bundle],
             root, env)
        launch = [args.electron, "--headless", "--ozone-platform=headless", bundle / "electron-main.mjs",
                  "--elnox-native-window-backend-probe" if integrated else "--elnox-native-window-probe"]
        state = prefix / "desktop-state"
        runtime = prefix / "runtime"
        record = json.loads((prefix / "code/.elnox-install.json").read_bytes())
        instances = []
        for phase in ("first native launch", "second native launch"):
            output = json.loads(_run(phase, launch, root, env))
            partition = state / "Partitions" / f"elnox-{record['installation_id']}"
            if (output["profile"], output["installation_id"], output["sandboxed"]) != (
                    "fenko", record["installation_id"], True):
                raise RuntimeError(f"unexpected native admission: {output}")
            if output["user_data"] != str(state) or output["partition_storage"] != str(partition):
                raise RuntimeError(f"unexpected native storage: {output}")
            if any(state.glob("Singleton*")) or any(runtime.iterdir()):
                raise RuntimeError("orderly window exit left a singleton or gateway generation")
            instances.append(output.get("backend_instance_id"))
            print(json.dumps(output), flush=True)
        if integrated and (None in instances or instances[0] == instances[1]):
            raise RuntimeError("restart did not select a fresh verified backend")
        if args.abrupt:
            _assert_collision_and_crash(launch, root, env, state, runtime, integrated)
            print("Verified simultaneous window refusal and preserved crash evidence", flush=True)
        if list(peer.iterdir()) != [sentinel] or sentinel.read_bytes() != b"untouched stock Hermes state\n":
            raise RuntimeError("the native test changed synthetic Hermes state")
    print(f"Verified peer isolation and retained session={retained_id is not None}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("node", "electron", "esbuild", "dependencies"):
        parser.add_argument(f"--{flag}", type=Path, required=flag in {"node", "electron"})
    parser.add_argument("--abrupt", action="store_true", help="Exercise contention and abrupt termination")
    args = parser.parse_args()
    if sys.platform != "linux" or not os.getuid() or os.getuid() != os.geteuid():
        parser.error("run as an unprivileged Linux fixture account")
    sys.path.insert(0, str(SOURCE))
    if args.dependencies is not None:
        sys.path.insert(1, str(args.dependencies))
    with TemporaryDirectory(prefix="elnox-native-window-") as scratch:
        verify(args, Path(scratch).resolve())


if __name__ == "__main__":
    main()
