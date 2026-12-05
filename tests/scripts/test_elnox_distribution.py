"""Offline source installer, package identity and release boundary fixtures."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from scripts import release
from scripts.releases import r2_scope

ROOT = Path(__file__).resolve().parents[2]
HERMES_REPOSITORY = "NousResearch/hermes-agent"
LAB_REPOSITORY = "lumesky-nox/elnox-lab"


@pytest.mark.parametrize("installer", ["bash", "pwsh"])
@pytest.mark.parametrize("selector", [
    "explicit-elnox", "requested-origin", "installed-origin", "staged-origin", "staged-product",
    "destination", "hermes-home",
])
def test_legacy_installers_keep_elnox_out_of_the_hermes_ladder(tmp_path, installer, selector):
    executable = shutil.which(installer)
    if executable is None:
        pytest.skip(f"{installer} is unavailable")
    if installer == "bash" and sys.platform == "win32":
        pytest.skip("the POSIX installer fixture needs native POSIX paths")
    home = tmp_path / "home"
    dest = tmp_path / "dest"
    source = tmp_path / "local-origin"
    if selector == "destination":
        (dest / "code").mkdir(parents=True)
        (dest / "code" / ".elnox-install.json").write_text("{", encoding="utf-8")
    if selector == "hermes-home":
        home = tmp_path / "elnox" / ".elnox"
        home.mkdir(parents=True)
        (home.parent / "code").mkdir()
        (home.parent / "code" / ".elnox-install.json").touch()
    has_origin = selector in {"installed-origin", "staged-origin"}
    if has_origin:
        dest.mkdir()
        for args in (["init", "-b", "main"],
                     ["remote", "add", "origin", f"https://github.com/{LAB_REPOSITORY}.git"]):
            subprocess.run(["git", "-C", str(dest), *args], check=True, capture_output=True)
        before = (dest / ".git" / "config").read_bytes()
    if selector == "staged-product":
        source.mkdir()
        for file in ("elnox_bootstrap.py", "elnox_provision.py"):
            (source / file).touch()
        for args in (["init", "-b", "main"], ["add", "."],
                     ["-c", "user.email=fixture@example.invalid", "-c", "user.name=Fixture",
                      "commit", "-m", "elnox source fixture"]):
            subprocess.run(["git", "-C", str(source), *args], check=True, capture_output=True)
    url = f"https://github.com/{LAB_REPOSITORY}.git" if selector == "requested-origin" else str(source)
    env = dict(os.environ, HOME=str(tmp_path), USERPROFILE=str(tmp_path), HERMES_HOME=str(home),
               HERMES_INSTALL_DIR=str(dest), HERMES_REPO_URL=url)
    env.pop("ELNOX_DISTRIBUTION", None)
    if selector == "explicit-elnox":
        env["ELNOX_DISTRIBUTION"] = "1"
    staged = selector in {"staged-origin", "staged-product"}
    if installer == "bash":
        command = [executable, str(ROOT / "scripts/install.sh")]
        if staged:
            command.extend(["--stage", "repository", "--json"])
    elif selector == "staged-product":
        env["ELNOX_TEST_INSTALLER"] = str(ROOT / "scripts/install.ps1")
        env["ELNOX_TEST_DEST"] = str(dest)
        # Reuse host Git for the local clone instead of provisioning mingit.
        command = [executable, "-NoProfile", "-Command", """
            . $env:ELNOX_TEST_INSTALLER -InstallDir $env:ELNOX_TEST_DEST
            Initialize-ResolvedPaths
            function Ensure-Git { return $true }
            try { Invoke-StageByName 'repository' } catch { Write-Output "$_"; exit 1 }
        """]
    else:
        command = [executable, "-NoProfile", "-File", str(ROOT / "scripts/install.ps1"),
                   "-InstallDir", str(dest)]
        if staged:
            command.extend(["-Stage", "repository", "-Json"])
    result = subprocess.run(command, env=env, text=True, capture_output=True, check=False, timeout=25)
    assert result.returncode != 0
    refusal = (
        {"destination": "This is an elnox installation or checkout",
         "hermes-home": "This is an elnox installation or checkout",
         "installed-origin": "This checkout belongs to elnox",
         "staged-origin": "This checkout belongs to elnox",
         "staged-product": "The selected source contains elnox"}.get(selector, "This is the Hermes installer")
    )
    assert refusal in result.stdout + result.stderr
    assert not (home / "telemetry").exists()
    assert not list(tmp_path.glob("dest.broken-*"))
    if has_origin:
        assert (dest / ".git" / "config").read_bytes() == before
        assert not (dest / ".git" / "FETCH_HEAD").exists()
    if selector == "staged-product":
        assert not dest.exists()
        assert not list(tmp_path.glob(".hermes-clone-*"))


def test_cmd_checks_for_elnox_before_the_legacy_download():
    source = (ROOT / "scripts/install.cmd").read_text(encoding="utf-8")
    download = source.index("\npowershell -ExecutionPolicy")
    assert source.index("if defined ELNOX_DISTRIBUTION goto :elnox_source") < download
    assert source.index('if exist "%~dp0..\\elnox_bootstrap.py"') < download
    assert "scripts\\install_elnox.py --prefix" in source


@pytest.mark.parametrize("repo", [LAB_REPOSITORY, "Lumesky-Nox/Elnox"])
def test_elnox_never_inherits_a_hermes_release_feed(monkeypatch, repo):
    monkeypatch.setenv("GITHUB_REPOSITORY", repo)
    monkeypatch.setenv("CLOUDFLARE_R2_PUBLIC_URL", "https://unused.example")
    for explicit in (None, "https://unused.example"):
        with pytest.raises(ValueError, match="no approved release destination or update feed"):
            r2_scope.channel_public_base(explicit)


def test_hermes_feeds_keep_their_existing_defaults(monkeypatch):
    from scripts.releases.r2 import DEFAULT_PUBLIC_URL

    monkeypatch.setenv("GITHUB_REPOSITORY", HERMES_REPOSITORY)
    for name in ("R2_DISPOSABLE_RUN", "ELNOX_DISTRIBUTION", "CLOUDFLARE_R2_PUBLIC_URL"):
        monkeypatch.delenv(name, raising=False)
    assert r2_scope.channel_public_base() == DEFAULT_PUBLIC_URL
    assert r2_scope.channel_public_base("https://fixture.example/") == "https://fixture.example"


def test_explicit_elnox_channel_cannot_resolve_in_a_hermes_environment(monkeypatch):
    from scripts.releases import channel_build

    monkeypatch.setenv("GITHUB_REPOSITORY", HERMES_REPOSITORY)
    with pytest.raises(ValueError, match="no approved release destination or update feed"):
        channel_build.configured_publisher(LAB_REPOSITORY)


def test_local_release_command_refuses_the_elnox_source_tree_without_ci_identity(monkeypatch, capsys):
    monkeypatch.delenv("GITHUB_REPOSITORY", raising=False)
    monkeypatch.delenv("ELNOX_DISTRIBUTION", raising=False)
    monkeypatch.setattr(sys, "argv", ["release.py", "--build-commit", "main"])
    with pytest.raises(SystemExit) as refused:
        release.main()
    assert refused.value.code == 2
    assert "no approved release destination or update feed" in capsys.readouterr().err


def test_archive_uploader_refuses_elnox_before_opening_the_archive(tmp_path, monkeypatch, capsys):
    from scripts.releases import r2

    monkeypatch.setenv("GITHUB_REPOSITORY", LAB_REPOSITORY)
    with pytest.raises(SystemExit) as refused:
        r2.main(["put", "--tag", "fixture", "--key", "fixture", "--file", str(tmp_path / "absent")])
    assert refused.value.code == 2
    assert "no approved release destination or update feed" in capsys.readouterr().err


@pytest.mark.parametrize(("selector", "variant", "identity", "channel"), [
    (LAB_REPOSITORY, "", None, None),
    ("local-elnox", "", None, None),
    ("explicit-elnox", "", None, None),
    (HERMES_REPOSITORY, "", "com.nousresearch.hermes", "latest"),
    (HERMES_REPOSITORY, "light", "com.nousresearch.hermes-light", "light"),
    (HERMES_REPOSITORY, "bundled", "com.nousresearch.hermes-bundled", "latest"),
    (HERMES_REPOSITORY, "store", "com.nousresearch.hermes-bundled", None),
])
def test_electron_packaging_selects_identity_and_feed_offline(selector, variant, identity, channel):
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node is unavailable")
    version = subprocess.run([node, "--version"], check=True, capture_output=True, text=True).stdout
    if int(version.lstrip("v").split(".")[0]) < 24:
        pytest.skip("the Electron build configuration requires a supported Node")
    env = dict(os.environ, GITHUB_REPOSITORY=selector, HERMES_DESKTOP_VARIANT=variant)
    for name in ("ELNOX_DISTRIBUTION", "HERMES_PAYLOAD_TAG", "HERMES_BUILD_COMMIT",
                 "HERMES_CHANNEL_BUILD_JSON", "CLOUDFLARE_R2_PUBLIC_URL"):
        env.pop(name, None)
    if selector == "explicit-elnox":
        env.update(GITHUB_REPOSITORY=HERMES_REPOSITORY, ELNOX_DISTRIBUTION="1",
                   CLOUDFLARE_R2_PUBLIC_URL="https://fixture.example")
    if selector == "local-elnox":
        env.pop("GITHUB_REPOSITORY")
    command = (
        [node, "apps/desktop/scripts/run-electron-builder.mjs", "--dir"]
        if identity is None else
        [node, "-e", 'const {appId, publish} = require("./apps/desktop/electron-builder.config.cjs");'
                     'console.log(JSON.stringify({appId, publish}));']
    )
    result = subprocess.run(
        command,
        env=env, cwd=ROOT, check=False, capture_output=True, text=True, timeout=15,
    )
    if identity is None:
        assert result.returncode != 0
        assert "owner-approved package identity and update feed" in result.stderr
        assert not result.stdout
    else:
        assert result.returncode == 0, result.stderr
        package = json.loads(result.stdout)
        assert package["appId"] == identity
        assert package["publish"] == (
            [{"provider": "github", "owner": "NousResearch", "repo": "hermes-agent", "channel": channel}]
            if channel else None
        )


@pytest.mark.parametrize(("workflow", "jobs"), [
    ("archive-inputs", ("archive-inputs",)),
    ("bootstrap-installer-build", ("windows-x64", "macos-arm64")),
    ("canary-release", ("tag", "prune")),
    ("deploy-site", ("deploy-vercel", "deploy-docs")),
    ("desktop-bundled-release", ("validate", "stable-phase-result")),
    ("docker", ("release-publish", "release-publish-manifest")),
    ("stable-release-publication", ("reconcile",)),
    ("stable-release", ("admit", "acceptance", "publication", "complete")),
    ("termux-verify", ("r2-provisioned", "native-runtime")),
])
def test_inherited_workflow_jobs_require_the_hermes_repository(workflow, jobs):
    yaml = pytest.importorskip("hermes_yaml")
    config = yaml.safe_load((ROOT / ".github/workflows" / f"{workflow}.yml").read_text(encoding="utf-8"))
    for job in jobs:
        condition = config["jobs"][job]["if"]
        assert f"github.repository == '{HERMES_REPOSITORY}'" in condition
        assert LAB_REPOSITORY not in condition
    if workflow == "termux-verify":
        assert "if" not in config["jobs"]["contracts"]
        assert "if" not in config["jobs"]["tui"]
