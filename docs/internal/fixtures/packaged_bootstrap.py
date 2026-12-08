"""Build and run a disposable launch bundle with harmless payload probes.

Use: python -B docs/internal/fixtures/packaged_bootstrap.py cli
The same dispatcher accepts acp, gateway and desktop.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import runpy
import shlex
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


_SURFACES = ("cli", "acp", "gateway", "desktop")
_PAYLOAD = """\
import json
from pathlib import Path
import sys

context = json.load(sys.stdin)
assert context["identity"]["product"] == "elnox"
Path(__file__).with_name("payload.started").write_text(sys.argv[1], encoding="utf-8")
print(json.dumps({"surface": sys.argv[1], "profile": context["profile"]}))
"""


def provision(parent: Path, *, stage_real_targets: bool = False, electron_dist: Path | None = None,
              default_agents: bool = False, foreign_roots: tuple[str, ...] = ()) -> Path:
    """Create a fresh private bundle under a caller-owned scratch directory."""
    if default_agents and sys.platform != "linux":
        raise ValueError("default agent provisioning is currently verified on Linux")
    source = Path(__file__).resolve().parents[3]
    bundle = parent / "demo-package"
    bundle.mkdir(mode=0o700)
    shutil.copyfile(__file__, bundle / "launch.py")
    code = bundle / "code"
    code.mkdir(mode=0o700)
    for filename in ("elnox_bootstrap.py", "product_ownership.py"):
        shutil.copyfile(source / filename, code / filename)
    data = bundle / (".elnox" if sys.platform != "win32" else "elnox")
    if default_agents:
        shutil.copyfile(source / "SOUL.md", code / "SOUL.md")
    else:
        (data / "profiles" / "worker").mkdir(parents=True, mode=0o700)
    if sys.platform == "win32":
        # The prototype uses the same native, read-only check as admission.
        sys.path.insert(0, str(source))
        try:
            from elnox_bootstrap import WindowsReceipt
        finally:
            sys.path.pop(0)
        windows = WindowsReceipt()
        principal = windows.principal
        inventory = {}
        for path in (code, data):
            with windows.checked(path, directory=True) as (_, identity):
                inventory[str(path)] = identity
    else:
        principal = f"uid:{os.getuid()}"
        receipt_paths = (code,) if default_agents else (code, data)
        inventory = {str(path): (path.stat().st_dev, path.stat().st_ino) for path in receipt_paths}
    record = {
        "version": 1, "product": "elnox", "principal": principal,
        "installation_id": "disposable-package", "code_root": str(code),
        "account_data_base": str(bundle), "runtime_root": str(bundle / "runtime"),
        "desktop_user_data": str(bundle / "desktop-state"),
        "gateway_profile": "fenko" if default_agents else "worker",
        "directories": inventory, "foreign_roots": list(foreign_roots),
    }
    if stage_real_targets:
        for name in ("hermes_cli/main.py", "acp_adapter/entry.py", "gateway/run.py"):
            destination = code / name
            destination.parent.mkdir()
            shutil.copyfile(source / name, destination)
    if electron_dist is not None:
        runtime = code / "desktop-runtime"
        shutil.copytree(electron_dist, runtime)
        for name, key in (("electron", "desktop_probe_sha256"), ("libffmpeg.so", "desktop_ffmpeg_sha256")):
            with (runtime / name).open("rb") as binary:
                record[key] = hashlib.file_digest(binary, "sha256").hexdigest()
    with (code / ".elnox-install.json").open("x", encoding="utf-8") as stream:
        json.dump(record, stream)
    if default_agents:
        sys.path.insert(0, str(source))
        try:
            from elnox_provision import provision_default_agents
            provision_default_agents(code)
        finally:
            sys.path.pop(0)
    (bundle / "payload_probe.py").write_text(_PAYLOAD, encoding="utf-8")
    return bundle


def launch(bundle: Path, surface: str, *, launch_probe: bool = False) -> int:
    """Gate the safe payload before creating its process."""
    python = str(Path(sys.executable).resolve(strict=True))
    interpreter = [python, "-I", "-S", "-B"]
    env = {}
    if sys.platform == "win32":
        env = {name: os.environ[name] for name in ("SYSTEMROOT", "WINDIR") if name in os.environ}
    command = [*interpreter, str(bundle / "code" / "elnox_bootstrap.py"), surface]
    if launch_probe:
        return subprocess.run([*command, "--launch-probe"], cwd=bundle, env=env,
                              check=False, timeout=30).returncode
    checked = subprocess.run(
        command,
        cwd=bundle, env=env, capture_output=True, check=False, timeout=20,
    )
    if checked.returncode:
        sys.stderr.buffer.write(checked.stderr)
        return checked.returncode
    result = subprocess.run(
        [*interpreter, str(bundle / "payload_probe.py"), surface],
        cwd=bundle, env=env, input=checked.stdout, check=False, timeout=20,
    )
    return result.returncode


def provision_commands(parent: Path, *, default_agents: bool = False) -> Path:
    """Stage Linux command files and an inert sibling Hermes installation."""
    if sys.platform != "linux":
        raise ValueError("disposable product commands currently require Linux")
    peer = parent / "hermes-peer"
    peer.mkdir(mode=0o700)
    (peer / "survivor").write_text("synthetic Hermes installation\n", encoding="utf-8")
    bundle = provision(parent, default_agents=default_agents, foreign_roots=(str(peer),))
    code = bundle / "code"
    bin_dir = bundle / "bin"
    bin_dir.mkdir(mode=0o700)
    interpreter = str(Path(sys.executable).resolve(strict=True))
    for name, surface in (("elnox", "cli"), ("elnox-acp", "acp")):
        command = [interpreter, "-I", "-S", "-B", str(code / "elnox_bootstrap.py"),
                   surface, "--product-command", "--"]
        launcher = bin_dir / name
        launcher.write_text(f'#!/bin/sh\nexec {shlex.join(command)} "$@"\n', encoding="utf-8")
        launcher.chmod(0o700)
    return bundle


def provision_session(parent: Path, *, node: Path, dependencies: Path, provider_port: int, model: str,
                      retained: bool = False, installer: Path | None = None) -> Path:
    """Stage an opted-in Linux session fixture from the committed engine and pinned local inputs."""
    source = Path(__file__).resolve().parents[3]
    if retained:
        peer = parent / "hermes-peer"
        peer.mkdir(mode=0o700)
        bundle = parent / "installed"
        result = subprocess.run([sys.executable, "-I", "-S", "-B", str(installer or source / "scripts/install_elnox.py"),
                                 "--prefix", str(bundle), "--foreign-root", str(peer)],
                                cwd=source, env={"HOME": str(peer), "HERMES_HOME": str(peer)},
                                capture_output=True, text=True, timeout=30, check=False)
        if result.returncode:
            raise RuntimeError(result.stderr)
    else:
        bundle = provision_commands(parent)
    code = bundle / "code"
    export = runpy.run_path(str(Path(__file__).with_name("runtime_verification.py")))["_export_source"]
    with TemporaryDirectory(dir=parent) as staged:
        export(source, staged)
        for entry in Path(staged).iterdir():
            if not (code / entry.name).exists():
                entry.rename(code / entry.name)
    # Exercise the working implementations while preserving installation receipts.
    for name in ("persistence_assembly.py", "gateway/run_runtime.py"):
        shutil.copyfile(source / name, code / name)
    worker = code / "elnox_session.py"
    shutil.copyfile(source / worker.name, worker)
    worker.chmod(0o600)
    gateway = code / "elnox_gateway.py"
    shutil.copyfile(source / gateway.name, gateway)
    gateway.chmod(0o600)
    agents = code / "elnox_agents.py"
    if not retained:
        shutil.copyfile(source / agents.name, agents)
    runtime = code / "session-runtime"
    tui = runtime / "tui"
    tui.mkdir(parents=True, mode=0o700)
    # Avoid editable import hooks and links back into the original tooling.
    shutil.copytree(dependencies, runtime / "dependencies",
                    ignore=shutil.ignore_patterns("*.pth", "__editable__*", "__pycache__"))
    executable = runtime / "node"
    shutil.copyfile(node, executable)
    executable.chmod(0o700)
    entry = tui / "entry.mjs"
    shutil.copyfile(source / "ui-tui/dist/entry.js", entry)

    if retained and installer is None:
        result = subprocess.run([sys.executable, "-I", "-S", "-B", source / "scripts/install_elnox.py",
                                 "--prefix", bundle, "--foreign-root", peer,
                                 "--enroll-mock-provider", str(provider_port), model],
                                cwd=source, env={"HOME": str(peer), "HERMES_HOME": str(peer)},
                                capture_output=True, text=True, timeout=30, check=False)
        if result.returncode or not result.stdout.strip().endswith("(mock-provider-enrolled)"):
            raise RuntimeError(f"mock provider enrollment failed: {result.stderr}")
        return bundle

    scratch = bundle / "runtime"
    if not retained:
        scratch.mkdir(mode=0o700)
    receipt = code / ".elnox-install.json"
    record = json.loads(receipt.read_text(encoding="utf-8"))
    record["agent_management_sha256"] = hashlib.sha256(agents.read_bytes()).hexdigest()
    record["disposable_session"] = {"provider_port": provider_port, "model": model, "retained": retained}
    for name, path in (("worker", worker), ("gateway", gateway), ("node", executable), ("tui", entry)):
        with path.open("rb") as stream:
            record["disposable_session"][f"{name}_sha256"] = hashlib.file_digest(stream, "sha256").hexdigest()
    for path in (() if retained else (scratch, bundle / ".elnox" / "profiles" / "worker")):
        info = path.stat()
        record["directories"][str(path)] = [info.st_dev, info.st_ino]
    receipt.write_text(json.dumps(record), encoding="utf-8")
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("surface", choices=_SURFACES)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--launch-probe", action="store_true")
    mode.add_argument("--product-command", action="store_true")
    parser.add_argument("--electron-dist", type=Path)
    parser.add_argument("--default-agents", action="store_true")
    head = sys.argv[1:]
    tail = []
    if "--" in head:
        split = head.index("--")
        head, tail = head[:split], head[split + 1:]
    args = parser.parse_args(head)
    if args.electron_dist is not None and (not args.launch_probe or args.surface != "desktop"):
        parser.error("--electron-dist is only for the disposable desktop launch probe")
    if args.default_agents and not args.product_command:
        parser.error("--default-agents requires --product-command")
    surface = args.surface
    if args.product_command:
        if surface not in {"cli", "acp"} or sys.platform != "linux":
            parser.error("disposable product commands require cli or acp on Linux")
        with TemporaryDirectory(prefix="elnox-commands-") as scratch:
            package = provision_commands(Path(scratch).resolve(), default_agents=args.default_agents)
            executable = "elnox-acp" if surface == "acp" else "elnox"
            raise SystemExit(subprocess.run([str(package / "bin" / executable), *tail],
                                            cwd=package, env={}, check=False, timeout=20).returncode)
    if tail:
        parser.error("launcher arguments after -- require --product-command")
    here = Path(__file__).resolve().parent
    if Path(__file__).name == "launch.py":
        raise SystemExit(launch(here, surface, launch_probe=args.launch_probe))
    with TemporaryDirectory(prefix="elnox-packaged-demo-") as scratch:
        package = provision(Path(scratch).resolve(), stage_real_targets=args.launch_probe,
                            electron_dist=args.electron_dist)
        options = ["--launch-probe"] if args.launch_probe else []
        raise SystemExit(subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(package / "launch.py"), surface, *options],
            check=False, timeout=120,
        ).returncode)
