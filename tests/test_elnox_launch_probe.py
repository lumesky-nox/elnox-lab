"""Disposable packaged probes of the real elnox Python and Electron targets."""

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest


pytestmark = pytest.mark.platforms("linux")
_SOURCE = Path(__file__).resolve().parents[1]
_ENTRIES = {
    "cli": "hermes_cli/main.py",
    "acp": "acp_adapter/entry.py",
    "gateway": "gateway/run.py",
}


@pytest.fixture
def install(tmp_path):
    fixture = _SOURCE / "docs/internal/fixtures/packaged_bootstrap.py"
    spec = importlib.util.spec_from_file_location("launcher_fixture", fixture)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    bundle = module.provision(tmp_path.resolve(), stage_real_targets=True)
    code = bundle / "code"
    # Any inherited startup import would also leave observable evidence.
    (code / "hermes_bootstrap.py").write_text(
        "from pathlib import Path\nPath(__file__).with_name('hermes.started').touch()\n"
        "raise AssertionError('inherited startup imported')\n", encoding="utf-8",
    )
    return code


def _launch(code, surface, *options):
    return subprocess.run(
        [sys.executable, "-I", "-S", "-B", str(code / "elnox_bootstrap.py"),
         surface, "--launch-probe", *options],
        cwd=code, env={"HERMES_HOME": "/foreign", "HERMES_RUNTIME_DIR": "/foreign",
                       "PYTHONPATH": str(code), "NODE_OPTIONS": "--require=foreign"},
        stdin=subprocess.DEVNULL, capture_output=True, text=True, check=False, timeout=30,
    )


def _receipt(code, **changes):
    path = code / ".elnox-install.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps({**record, **changes}), encoding="utf-8")


@pytest.mark.parametrize(("surface", "profile"), [("cli", "default"), ("acp", "worker"), ("gateway", "worker")])
def test_admission_runs_real_python_entry_guard(install, surface, profile):
    before = set(install.parent.rglob("*"))
    options = ["--profile", "worker"] if surface == "acp" else []
    result = _launch(install, surface, *options)
    assert result.returncode == 0, result.stderr
    response = json.loads(result.stdout)
    assert response["launch_probe"] == {"entry": _ENTRIES[surface]}
    assert response["profile"] == profile
    assert set(install.parent.rglob("*")) == before


@pytest.mark.parametrize("surface", ["cli", "acp", "gateway", "desktop"])
@pytest.mark.parametrize(("failure", "reason"), [
    ("foreign", "different product or principal"),
    ("tampered", "installation receipt does not match the code directory identity"),
    ("update", "interrupted archive update"),
])
def test_all_surfaces_refuse_before_payload_resolution(install, surface, failure, reason):
    if failure == "foreign":
        _receipt(install, principal="uid:foreign")
    elif failure == "tampered":
        _receipt(install, directories={str(install): [123, 456]})
    else:
        (install / ".hermes-update-zip-swap").write_text("pending", encoding="utf-8")
    # Remove all runnable targets. A launch-first ordering would instead report
    # a missing file or runtime digest.
    for name in _ENTRIES.values():
        (install / name).unlink()
    result = _launch(install, surface)
    assert result.returncode == 1 and reason in result.stderr
    assert result.stdout == ""


def test_missing_or_delayed_probe_guard_cannot_fall_through(install):
    entry = install / "hermes_cli/main.py"
    original = entry.read_text(encoding="utf-8")
    entry.write_text('raise AssertionError("unguarded launch")\n' + original, encoding="utf-8")
    result = _launch(install, "cli")
    assert result.returncode == 1 and "first-statement launch probe guard" in result.stderr
    assert "unguarded launch" not in result.stderr


def test_real_electron_process_runs_only_after_admission(install):
    candidate = os.environ.get("ELNOX_TEST_ELECTRON_DIST")
    if not candidate:
        pytest.skip("set ELNOX_TEST_ELECTRON_DIST to the pinned Linux Electron distribution")
    distribution = Path(candidate).resolve(strict=True)
    target = install / "desktop-runtime"
    shutil.copytree(distribution, target)
    with (target / "electron").open("rb") as executable:
        digest = hashlib.file_digest(executable, "sha256").hexdigest()

    with (target / "libffmpeg.so").open("rb") as library:
        library_digest = hashlib.file_digest(library, "sha256").hexdigest()

    _receipt(install, desktop_probe_sha256=digest, desktop_ffmpeg_sha256="0" * 64)
    result = _launch(install, "desktop")
    assert result.returncode == 1 and "companion library differs from the installation receipt" in result.stderr

    _receipt(install, desktop_probe_sha256="0" * 64, desktop_ffmpeg_sha256=library_digest)
    result = _launch(install, "desktop")
    assert result.returncode == 1 and "differs from the installation receipt" in result.stderr

    _receipt(install, desktop_probe_sha256=digest)
    result = _launch(install, "desktop")
    assert result.returncode == 0, result.stderr
    response = json.loads(result.stdout)
    assert response["launch_probe"] == {
        "entry": "desktop-runtime/electron",
        "electron_version": (distribution / "version").read_text(encoding="utf-8").strip(),
    }
    assert not (install.parent / "desktop-state").exists()
    assert not (install / "hermes.started").exists()
