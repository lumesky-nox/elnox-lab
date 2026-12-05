"""Offline distribution authority and native-source entry point coverage."""

import os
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


@pytest.fixture
def repository(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-b", "main")
    git(root, "remote", "add", "origin", source.REPOSITORY)
    for name in (*source.FILES, "pyproject.toml"):
        dest = root / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dest)
    return root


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
