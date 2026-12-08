"""Exercise the source package on the host's native installation interface."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


def _run(command, env, *, succeeds=True):
    result = subprocess.run(
        command, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=135, check=False,
    )
    if (result.returncode == 0) != succeeds:
        raise RuntimeError(f"unexpected exit {result.returncode}\n{result.stdout}\n{result.stderr}")
    return result


def _snapshot(root):
    return {path.relative_to(root): (path.stat().st_ino, path.stat().st_mode,
                                     path.read_bytes() if path.is_file() else None)
            for path in root.rglob("*")}


def _installer(tools, package, pin, prefix, peer, *, cmd=False):
    flags = ["--package", str(package), "--manifest-sha256", pin, "--prefix", str(prefix),
             "--foreign-root", str(peer)]
    if sys.platform != "win32":
        return [str(tools / "install-elnox"), *flags]
    if cmd:
        # cmd.exe requires an outer quote pair around a quoted batch path.
        quoted = " ".join(f'"{argument}"' for argument in [str(tools / "install-elnox.cmd"), *flags])
        return f'{os.environ["COMSPEC"]} /d /s /c "{quoted}"'
    return ["powershell.exe", "-NoProfile", "-File", str(tools / "install-elnox.ps1"), "-Python", sys.executable,
            "-Package", str(package), "-ManifestSha256", pin, "-Prefix", str(prefix), "-ForeignRoot", str(peer)]


def _seed_hermes(peer):
    peer.mkdir()
    (peer / ".env").write_text("SYNTHETIC_HERMES_VALUE=fixture\n", encoding="utf-8")
    (peer / "hermes_bootstrap.py").touch()
    (peer / "config.yaml").write_text("model: synthetic-hermes\n", encoding="utf-8")
    (peer / "install-stamp.json").write_text('{"product":"hermes","distribution":"fixture"}', encoding="utf-8")
    runtime = peer / "runtime"
    runtime.mkdir()
    (runtime / "owner.json").write_text('{"product":"hermes","identity":"synthetic-peer"}', encoding="utf-8")
    commands = peer / "bin"
    commands.mkdir()
    launcher = commands / ("hermes.cmd" if sys.platform == "win32" else "hermes")
    command = "@echo off\necho synthetic Hermes launcher\n" if sys.platform == "win32" else (
        "#!/bin/sh\nprintf '%s\\n' 'synthetic Hermes launcher'\n"
    )
    launcher.write_text(command, encoding="utf-8")
    launcher.chmod(0o700)


def _check_native(prefix, env):
    if sys.platform == "linux":
        launcher = [str(prefix / "bin/elnox")]
        status = json.loads(_run([*launcher, "status"], env).stdout)
        if not _run([*launcher, "version"], env).stdout.startswith("elnox"):
            raise RuntimeError("wrong product version from installed launcher")
    else:
        launcher = [sys.executable, "-I", "-S", "-B", str(prefix / "code/elnox_bootstrap.py"), "cli"]
        status = json.loads(_run(launcher, env).stdout)
        version = _run([*launcher, "--product-command", "--", "version"], env, succeeds=False)
        if "packaged commands require verified native platform tests" not in version.stderr:
            raise RuntimeError("native bootstrap did not report its retained packaged CLI gate")
    if status["identity"]["product"] != "elnox" or status["profile"] != "fenko":
        raise RuntimeError("native receipt selected the wrong installation or profile")
    profiles = Path(status["data_root"]) / "profiles"
    if {path.name for path in profiles.iterdir()} != {"fenko", "scout", "echo", "null"}:
        raise RuntimeError("installed protected roster differs from the four default agents")
    return profiles


def _coexistence(tools, lane, package, pin, *, hermes_first):
    lane.mkdir(mode=0o700)
    prefix = lane / ("elnox name with spaces " * 3 + "prefix")
    peer = lane / ".hermes"
    env = dict(os.environ, HERMES_HOME=str(peer), HERMES_RUNTIME_DIR=str(peer / "runtime"),
               ELNOX_PYTHON=sys.executable)
    if hermes_first:
        _seed_hermes(peer)
    survivor = _snapshot(peer)
    _run(_installer(tools, package, pin, prefix, peer), env)
    if _snapshot(peer) != survivor:
        raise RuntimeError("source install changed the Hermes survivor")
    if not hermes_first:
        existing = _snapshot(prefix)
        _seed_hermes(peer)
        if _snapshot(prefix) != existing:
            raise RuntimeError("fixture Hermes creation changed elnox")
        survivor = _snapshot(peer)
    profiles = _check_native(prefix, env)
    note = profiles / "fenko/retained.txt"
    note.write_text("preserve local data", encoding="utf-8")
    installed = _snapshot(prefix)
    _run(_installer(tools, package, pin, prefix, peer, cmd=True), env)
    refusal = _run(_installer(tools, package, pin, peer, peer, cmd=True), env, succeeds=False)
    if "refused" not in refusal.stderr or _snapshot(peer) != survivor or _snapshot(prefix) != installed:
        raise RuntimeError("repeat setup or overlap refusal changed an existing installation")
    command = "hermes.cmd" if sys.platform == "win32" else "hermes"
    search = os.pathsep.join((str(peer / "bin"), env.get("PATH", os.defpath)))
    if Path(shutil.which(command, path=search) or "") != peer / "bin" / command:
        raise RuntimeError("Hermes executable selection changed during elnox installation")
    receipt = prefix / "code/.elnox-install.json"
    receipt.write_bytes(b"{}")
    refusal = _run(_installer(tools, package, pin, prefix, peer), env, succeeds=False)
    if "refused" not in refusal.stderr or receipt.read_bytes() != b"{}" or _snapshot(peer) != survivor:
        raise RuntimeError("damaged receipt was replaced or the peer was changed")


def _recovery(tools, lane, package, pin):
    lane.mkdir(mode=0o700)
    prefix = lane / "concurrent elnox"
    peer = lane / ".hermes"
    interrupted = lane / "interrupted.zip"
    interrupted.write_bytes(package.read_bytes()[:128])
    env = dict(os.environ, ELNOX_PYTHON=sys.executable)
    _run(_installer(tools, interrupted, pin, prefix, peer), env, succeeds=False)
    if prefix.exists():
        raise RuntimeError("an incomplete source package created a prefix")
    orphan = lane / ".elnox-windows-stage-orphan"
    orphan.mkdir()
    orphan_marker = orphan / "fixture"
    orphan_marker.touch()
    command = _installer(tools, package, pin, prefix, peer)
    # Concurrent requests may refuse contention, but at least one must finish.
    with ThreadPoolExecutor(max_workers=2) as pool:
        pending = [pool.submit(subprocess.run, command, env=env, capture_output=True,
                               text=True, timeout=135, check=False) for _ in range(2)]
        results = [future.result() for future in pending]
    if not any(result.returncode == 0 for result in results):
        raise RuntimeError("neither concurrent installation completed: " + str(results))
    if not orphan_marker.is_file():
        raise RuntimeError("installation claimed unrelated stale staging")
    _check_native(prefix, env)


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from scripts.elnox_dist import source

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--pin-file", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    parser.add_argument("--repo", type=Path)
    args = parser.parse_args()
    if source.host_target() != args.target:
        parser.error("runner architecture does not match the requested native target")
    pin = args.pin_file.read_text(encoding="ascii").strip()
    package = args.package.resolve(strict=True)
    source.verify(package, pin)
    tools = Path(__file__).resolve().parent
    root = args.scratch.resolve()
    root.mkdir(mode=0o700)
    if sys.platform == "win32":
        import ctypes

        if ctypes.windll.shell32.IsUserAnAdmin():
            raise RuntimeError("the Windows source fixture must run as a standard user")
        account = root / "account"
        for directory in (account, account / "Temp", account / "Roaming", account / "Local"):
            directory.mkdir()
        os.environ.update(USERPROFILE=str(account), APPDATA=str(account / "Roaming"),
                          LOCALAPPDATA=str(account / "Local"), TEMP=str(account / "Temp"), TMP=str(account / "Temp"))
    for hermes_first in (True, False):
        _coexistence(tools, root / str(hermes_first), package, pin, hermes_first=hermes_first)
    _recovery(tools, root / "recovery", package, pin)
    if args.repo is not None:
        from scripts.elnox_dist import upgrade

        prefix = root / "recovery/concurrent elnox"
        installed = upgrade.observe(prefix)
        verified = source.verify(package, pin)
        result = upgrade.plan(prefix, installed.installation_id, args.repo.resolve(), verified, verified,
                              other_prefixes=[], rehearse=True)
        if result["requires_restart"] or result["activation"] != "unavailable":
            raise RuntimeError("unchanged rehearsal requested a restart or activation")
        try:
            upgrade.plan(prefix, "0" * 32, args.repo.resolve(), verified, verified,
                         other_prefixes=[], rehearse=False)
        except source.DistributionRefusal:
            pass
        else:
            raise RuntimeError("planner accepted a mismatched installation ID")
    print(f"elnox native source distribution acceptance passed on {args.target}")


if __name__ == "__main__":
    main()
