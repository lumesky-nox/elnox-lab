"""Exercise the inherited Windows plugin operations with a local reviewed fixture."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from hermes_cli import plugin_catalog, plugins_cmd
from hermes_cli.default_plugins import install_defaults
from hermes_cli.main import main as hermes_main
from hermes_cli.plugins import get_plugin_manager
from hermes_cli.plugins_admission import DependencyConflict
from hermes_cli.plugins_manifest import running_hermes_version
from hermes_constants import get_hermes_home
from plugins.plugin_storage import plugin_db
from pm import client, paths


def listing() -> dict:
    manager = get_plugin_manager()
    manager.discover_and_load(force=True)
    return {row["name"]: row for row in manager.list_plugins()}


def cli(*args) -> None:
    sys.argv = ["hermes", "plugins", *args]
    hermes_main()


def refused(*args) -> None:
    try:
        cli(*args)
    except SystemExit as exc:
        if exc.code == 1:
            return
        raise
    raise RuntimeError(f"unexpectedly accepted {args}")


def fixture_worker(stage: Path, app: Path, profile: Path, scratch: Path) -> None:
    uv = stage / "tools/uv.exe"
    core = scratch / "pm" / profile.parent.name / profile.name
    if not core.exists():
        core.mkdir(parents=True)
        (core / "pyproject.toml").write_bytes(
            b'[project]\nname="elnox-fixture-core"\nversion="0.1.0"\nrequires-python=">=3.14"\n'
            b'dependencies=[]\n[tool.uv]\npackage=false\nno-index=true\n')
        subprocess.run([str(uv), "lock", "--offline", "--python", sys.executable], cwd=core,
                       check=True, capture_output=True, timeout=30)
    # Supply only fixture tool discovery and core workspace selection. The staged PM worker plans and
    # installs dependencies through its real offline transaction.
    paths.repo_root = lambda: core
    paths.lockfile_path = lambda: app / "pm/lock.json"

    def command(worker, **kwargs):
        code = ("import runpy, sys; from pathlib import Path; "
                f"sys.path[:0] = [{str(app)!r}, {str(stage / 'site')!r}]; import pm._uv; "
                f"pm._uv._toolchain = lambda **kw: (Path({str(uv)!r}), Path({sys.executable!r})); "
                f"runpy.run_path({str(worker)!r}, run_name='__main__')")
        return [sys.executable, "-I", "-S", "-B", "-c", code]

    client.runtime_command = command


def catalog_entry(scratch: Path, action: str):
    pins = json.loads((scratch / "fixture-pins.json").read_bytes())
    repo = (scratch / "fixture").as_uri()
    entry = plugin_catalog.PluginCatalogEntry(
        name="parity-proof", repo=repo, subdir="extensions/parity-proof",
        sha=pins["second" if action == "update" else "first"], tier="community",
        description="Reviewed disposable fixture", maintainer="elnox CI",
        requires_hermes=">0.23.6" if action == "incompatible" else ">=0.23.6",
    )
    checked = plugin_catalog.load_catalog()
    assert len(checked) >= 2787
    assert plugin_catalog.find_removed("or-picker")
    plugin_catalog.load_catalog = lambda catalog_dir=None: [entry] if catalog_dir is None else checked
    return entry, repo + "#extensions/parity-proof", pins


def exercise(profile: Path, action: str, entry, location: str, pins: dict) -> None:
    destination = profile / "plugins/parity-proof"
    if action == "bundled":
        assert running_hermes_version() == "0.23.6"
        cli("enable", "security-guidance")
        row = listing()["security-guidance"]
        assert row["enabled"] and row["source"] == "bundled" and row["hooks"] == 2, row
    elif action in {"install", "stock-install"}:
        if action == "stock-install":
            cli("install", location, "--ref", pins["first"], "--no-enable")
        else:
            cli("install", "parity-proof", "--no-enable")
        row = listing()["parity-proof"]
        assert not row["enabled"] and row["tools"] == 0, row
        assert (destination / "version.txt").read_text() == "1.0.0"
        assert not (destination / "outside.txt").exists()
    elif action == "enable":
        cli("enable", "parity-proof")
        row = listing()["parity-proof"]
        assert row["enabled"] and row["tools"] == 1, row
        with plugin_db("parity-proof") as conn:
            conn.execute("create table proof (data text)")
            conn.execute("insert into proof values ('retained')")
    elif action == "update":
        cli("update", "parity-proof")
        assert (destination / "version.txt").read_text() == "1.0.1"
        meta = json.loads((profile / "plugins/.install-metadata.json").read_bytes())["parity-proof"]
        assert meta["revision"] == meta["catalog"]["pin"] == pins["second"]
        with plugin_db("parity-proof") as conn:
            assert conn.execute("select data from proof").fetchone()[0] == "retained"
    elif action == "remove":
        cli("disable", "parity-proof")
        assert not listing()["parity-proof"]["enabled"]
        cli("remove", "parity-proof")
        assert not destination.exists() and (profile / "plugin-data/parity-proof/data.db").is_file()
    else:
        policies(profile, action, entry, location, pins)


def policies(profile: Path, action: str, entry, location: str, pins: dict) -> None:
    target = profile / "plugins/parity-proof"
    if action == "defaults":
        assert "parity-proof" not in listing() and not (profile / "plugin-data/parity-proof").exists()
        assert install_defaults(profile, entries=[entry]).get("skipped") == "lazy-installs-disabled"
        os.environ["HERMES_DISABLE_LAZY_INSTALLS"] = "0"
        (profile / "config.yaml").write_bytes(b"plugins:\n  disabled: [parity-proof]\n")
        for _ in range(2):
            assert install_defaults(profile, entries=[entry]) == {"installed": [], "owed": []}
        from hermes_cli.config import load_config

        assert "parity-proof" in load_config()["plugins"]["disabled"]
    elif action == "wrong-sha":
        refused("install", location, "--ref", "1" * 40, "--no-enable")
    elif action == "bad-path":
        refused("install", location.replace("#extensions", "#../extensions"), "--ref", pins["first"], "--no-enable")
    elif action == "incompatible":
        refused("install", "parity-proof", "--no-enable")
    elif action == "removed":
        refused("install", location, "--ref", pins["removed"], "--no-enable")
        assert not (profile / "plugins/or-picker").exists()
    elif action == "missing-dep":
        cli("install", location, "--ref", pins["missing"], "--no-enable")
        try:
            cli("enable", "parity-proof")
        except DependencyConflict as exc:
            assert "elnox-local-fixture-package-absent==1.0.0" in str(exc), exc
        else:
            raise RuntimeError("offline plugin with a missing dependency was admitted")
        assert not listing()["parity-proof"]["enabled"]
        return
    else:
        raise ValueError(action)
    assert not target.exists()


def main():
    parser = argparse.ArgumentParser()
    for key in ("stage", "application", "profile"):
        parser.add_argument(key, type=Path)
    parser.add_argument("action")
    parser.add_argument("scratch", type=Path)
    args = parser.parse_args()
    assert get_hermes_home() == args.profile
    assert plugins_cmd._scan_on_install_enabled()
    plugin_catalog.fetch_live_catalog = lambda **kwargs: None
    fixture_worker(args.stage, args.application, args.profile, args.scratch)
    entry, location, pins = catalog_entry(args.scratch, args.action)
    exercise(args.profile, args.action, entry, location, pins)
    print(f"PROOF Windows plugin {args.action}", flush=True)


if __name__ == "__main__":
    main()
