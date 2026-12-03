"""Build and run a disposable launch bundle with harmless payload probes.

Use: python -B docs/internal/fixtures/packaged_bootstrap.py cli
The same dispatcher accepts acp, gateway and desktop.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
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


def provision(parent: Path, *, stage_real_targets: bool = False, electron_dist: Path | None = None) -> Path:
    """Create a fresh private bundle under a caller-owned scratch directory."""
    source = Path(__file__).resolve().parents[3]
    bundle = parent / "demo-package"
    bundle.mkdir(mode=0o700)
    shutil.copyfile(__file__, bundle / "launch.py")
    code = bundle / "code"
    code.mkdir(mode=0o700)
    for filename in ("elnox_bootstrap.py", "product_ownership.py"):
        shutil.copyfile(source / filename, code / filename)
    data = bundle / (".elnox" if sys.platform != "win32" else "elnox")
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
        inventory = {str(path): (path.stat().st_dev, path.stat().st_ino) for path in (code, data)}
    record = {
        "version": 1, "product": "elnox", "principal": principal,
        "installation_id": "disposable-package", "code_root": str(code),
        "account_data_base": str(bundle), "runtime_root": str(bundle / "runtime"),
        "desktop_user_data": str(bundle / "desktop-state"), "gateway_profile": "worker",
        "directories": inventory, "foreign_roots": [],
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("surface", choices=_SURFACES)
    parser.add_argument("--launch-probe", action="store_true")
    parser.add_argument("--electron-dist", type=Path)
    args = parser.parse_args()
    if args.electron_dist is not None and (not args.launch_probe or args.surface != "desktop"):
        parser.error("--electron-dist is only for the disposable desktop launch probe")
    surface = args.surface
    here = Path(__file__).resolve().parent
    if Path(__file__).name == "launch.py":
        raise SystemExit(launch(here, surface, launch_probe=args.launch_probe))
    with TemporaryDirectory(prefix="elnox-packaged-demo-") as scratch:
        package = provision(Path(scratch).resolve(), stage_real_targets=args.launch_probe,
                            electron_dist=args.electron_dist)
        options = ["--launch-probe"] if args.launch_probe else []
        raise SystemExit(subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(package / "launch.py"), surface, *options], check=False,
        ).returncode)
