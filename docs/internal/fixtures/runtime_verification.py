"""Verify disposable Linux initialization inside a read-only, offline package.

Use a trusted, self-contained Linux CPython prefix and its tested dependency
directory. Each run exports tracked source from HEAD into a new scratch bundle.
"""

import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
from tempfile import TemporaryDirectory


MANIFEST = "runtime-inventory.json"
ENTRIES = {"cli": "hermes_cli.main", "acp": "acp_adapter.entry", "gateway": "gateway.run"}
_PROC_CONTROLS = ("/proc/sys", "/proc/irq", "/proc/bus")
_DESKTOP_GUEST_TMP = "/tmp"  # no-tmp: ok — private tmpfs inside the Linux guest mount namespace.


_DESKTOP_SMOKE = """\
const { app, BrowserWindow, ipcMain } = require('electron')
const { readFileSync } = require('node:fs')
const { join } = require('node:path')
async function smoke() {
  app.setPath('userData', process.argv.at(-1))
  await app.whenReady()
  const window = new BrowserWindow({
    show: false,
    webPreferences: {
      sandbox: true,
      contextIsolation: true,
      nodeIntegration: false,
      preload: join(__dirname, 'desktop-preload.cjs'),
    },
  })
  const rendererSandboxed = new Promise((resolve, reject) => {
    window.webContents.once('preload-error', (_event, _file, error) => reject(error))
    window.webContents.once('render-process-gone', (_event, details) => reject(new Error(details.reason)))
    ipcMain.once('smoke-sandbox', (event, sandboxed) => {
      resolve(event.sender === window.webContents && sandboxed === true)
    })
  })
  const [, sandboxed] = await Promise.all([
    window.loadURL('data:text/html,<title>elnox startup fixture</title>'),
    rendererSandboxed,
  ])
  if (!sandboxed || window.webContents.getTitle() !== 'elnox startup fixture') {
    throw new Error('sandboxed renderer did not initialize')
  }
  const status = readFileSync(`/proc/${window.webContents.getOSProcessId()}/status`, 'utf8')
  if (!/^Seccomp:\\s+2$/m.test(status) || !/^NoNewPrivs:\\s+1$/m.test(status)) {
    throw new Error('renderer sandbox protections are missing')
  }
  window.destroy()
  console.log(`completed sandboxed Chromium initialization (Electron ${process.versions.electron})`)
  app.exit(0)
}
smoke().catch(error => { console.error(error); app.exit(1) })
"""

_DESKTOP_PRELOAD = """\
const { ipcRenderer } = require('electron')
ipcRenderer.send('smoke-sandbox', process.sandboxed)
"""


class VerificationError(RuntimeError):
    pass


def _inventory(root):
    result = {}
    for entry in sorted(root.rglob("*")):
        relative = entry.relative_to(root).as_posix()
        if relative == MANIFEST:
            continue
        mode = entry.lstat().st_mode
        if stat.S_ISLNK(mode):
            target = entry.readlink()
            if target.is_absolute() or not entry.resolve(strict=True).is_relative_to(root):
                raise VerificationError(f"package link escapes its root: {relative}")
            result[relative] = ["link", str(target)]
        elif stat.S_ISREG(mode):
            with entry.open("rb") as stream:
                result[relative] = [stat.S_IMODE(mode), hashlib.file_digest(stream, "sha256").hexdigest()]
        elif stat.S_ISDIR(mode):
            result[relative] = [stat.S_IMODE(mode)]
        else:
            raise VerificationError(f"unsupported package entry: {relative}")
    return result


def _verify_inventory(root, expected_digest):
    manifest = root / MANIFEST
    info = manifest.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise VerificationError("runtime inventory must be a single-link regular file")
    raw = manifest.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_digest:
        raise VerificationError("runtime inventory changed after staging")
    if json.loads(raw) != _inventory(root):
        raise VerificationError("runtime package differs from its inventory")


def _export_source(repo, code):
    revision = subprocess.check_output(
        ["/usr/bin/git", "-C", str(repo), "rev-parse", "HEAD"], encoding="utf-8", cwd=repo, timeout=15,
    ).strip()
    command = ["/usr/bin/git", "-C", str(repo), "archive", revision]
    with tempfile.TemporaryFile(dir=code.parent) as archive:
        if subprocess.run(command, stdout=archive, cwd=repo, check=False, timeout=120).returncode:
            raise VerificationError("could not export the committed source")
        archive.seek(0)
        with tarfile.open(fileobj=archive) as bundle:
            bundle.extractall(code, filter="data")
    return revision


def stage_package(root, python_prefix, site_packages, electron_dist=None):
    code = root / "code"
    code.mkdir(mode=0o700)
    revision = _export_source(Path(__file__).resolve().parents[3], code)
    shutil.copyfile(__file__, root / "verification.py")
    shutil.copytree(python_prefix, root / "python", symlinks=True,
                    ignore=shutil.ignore_patterns("__pycache__", "site-packages"))
    # The disposable interpreter uses the copied dependencies directly. Editable
    # installation hooks could otherwise point back at the user's checkout.
    shutil.copytree(site_packages, root / "dependencies", symlinks=True,
                    ignore=shutil.ignore_patterns("*.pth", "__editable__*", "__pycache__"))
    profile = root / "account" / ".elnox"
    (profile / "profiles" / "worker").mkdir(parents=True)
    (root / "runtime").mkdir()
    (root / "tmp").mkdir()
    if electron_dist is not None:
        shutil.copytree(electron_dist, root / "electron", symlinks=True)
        (root / "desktop-smoke.cjs").write_text(_DESKTOP_SMOKE, encoding="utf-8")
        (root / "desktop-preload.cjs").write_text(_DESKTOP_PRELOAD, encoding="utf-8")
        (root / "desktop-state").mkdir()
    directories = {}
    for directory in (code, profile, root / "runtime"):
        info = directory.stat()
        directories[str(directory)] = [info.st_dev, info.st_ino]
    receipt = {
        "version": 1, "product": "elnox", "principal": f"uid:{os.getuid()}",
        "installation_id": "runtime-verification", "code_root": str(code),
        "account_data_base": str(root / "account"), "runtime_root": str(root / "runtime"),
        "gateway_profile": "worker", "directories": directories,
        "foreign_roots": [str(root.parent / "hermes-peer")],
    }
    if electron_dist is not None:
        receipt["desktop_user_data"] = str(root / "desktop-state")
    (code / ".elnox-install.json").write_text(json.dumps(receipt), encoding="utf-8")
    raw = json.dumps(_inventory(root), sort_keys=True).encode()
    (root / MANIFEST).write_bytes(raw)
    return revision, hashlib.sha256(raw).hexdigest()


def _sandbox_command(root, args, *, desktop_state=None):
    chroot = ["/usr/bin/bwrap", "--unshare-all", "--unshare-user", "--unshare-net", "--die-with-parent",
              "--new-session", "--clearenv", "--proc", "/proc", "--dev", "/dev"]
    if desktop_state is None:
        chroot += ["--disable-userns", "--remount-ro", "/proc"]
    else:
        # Chromium writes its child UID/GID maps in this PID namespace's procfs.
        # Mask kernel-wide controls while preserving those process-local writes.
        for path in _PROC_CONTROLS:
            chroot += ["--tmpfs", path, "--remount-ro", path]
        chroot += ["--ro-bind", "/dev/null", "/proc/sysrq-trigger"]
        chroot += ["--tmpfs", _DESKTOP_GUEST_TMP, "--tmpfs", "/dev/shm"]
    chroot += ["--remount-ro", "/dev"]
    for path in ("/lib", "/lib64", "/usr/lib", "/usr/lib64"):
        if Path(path).is_dir():
            chroot += ["--ro-bind", path, path]
    chroot += ["--ro-bind", str(root), str(root)]
    if desktop_state is not None:
        chroot += ["--bind", str(desktop_state), str(root / "desktop-state")]
    return [
        *chroot, "--chdir", str(root),
        "--remount-ro", "/", "--", str(root / "python/bin/python3"), "-I", "-S", "-B", *args,
    ]


def _namespace_identity():
    return ":".join(str(Path(f"/proc/self/ns/{name}").stat().st_ino)
                    for name in ("mnt", "pid", "net"))


def _check_sandbox(root, host_namespaces, *, desktop=False):
    own = _namespace_identity()
    if any(a == b for a, b in zip(own.split(":"), host_namespaces.split(":"), strict=True)):
        raise VerificationError("worker must use private mount, PID and network namespaces")
    proc_paths = (*_PROC_CONTROLS, "/proc/sysrq-trigger") if desktop else ("/proc",)
    for path in ("/", root, "/dev", *proc_paths):
        if not os.statvfs(path).f_flag & os.ST_RDONLY:
            raise VerificationError("worker requires read-only mounts")
    if desktop and os.statvfs(root / "desktop-state").f_flag & os.ST_RDONLY:
        raise VerificationError("desktop requires disposable writable state")
    interfaces = Path("/proc/self/net/dev").read_text(encoding="ascii").splitlines()[2:]
    if {line.split(":", 1)[0].strip() for line in interfaces} != {"lo"}:
        raise VerificationError("runtime namespace exposes network interfaces other than loopback")
    if (root.parent / "hermes-peer").exists():
        raise VerificationError("foreign Hermes fixture is visible inside the worker")


def _deny_side_effects(event, args):
    if event.startswith(("socket.", "subprocess.")) or event in {
        "os.exec", "os.posix_spawn", "os.system", "os.fork", "os.forkpty", "os.kill",
        "sqlite3.connect", "pty.spawn",
    }:
        raise PermissionError(f"runtime verification blocked {event}")
    if event == "open":
        path, _, flags = args
        if not isinstance(path, int) and flags & (
            os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND
        ):
            raise PermissionError("runtime verification blocked file write")


def _worker(surface, digest, host_namespaces):
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise VerificationError("worker requires -I -S -B")
    root = Path(__file__).resolve().parent
    _check_sandbox(root, host_namespaces, desktop=surface == "desktop")
    _verify_inventory(root, digest)

    # The bootstrap itself has no inherited imports. Add the staged
    # dependency directory only after admission has succeeded.
    code = root / "code"
    sys.path.insert(0, str(code))
    from elnox_bootstrap import _admit

    if any(name in sys.modules for name in ("hermes_bootstrap", "hermes_cli", "acp_adapter", "gateway")):
        raise VerificationError("inherited startup already imported before admission")
    context = _admit(code, surface, None)
    print(f"admitted {surface} profile={context['profile']}", flush=True)
    environment = {
        "HOME": str(root / "account"), "HERMES_HOME": str(context["profile_home"]),
        "HERMES_RUNTIME_DIR": str(context["runtime_root"]), "TMPDIR": str(root / "tmp"),
        "TMP": str(root / "tmp"), "TEMP": str(root / "tmp"), "PATH": "",
        "HERMES_DISABLE_LAZY_INSTALLS": "1", "HERMES_SKIP_PIP": "1",
    }
    os.environ.clear()
    os.environ.update(environment)
    if surface == "desktop":
        environment.update({
            "XDG_CACHE_HOME": str(root / "desktop-state" / "cache"),
            "XDG_CONFIG_HOME": str(root / "desktop-state" / "config"),
            "TMPDIR": _DESKTOP_GUEST_TMP, "TMP": _DESKTOP_GUEST_TMP, "TEMP": _DESKTOP_GUEST_TMP,
        })
        try:
            completed = subprocess.run(
                [str(root / "electron/electron"), "--headless", "--ozone-platform=headless",
                 str(root / "desktop-smoke.cjs"), str(context["desktop_user_data"])],
                env=environment, stdin=subprocess.DEVNULL, capture_output=True,
                text=True, check=False, timeout=60,
            )
        except subprocess.TimeoutExpired as exc:
            diagnostics = (exc.stderr or b"").decode("utf-8", errors="replace")
            raise VerificationError(f"Chromium startup timed out: {diagnostics.strip()}") from exc
        finished = "completed sandboxed Chromium initialization"
        if completed.returncode or finished not in completed.stdout:
            raise VerificationError(f"Chromium did not initialize securely: {completed.stderr.strip()}")
        print(completed.stdout.strip(), flush=True)
        return
    # tempfile's default directory discovery itself attempts a test write.
    # Point it directly at the mounted read-only fixture. Actual writes
    # still fail in both the Python audit hook and the mount namespace.
    tempfile.tempdir = str(root / "tmp")
    sys.addaudithook(_deny_side_effects)
    sys.path.insert(1, str(root / "dependencies"))
    sys.argv = [surface, "--help"] if surface == "cli" else [surface]
    entry = importlib.import_module(ENTRIES[surface])
    print(f"imported {entry.__name__}", flush=True)
    if surface in {"cli", "acp"}:
        try:
            entry.main() if surface == "cli" else entry.main(["--version"])
        except SystemExit as exc:
            if exc.code not in (None, 0):
                raise
    # Importing gateway.run exercises its module-level initialization.
    # GatewayRunner and start_gateway would open state and start adapters.
    print(f"completed read-only {surface} initialization", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("surface", choices=(*ENTRIES, "desktop", "all"))
    parser.add_argument("--python-prefix", type=Path)
    parser.add_argument("--dependencies", type=Path)
    parser.add_argument("--electron-dist", type=Path)
    parser.add_argument("--worker", nargs=2, metavar=("DIGEST", "HOST_NAMESPACES"))
    args = parser.parse_args()
    try:
        if args.worker:
            _worker(args.surface, *args.worker)
            return 0
        if sys.platform != "linux" or args.python_prefix is None or args.dependencies is None:
            raise VerificationError("Linux and explicit disposable Python/dependency inputs are required")
        if args.surface == "desktop" and args.electron_dist is None:
            raise VerificationError("desktop verification requires a staged Electron distribution")
        # Capability-test the exact mount profile before the expensive source export.
        with TemporaryDirectory(prefix="elnox-runtime-") as scratch:
            root = Path(scratch).resolve() / "bundle"
            root.mkdir(mode=0o700)
            capability = _sandbox_command(root, [])
            delimiter = capability.index("--")
            capability[delimiter-2:] = ["--ro-bind", "/usr/bin/true", "/probe",
                                        "--remount-ro", "/", "--", "/probe"]
            result = subprocess.run(capability, stdin=subprocess.DEVNULL, capture_output=True,
                                    text=True, check=False, timeout=15)
            if result.returncode:
                raise VerificationError(f"Linux sandbox unavailable: {result.stderr.strip()}")
            peer = root.parent / "hermes-peer"
            peer.mkdir()
            sentinel = peer / "survivor"
            sentinel.write_text("synthetic Hermes fixture", encoding="utf-8")
            revision, digest = stage_package(root, args.python_prefix.resolve(strict=True),
                                             args.dependencies.resolve(strict=True),
                                             args.electron_dist.resolve(strict=True) if args.electron_dist else None)
            print(f"staged {revision} inventory={digest}", flush=True)
            desktop_state = root.parent / "desktop-state"
            if args.electron_dist is not None:
                desktop_state.mkdir(mode=0o700)
            surfaces = (tuple(ENTRIES) + (("desktop",) if args.electron_dist else ())
                        if args.surface == "all" else (args.surface,))
            outcomes = []
            try:
                for surface in surfaces:
                    try:
                        completed = subprocess.run(
                            _sandbox_command(root, [str(root / "verification.py"), surface,
                                                     "--worker", digest, _namespace_identity()],
                                             desktop_state=desktop_state if surface == "desktop" else None),
                            stdin=subprocess.DEVNULL, check=False,
                            timeout=180 if surface == "desktop" else 90,
                        )
                    except subprocess.TimeoutExpired:
                        print(f"runtime verification timed out: {surface}", file=sys.stderr)
                        outcomes.append(1)
                    else:
                        outcomes.append(completed.returncode)
            finally:
                _verify_inventory(root, digest)
                if sentinel.read_text(encoding="utf-8") != "synthetic Hermes fixture":
                    raise VerificationError("synthetic Hermes survivor changed")
                print("verified package inventory and unchanged synthetic Hermes survivor", flush=True)
            return int(any(outcomes))
    except (VerificationError, OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"runtime verification refused: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
