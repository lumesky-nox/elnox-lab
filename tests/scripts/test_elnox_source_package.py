"""Offline distribution authority and native-source entry point coverage."""

import os
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

import pytest

from scripts.elnox_dist import source

ROOT = Path(__file__).resolve().parents[2]


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True).stdout.decode().strip()


def make_repository(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-b", "main")
    git(root, "remote", "add", "origin", source.REPOSITORY)
    for name in (*source.FILES, "pyproject.toml"):
        dest = root / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dest)
    return root


@pytest.fixture
def repository(tmp_path):
    return make_repository(tmp_path)


def commit(root, message="rehearsal source"):
    git(root, "add", ".")
    git(root, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-m", message)
    return git(root, "rev-parse", "HEAD")


def package_for(root, revision, name="elnox.zip"):
    path = root.parent / name
    pin = source.prepare(root, revision, path)
    return path, pin


def test_package_uses_git_bytes_and_is_reproducible(repository):
    revision = commit(repository)
    first, pin = package_for(repository, revision)
    (repository / "SOUL.md").write_text("worktree change", encoding="utf-8")
    (repository / "local-secret").write_text("synthetic sentinel", encoding="utf-8")
    second, other_pin = package_for(repository, revision, "second.zip")
    assert first.read_bytes() == second.read_bytes()
    assert pin == other_pin
    verified = source.verify(first, pin)
    assert verified.commit == revision
    assert verified.files["SOUL.md"] == (ROOT / "SOUL.md").read_bytes()
    assert "local-secret" not in verified.files


@pytest.mark.parametrize("case", ["branch", "missing-commit", "origin", "missing-notice", "executable"])
def test_source_preparation_refuses_unverified_inputs(repository, case):
    if case == "missing-notice":
        (repository / "LICENSE").unlink()
    revision = commit(repository)
    if case == "branch":
        revision = "main"
    if case == "missing-commit":
        revision = "1" * 40
    if case == "origin":
        git(repository, "remote", "set-url", "origin", str(repository.parent))
    if case == "executable":
        git(repository, "update-index", "--chmod=+x", "elnox_bootstrap.py")
        git(repository, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
            "commit", "-m", "unexpected mode")
        revision = git(repository, "rev-parse", "HEAD")
    with pytest.raises(source.DistributionRefusal):
        source.prepare(repository, revision, repository.parent / "refused.zip")
    assert not (repository.parent / "refused.zip").exists()


@pytest.mark.parametrize("case", ["wrong-pin", "changed-payload", "unexpected-path", "interrupted"])
def test_verifier_refuses_an_untrusted_or_incomplete_package(repository, case):
    path, pin = package_for(repository, commit(repository))
    if case == "wrong-pin":
        pin = "a" * 64
    elif case == "interrupted":
        path.write_bytes(path.read_bytes()[:100])
    else:
        replacement = path.with_name("changed.zip")
        with zipfile.ZipFile(path) as original, zipfile.ZipFile(replacement, "w") as altered:
            for member in original.infolist():
                data = original.read(member)
                if case == "changed-payload" and member.filename == "SOUL.md":
                    data = b"other content"
                altered.writestr(member, data)
            if case == "unexpected-path":
                altered.writestr("../outside-staging", b"fixture")
        path = replacement
    with pytest.raises((source.DistributionRefusal, zipfile.BadZipFile)):
        source.verify(path, pin)
    assert not (path.parent / "outside-staging").exists()


@pytest.mark.skipif(sys.platform == "win32", reason="symlink privilege depends on runner policy")
def test_package_path_alias_is_refused(repository):
    path, pin = package_for(repository, commit(repository))
    alias = path.with_name("alias.zip")
    alias.symlink_to(path)
    with pytest.raises(source.DistributionRefusal, match="unaliased"):
        source.verify(alias, pin)


@pytest.mark.parametrize(("system", "machine", "target"), [
    ("linux", "aarch64", "linux-arm64"), ("darwin", "x86_64", "darwin-x64"),
    ("darwin", "arm64", "darwin-arm64"), ("win32", "AMD64", "win32-x64"),
    ("win32", "arm64", None), ("linux", "i686", None),
])
def test_target_selection(system, machine, target):
    if target:
        assert source.target_for(system, machine) == target
    else:
        with pytest.raises(source.DistributionRefusal, match="unsupported"):
            source.target_for(system, machine)


@pytest.mark.platforms("linux", "macos")
def test_verified_package_installer_preserves_the_peer_and_repeat_data(repository):
    path, pin = package_for(repository, commit(repository))
    prefix = path.parent / "private elnox"
    peer = path.parent / ".hermes"
    peer.mkdir()
    sentinel = peer / "config.yaml"
    sentinel.write_text("synthetic fixture\n", encoding="utf-8")
    env = dict(os.environ, ELNOX_PYTHON=sys.executable, HERMES_HOME=str(peer))
    command = [str(ROOT / "scripts/install-elnox"), "--package", str(path),
               "--manifest-sha256", pin, "--prefix", str(prefix), "--foreign-root", str(peer)]
    subprocess.run(command, env=env, check=True, capture_output=True)
    receipt = prefix / "code/.elnox-install.json"
    kept = receipt.read_bytes()
    user_data = prefix / ".elnox/profiles/fenko/user-note"
    user_data.write_text("keep me", encoding="utf-8")
    subprocess.run(command, env=env, check=True, capture_output=True)
    assert receipt.read_bytes() == kept
    assert set(p.name for p in user_data.parents[1].iterdir()) == {"fenko", "scout", "echo", "null"}
    assert user_data.read_text(encoding="utf-8") == "keep me"
    assert sentinel.read_text(encoding="utf-8") == "synthetic fixture\n"
    refusal = subprocess.run([*command[:-4], "--prefix", str(peer)], env=env, check=False, capture_output=True)
    assert refusal.returncode != 0
    assert b"elnox install refused" in refusal.stderr


@pytest.fixture
def installed_and_candidate(repository):
    baseline, pin = package_for(repository, commit(repository))
    prefix = repository.parent / "selected elnox"
    command = [sys.executable, "-I", "-S", "-B", str(ROOT / "scripts/elnox_distribution.py")]
    subprocess.run([*command, "install", "--package", str(baseline), "--manifest-sha256", pin, "--prefix", str(prefix)],
                   check=True, capture_output=True)
    receipt = prefix / "code/.elnox-install.json"
    installation_id = json.loads(receipt.read_bytes())["installation_id"]
    with (repository / "elnox_agents.py").open("ab") as file:
        file.write(b"\n# Fixture candidate revision.\n")
    candidate, candidate_pin = package_for(repository, commit(repository, "candidate"), "candidate.zip")
    return prefix, receipt, [
        *command, "plan", "--repo", str(repository), "--prefix", str(prefix), "--installation-id", installation_id,
        "--installed-package", str(baseline), "--installed-manifest-sha256", pin,
        "--package", str(candidate), "--manifest-sha256", candidate_pin, "--json",
    ]


def _plan(command, *extra):
    outcome = subprocess.run([*command, *extra], check=False, text=True, capture_output=True, timeout=35)
    return outcome.returncode, json.loads(outcome.stdout)


@pytest.mark.platforms("linux", "macos")
def test_upgrade_previews_are_read_only_and_concurrent(installed_and_candidate):
    prefix, receipt, command = installed_and_candidate
    before = {file: file.read_bytes() for file in prefix.rglob("*") if file.is_file()}
    with ThreadPoolExecutor(max_workers=2) as workers:
        first = workers.submit(_plan, command, "--rehearse")
        second = workers.submit(_plan, command, "--rehearse")
        assert first.result() == second.result()
        code, plan = first.result()
    assert code == 0
    assert plan["rehearsed"]
    assert plan["activation"] == "unavailable"
    assert plan["installed_files_changed"] == ["elnox_agents.py"]
    assert plan["requires_exclusive_lease"] and plan["requires_restart"]
    assert {file: file.read_bytes() for file in prefix.rglob("*") if file.is_file()} == before
    assert receipt.read_bytes() == before[receipt]
    preview = subprocess.run(command[:-1], check=True, text=True, capture_output=True, timeout=35)
    assert "elnox source upgrade preview" in preview.stdout
    assert "exclusive runtime lease and restart" in preview.stdout


def _set_arg(command, flag, value):
    command[command.index(flag) + 1] = str(value)


def _select_diverged(repository, command):
    git(repository, "switch", "--orphan", "fixture-diverged")
    for name in (*source.FILES, "pyproject.toml"):
        dest = repository / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dest)
    diverged, pin = package_for(repository, commit(repository, "diverged"), "diverged.zip")
    _set_arg(command, "--package", diverged)
    _set_arg(command, "--manifest-sha256", pin)


@pytest.mark.platforms("linux", "macos")
@pytest.mark.parametrize(("case", "expected"), [
    ("dirty", "clean, explicit checkout"),
    ("corrupt", "source manifest does not match"),
    ("other-identity", "differs from the selected installation"),
    ("duplicate", "duplicate installation ID"),
    ("stale", "installed file does not match its receipt"),
    ("diverged", "candidate must descend"),
])
def test_upgrade_refusals_do_not_write(installed_and_candidate, repository, case, expected):
    prefix, receipt, command = installed_and_candidate
    faults = {
        "dirty": lambda: (repository / "SOUL.md").write_text("local changes", encoding="utf-8"),
        "corrupt": lambda: _set_arg(command, "--manifest-sha256", "1" * 64),
        "other-identity": lambda: _set_arg(command, "--installation-id", "0" * 32),
        "duplicate": lambda: command.extend(["--other-prefix", str(prefix)]),
        "stale": lambda: (prefix / "code/SOUL.md").write_text("changed after provisioning", encoding="utf-8"),
        "diverged": lambda: _select_diverged(repository, command),
    }
    faults[case]()
    before = receipt.read_bytes()
    code, refusal = _plan(command)
    assert code == 2
    assert refusal["result"] == "refused"
    assert expected in refusal["message"]
    assert receipt.read_bytes() == before


@pytest.mark.platforms("linux", "macos")
@pytest.mark.parametrize("alias", [False, True])
def test_staging_cannot_use_a_redirected_hermes_temp_directory(repository, alias):
    path, pin = package_for(repository, commit(repository))
    peer = path.parent / "Hermes home fixture"
    peer.mkdir()
    sentinel = peer / "existing"
    sentinel.write_bytes(b"fixture")
    prefix = path.parent / "elnox"
    redirected = path.parent / "temp alias" if alias else peer
    if alias:
        redirected.symlink_to(peer, target_is_directory=True)
    env = dict(os.environ, HERMES_HOME=str(peer), TMPDIR=str(redirected))
    result = subprocess.run(
        [sys.executable, "-I", "-S", "-B", str(ROOT / "scripts/elnox_distribution.py"),
         "install", "--package", str(path), "--manifest-sha256", pin, "--prefix", str(prefix)],
        env=env, capture_output=True, text=True, check=False, timeout=15,
    )
    assert result.returncode == 2
    assert "overlaps a foreign root" in result.stderr
    assert {item.name: item.read_bytes() for item in peer.iterdir()} == {"existing": b"fixture"}
    assert not prefix.exists()


@pytest.mark.platforms("linux", "macos")
def test_staging_refuses_shared_writable_nonsticky_parent(tmp_path, monkeypatch):
    from scripts.elnox_dist.staging import private_stage

    shared = tmp_path / "shared"
    shared.mkdir()
    shared.chmod(0o777)
    monkeypatch.setenv("TMPDIR", str(shared))
    with pytest.raises(source.DistributionRefusal, match="writable by another principal"), private_stage([]):
        pytest.fail("unprotected staging parent was used")
    assert not list(shared.iterdir())


@pytest.mark.platforms("linux", "macos")
def test_upgrade_refuses_an_ancestor_as_a_rollback(installed_and_candidate):
    prefix, _, command = installed_and_candidate
    baseline = Path(command[command.index("--installed-package") + 1])
    baseline_pin = command[command.index("--installed-manifest-sha256") + 1]
    candidate = Path(command[command.index("--package") + 1])
    candidate_pin = command[command.index("--manifest-sha256") + 1]
    newer = prefix.parent / "newer installation"
    subprocess.run([*command[:5], "install", "--package", str(candidate),
                    "--manifest-sha256", candidate_pin, "--prefix", str(newer)],
                   check=True, capture_output=True, timeout=30)
    newer_receipt = newer / "code/.elnox-install.json"
    before = newer_receipt.read_bytes()
    for flag, value in (
        ("--prefix", newer), ("--installation-id", json.loads(before)["installation_id"]),
        ("--installed-package", candidate), ("--installed-manifest-sha256", candidate_pin),
        ("--package", baseline), ("--manifest-sha256", baseline_pin),
    ):
        _set_arg(command, flag, value)
    code, refusal = _plan(command)
    assert code == 2
    assert "rollback is unapproved" in refusal["message"]
    assert newer_receipt.read_bytes() == before
