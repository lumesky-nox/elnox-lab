"""Run the admitted macOS engine from disposable directories outside the checkout."""

import json
import os
from pathlib import Path
import runpy
import subprocess
import sys


PROBE = Path(__file__).resolve().parent


def _pm_fixture(stage, application, profile, scratch, plugins):
    uv = stage / "tools/uv"
    core = scratch / "pm" / profile.parent.name / profile.name
    if not core.exists():
        core.mkdir(parents=True)
        (core / "pyproject.toml").write_bytes(
            b'[project]\nname="elnox-fixture-core"\nversion="0.1.0"\nrequires-python=">=3.14"\n'
            b'dependencies=[]\n[tool.uv]\npackage=false\nno-index=true\n')
        subprocess.run([uv, "lock", "--offline", "--python", sys.executable], cwd=core,
                       check=True, capture_output=True, timeout=30)
    plugins["paths"].repo_root = lambda: core
    plugins["paths"].lockfile_path = lambda: application / "pm/lock.json"

    def runtime_command(worker, **_kwargs):
        code = ("import runpy, sys; from pathlib import Path; "
                f"sys.path[:0] = [{str(application)!r}, {str(stage / 'site')!r}]; import pm._uv; "
                f"pm._uv._toolchain = lambda **kw: (Path({str(uv)!r}), Path({sys.executable!r})); "
                f"runpy.run_path({str(worker)!r}, run_name='__main__')")
        return [sys.executable, "-I", "-S", "-B", "-c", code]

    plugins["client"].runtime_command = runtime_command


def _plugin(stage, scratch, application, profile, action, native):
    boundary = runpy.run_path(str(PROBE / "acceptance.py"))
    boundary["offline_sockets"]()
    os.environ.update(HERMES_HOME=str(profile), HERMES_INSTALL_ROOT=str(application),
                      HERMES_BUNDLED_PLUGINS=str(application / "plugins"))
    sys.path[:0] = [str(application), str(stage / "site")]
    plugins = runpy.run_path(str(PROBE / "plugins.py"))
    assert plugins["get_hermes_home"]() == profile and plugins["plugins_cmd"]._scan_on_install_enabled()
    plugins["plugin_catalog"].fetch_live_catalog = lambda **_kwargs: None
    _pm_fixture(stage, application, profile, scratch, plugins)
    entry, source, pins = plugins["catalog_entry"](scratch, action)
    fixture = plugins["Fixture"](profile, entry, source, pins)
    try:
        if action in plugins["ACTIONS"]:
            plugins["ACTIONS"][action](fixture)
        else:
            plugins["refusal"](fixture, action)
    finally:
        boundary["verify_provenance"](stage, application, profile)
        manifest = json.loads((stage / "manifest.json").read_bytes())
        native["audit_images"](stage, manifest["native"])
    print(f"PROOF {manifest['target']} inherited plugin {action}", flush=True)


def _configure(scratch):
    account = scratch / "account"
    temp = scratch / "temp"
    for path in (account, temp):
        path.mkdir(mode=0o700)
    os.environ.clear()
    os.environ.update(PATH="/usr/bin:/bin", HOME=str(account), TMPDIR=str(temp), LANG="C",
                      XDG_CACHE_HOME=str(account / "cache"), XDG_CONFIG_HOME=str(account / "config"),
                      XDG_DATA_HOME=str(account / "data"), XDG_STATE_HOME=str(account / "state"),
                      GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="file",
                      GIT_TERMINAL_PROMPT="0", UV_OFFLINE="1", UV_NO_INDEX="1", UV_NO_CACHE="1",
                      UV_PYTHON_DOWNLOADS="never", HERMES_DISABLE_LAZY_INSTALLS="1")


def _substitution(stage, native, manifest):
    key = "site/PIL/.dylibs/libjpeg.62.4.0.dylib"
    path = stage / key
    raw = path.read_bytes()
    try:
        path.write_bytes(b"disposable refused native image")
        try:
            native["verify_files"](stage, manifest["native"], wheels=True)
        except RuntimeError as exc:
            if str(exc) != f"substituted staged native image: {key}":
                raise
        else:
            raise RuntimeError("a substituted native image passed admission")
    finally:
        path.write_bytes(raw)
    extra = path.with_name("unadmitted-fixture.dylib")
    with extra.open("xb") as stream:
        stream.write(raw)
    try:
        try:
            native["verify_files"](stage, manifest["native"], wheels=True)
        except RuntimeError as exc:
            if not str(exc).startswith("unexpected staged native image:"):
                raise
        else:
            raise RuntimeError("an extra native image passed admission")
    finally:
        extra.unlink()
    native["verify_files"](stage, manifest["native"], wheels=True)
    print("PROOF substituted and additional native images refused before import", flush=True)


def qualify(stage, scratch, stock, native):
    _configure(scratch)
    manifest = json.loads((stage / "manifest.json").read_bytes())
    result = native["smoke"](stage, scratch, manifest)
    print("PROOF native runtime " + json.dumps(result, sort_keys=True), flush=True)
    if not manifest["blockedWheels"]:
        _substitution(stage, native, manifest)
        result["plugins"] = _exercise_plugins(stage, scratch, stock)
    (scratch / "native-evidence.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _exercise_plugins(stage, scratch, stock):
    fixture = runpy.run_path(str(PROBE / "fixture_lane.py"))
    fixture["fixture"](Path("/usr/bin/git"), scratch)
    app = stage / "application"
    fenko, scout = (scratch / "product/profiles" / name for name in ("fenko", "scout"))
    peer = scratch / "stock-profile"
    for path in (fenko, scout, peer):
        path.mkdir(parents=True, mode=0o700)
    (fenko.parents[1] / "config.yaml").write_bytes(b"plugins: {}\n")
    (peer / "config.yaml").write_bytes(b"fixture: independent stock profile\n")
    (peer / ".env").write_bytes(b"ELNOX_TEST_SENTINEL=stock-peer\n")
    checks = []

    def run(source, profile, action):
        subprocess.run([sys.executable, "-I", "-S", "-B", Path(__file__), "plugin", stage, scratch, source, profile, action],
                       cwd=scratch, check=True, timeout=180)
        checks.append(action)

    run(stock, peer, "stock-install")
    run(stock, peer, "enable")
    fingerprint = fixture["fingerprint"]
    original = tuple(map(fingerprint, (peer, stock, app, scout)))
    for action in ("bundled", "install", "enable", "update", "remove"):
        run(app, fenko, action)
    if tuple(map(fingerprint, (peer, stock, app, scout))) != original:
        raise RuntimeError("Fenko plugin lifecycle changed independent stock, Scout or application data")
    fenko_before = fingerprint(fenko)
    run(app, scout, "defaults")
    for action in ("wrong-sha", "bad-path", "incompatible", "removed", "missing-dep"):
        profile = scratch / "refusals" / action
        profile.mkdir(parents=True, mode=0o700)
        run(app, profile, action)
    if tuple(map(fingerprint, (peer, stock, app))) != original[:3] or fingerprint(fenko) != fenko_before:
        raise RuntimeError("Scout or refusal cases changed the Fenko, stock or application files")
    print("PROOF stock profile, stock application, staged elnox and separate profile files preserved", flush=True)
    return {"checks": checks, "stockPreserved": True, "separateFenkoScout": True}


if __name__ == "__main__":
    os.umask(0o077)
    operation, stage, scratch, application, *extra = sys.argv[1:]
    tools = runpy.run_path(str(PROBE / "native.py"))
    if operation == "qualify":
        qualify(Path(stage), Path(scratch), Path(application), tools)
    elif operation == "plugin":
        _plugin(Path(stage), Path(scratch), Path(application), Path(extra[0]), extra[1], tools)
    else:
        raise ValueError(operation)
