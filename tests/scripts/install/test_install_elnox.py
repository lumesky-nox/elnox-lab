"""Run the retained Linux installer and its published command files."""

from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys

import pytest


pytestmark = pytest.mark.platforms("linux")
_REPO = Path(__file__).resolve().parents[3]
_INSTALLER = _REPO / "scripts/install-elnox"
_RECEIPT = Path("code/.elnox-install.json")
_AGENTS = {"morphy", "echo", "scout", "forge"}


def _run(*arguments, cwd, env=None):
    return subprocess.run([str(arg) for arg in arguments], cwd=cwd, env=env or {}, text=True,
                          capture_output=True, timeout=20, check=False)


def _install(prefix, *, peer=None, cwd=None):
    arguments = [] if peer is None else ["--foreign-root", peer]
    env = {"PATH": f"{Path(sys.executable).parent}:/usr/bin:/bin"}
    if peer is not None:
        env["HERMES_HOME"] = str(peer)
    return _run(_INSTALLER, "--prefix", prefix, *arguments, cwd=cwd or prefix.parent, env=env)


def _seed_hermes(peer):
    default = peer / "profiles" / "default"
    default.mkdir(parents=True)
    (default / "config.yaml").write_text("model: synthetic-hermes\n", encoding="utf-8")
    (peer / ".env").write_text("SYNTHETIC_HERMES_SENTINEL=1\n", encoding="utf-8")
    (peer / "hermes_bootstrap.py").touch()
    command = peer / "bin/hermes"
    command.parent.mkdir()
    command.write_text("#!/bin/sh\nprintf 'synthetic Hermes default\\n'\n", encoding="utf-8")
    command.chmod(0o700)


def _identity(path):
    info = path.lstat()
    return [info.st_dev, info.st_ino]


def _snapshot(root):
    entries = {}
    for path in root.rglob("*"):
        info = path.lstat()
        contents = None
        if stat.S_ISLNK(info.st_mode):
            contents = os.readlink(path)
        elif stat.S_ISREG(info.st_mode):
            contents = path.read_bytes()
        entries[str(path.relative_to(root))] = (info.st_ino, info.st_mode, contents)
    return entries


def _status(prefix, *arguments, command="elnox", cwd=None, env=None):
    args = () if command == "elnox-desktop" else ("status", *arguments)
    result = _run(prefix / "bin" / command, *args, cwd=cwd or prefix.parent, env=env)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


@pytest.mark.parametrize("hermes_first", [True, False], ids=["hermes-first", "elnox-first"])
def test_source_install_and_admitted_launch_preserve_synthetic_hermes_in_both_orders(tmp_path, hermes_first):
    prefix = tmp_path / "private elnox prefix"
    peer = tmp_path / "synthetic Hermes"
    if hermes_first:
        _seed_hermes(peer)
        existing_peer = _snapshot(peer)

    installed = _install(prefix, peer=peer, cwd=peer if hermes_first else tmp_path)
    assert installed.returncode == 0, installed.stderr
    if hermes_first:
        assert _snapshot(peer) == existing_peer
    else:
        before_peer = _snapshot(prefix)
        _seed_hermes(peer)
        assert _snapshot(prefix) == before_peer
    existing_peer = _snapshot(peer)

    receipt = json.loads((prefix / _RECEIPT).read_bytes())
    assert receipt["principal"] == f"uid:{os.getuid()}"
    license_bytes = (prefix / "code/LICENSE").read_bytes()
    assert license_bytes == (_REPO / "LICENSE").read_bytes()
    assert receipt["license_sha256"] == hashlib.sha256(license_bytes).hexdigest()
    assert all(receipt["directories"][str(prefix / name)] == _identity(prefix / name)
               for name in (".", ".elnox", "code", "runtime", "bin"))
    profiles = prefix / ".elnox/profiles"
    assert {profile.name for profile in profiles.iterdir()} == _AGENTS
    assert all((profiles / profile / ".env").read_bytes() == b"" for profile in _AGENTS)
    assert set(path.name for path in (prefix / "bin").iterdir()) == {"elnox", "elnox-acp", "elnox-desktop"}
    contaminated = {"HERMES_HOME": str(peer), "HERMES_RUNTIME_DIR": str(peer / "tools")}
    for command in ("elnox", "elnox-acp", "elnox-desktop"):
        admitted = _status(prefix, command=command, cwd=peer, env=contaminated)
        assert admitted["identity"] == {key: receipt[key] for key in ("product", "installation_id", "principal")}
        assert admitted["profile"] == "morphy"
        assert admitted["code_root"] == str(prefix / "code")
        assert admitted["data_root"] == str(prefix / ".elnox")
        assert admitted["runtime_root"] == str(prefix / "runtime")
    assert not (prefix / "desktop-state").exists()

    hermes = _run(peer / "bin/hermes", cwd=prefix)
    assert hermes.returncode == 0, hermes.stderr
    assert hermes.stdout == "synthetic Hermes default\n"
    assert _snapshot(peer) == existing_peer


def test_repeat_install_preserves_renamed_deleted_and_edited_profiles(tmp_path):
    prefix = tmp_path / "elnox"
    result = _install(prefix)
    assert result.returncode == 0, result.stderr
    profiles = prefix / ".elnox/profiles"
    (profiles / "morphy").rename(profiles / "my-assistant")
    shutil.rmtree(profiles / "forge")
    (profiles / "my-assistant" / "SOUL.md").write_text("Owner's SOUL\n", encoding="utf-8")
    (profiles / "scout" / "config.yaml").write_text('model: "owner-model"\n', encoding="utf-8")
    before = _snapshot(prefix)

    repeated = _install(prefix)
    assert repeated.returncode == 0, repeated.stderr
    assert repeated.stdout.rstrip().endswith("(already-provisioned)")
    assert _snapshot(prefix) == before
    assert _status(prefix)["profile"] == "default"
    assert _status(prefix, "--profile", "my-assistant")["profile"] == "my-assistant"


def test_repeat_install_accepts_version_one_source_receipt_without_license(tmp_path):
    prefix = tmp_path / "elnox"
    installed = _install(prefix)
    assert installed.returncode == 0, installed.stderr
    receipt = prefix / _RECEIPT
    record = json.loads(receipt.read_bytes())
    record["source_install_version"] = 1
    del record["license_sha256"]
    receipt.write_text(json.dumps(record), encoding="utf-8")
    (prefix / "code/LICENSE").unlink()
    before = _snapshot(prefix)

    repeated = _install(prefix)
    assert repeated.returncode == 0, repeated.stderr
    assert _snapshot(prefix) == before
    assert _status(prefix)["profile"] == "morphy"


@pytest.mark.parametrize("removed_digest", [True, False], ids=["missing-digest", "damaged-license"])
def test_repeat_install_refuses_invalid_enrolled_license(tmp_path, removed_digest):
    prefix = tmp_path / "elnox"
    installed = _install(prefix)
    assert installed.returncode == 0, installed.stderr
    if removed_digest:
        receipt = prefix / _RECEIPT
        record = json.loads(receipt.read_bytes())
        del record["license_sha256"]
        receipt.write_text(json.dumps(record), encoding="utf-8")
    else:
        (prefix / "code/LICENSE").write_text("corrupted license\n", encoding="utf-8")
    before = _snapshot(prefix)

    refused = _install(prefix)
    assert refused.returncode == 1
    assert ("license_sha256" if removed_digest else "installed file does not match its receipt: LICENSE") in refused.stderr
    assert _snapshot(prefix) == before


def test_concurrent_installers_publish_only_one_installation(tmp_path):
    prefix = tmp_path / "elnox"
    before = set(tmp_path.iterdir())
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(lambda _: _install(prefix), range(3)))
    assert all(result.returncode == 0 for result in results), [result.stderr for result in results]
    assert sum(result.stdout.rstrip().endswith("(provisioned)") for result in results) == 1
    assert all(result.stdout.rstrip().endswith(("(provisioned)", "(already-provisioned)")) for result in results)
    assert _status(prefix)["profile"] == "morphy"
    assert set(tmp_path.iterdir()) == {*before, prefix}


def _interrupt_install(prefix, stage):
    # Run the same installer entry point with a hard process exit at a durable
    # boundary. The normal installer has no fault-injection argument or env.
    prelude = """\
import os, runpy, sys
from pathlib import Path
source, selected, prefix = sys.argv[1:]
sys.path.insert(0, source)
import elnox_provision

def interrupt(*args):
    assert not (Path(prefix) / 'bin').exists()
    os._exit(73)

if selected == 'enrollment':
    elnox_provision._enroll = interrupt
else:
    publish = elnox_provision._publish
    def interrupt_bin(parent, stage_name, destination='.elnox'):
        if destination == 'bin':
            interrupt()
        publish(parent, stage_name, destination)
    elnox_provision._publish = interrupt_bin
script = str(Path(source) / 'scripts/install_elnox.py')
sys.argv = [script, '--prefix', prefix]
runpy.run_path(script, run_name='__main__')
"""
    return _run(sys.executable, "-I", "-S", "-B", "-c", prelude, _REPO, stage, prefix, cwd=prefix.parent)


@pytest.mark.parametrize(("stage", "outcome"), [("enrollment", "recovered"), ("launchers", "already-provisioned")])
def test_interrupted_install_replays_without_reseeding(tmp_path, stage, outcome):
    prefix = tmp_path / "elnox"
    interrupted = _interrupt_install(prefix, stage)
    assert interrupted.returncode == 73, interrupted.stderr
    assert not (prefix / "bin").exists()
    home = prefix / ".elnox"
    inode = _identity(home)
    config = home / "profiles/morphy/config.yaml"
    config.write_text("model: user-during-recovery\n", encoding="utf-8")

    restored = _install(prefix)
    assert restored.returncode == 0, restored.stderr
    assert restored.stdout.rstrip().endswith(f"({outcome})")
    assert _identity(home) == inode
    assert config.read_text(encoding="utf-8") == "model: user-during-recovery\n"
    assert _status(prefix)["profile"] == "morphy"


def test_interrupted_enrollment_refuses_a_copied_data_inode(tmp_path):
    prefix = tmp_path / "elnox"
    interrupted = _interrupt_install(prefix, "enrollment")
    assert interrupted.returncode == 73, interrupted.stderr
    original = (prefix / ".elnox").rename(prefix / "previous-data")
    shutil.copytree(original, prefix / ".elnox")
    before = _snapshot(prefix)

    refused = _install(prefix)
    assert refused.returncode == 1
    assert "does not match this installation and directory" in refused.stderr
    assert _snapshot(prefix) == before
    assert not (prefix / "bin").exists()


@pytest.mark.parametrize(("target", "peer_root", "explicit"), [
    ("hermes", "hermes", True), ("hermes/elnox", "hermes", False),
    ("elnox", "elnox/hermes", True), (".hermes", "hermes", True),
], ids=["peer-prefix", "nested-peer", "peer-descendant", "reserved-hermes"])
def test_refuses_to_write_into_hermes_prefixes(tmp_path, target, peer_root, explicit):
    prefix = tmp_path / target
    peer = tmp_path / peer_root
    _seed_hermes(peer)
    before = _snapshot(tmp_path)
    refused = _install(prefix, peer=peer if explicit else None)
    assert refused.returncode == 1
    assert "elnox install refused" in refused.stderr
    assert _snapshot(tmp_path) == before


@pytest.mark.parametrize("case", ["unowned", "symlink", "peer-writable"])
def test_refuses_to_write_into_unsafe_prefix(tmp_path, case):
    prefix = tmp_path / "elnox"
    peer = tmp_path / "hermes"
    _seed_hermes(peer)
    if case == "unowned":
        prefix.mkdir()
        (prefix / "sentinel").touch()
    elif case == "symlink":
        prefix.symlink_to(peer, target_is_directory=True)
    else:
        prefix.mkdir(mode=0o700)
        prefix.chmod(0o770)
    before = _snapshot(tmp_path)
    refused = _install(prefix, peer=peer)
    assert refused.returncode == 1
    assert "elnox install refused" in refused.stderr
    assert _snapshot(tmp_path) == before


@pytest.mark.parametrize(("case", "reason"), [
    ("foreign", "different product or principal"), ("principal", "different product or principal"),
    ("damaged", "does not match its receipt"), ("code-inode", "code directory identity"),
    ("runtime-inode", "changed before"), ("data-inode", "changed before"),
    ("runtime-link", "runtime"), ("bin-link", "bin"), ("pending-update", "interrupted archive update"),
])
def test_repeat_install_refuses_replaced_or_foreign_installation(tmp_path, case, reason):
    prefix = tmp_path / "elnox"
    result = _install(prefix)
    assert result.returncode == 0, result.stderr
    if case in {"foreign", "principal"}:
        path = prefix / _RECEIPT
        record = json.loads(path.read_bytes())
        record.update({"product": "hermes"} if case == "foreign" else {"principal": "uid:0"})
        path.write_text(json.dumps(record), encoding="utf-8")
    elif case == "damaged":
        (prefix / "code/SOUL.md").write_text("altered source\n", encoding="utf-8")
    elif case == "pending-update":
        (prefix / "code/.hermes-update-zip-swap").touch()
    else:
        location = {"code": "code", "runtime": "runtime", "data": ".elnox", "bin": "bin"}[case.split("-")[0]]
        original = (prefix / location).rename(tmp_path / "original")
        if case.endswith("-link"):
            (prefix / location).symlink_to(original, target_is_directory=True)
        else:
            shutil.copytree(original, prefix / location)

    before = _snapshot(tmp_path)
    refused = _install(prefix)
    assert refused.returncode == 1
    assert reason in refused.stderr
    assert _snapshot(tmp_path) == before
