"""The engine payload is pinned source and data, with disposable staging only."""

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import json
from pathlib import Path
import platform
import sys
from threading import Event
from zipfile import ZipFile

import pytest

from scripts.elnox_dist import engine_payload as engine, engine_stamp, runtime_archive as archive, source
from tests.scripts.test_elnox_source_package import ROOT, commit, git, make_repository


@pytest.fixture
def packaged(tmp_path, monkeypatch):
    repo = make_repository(tmp_path)
    for name in engine.REQUIRED - {engine.STAMP} | {
        "uv.lock", "plugin-catalog/accent-picker.yaml", "hermes_cli/plugins_loader.py",
    }:
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((ROOT / name).read_bytes())
    revision = commit(repo)
    monkeypatch.setattr(engine_stamp, "IMPORT", revision)
    package = tmp_path / "engine.zip"
    pin = engine.build(repo, revision, package)
    return repo, revision, package, pin


def test_exact_git_bytes_reproduce_and_new_revision_gets_new_stamp(packaged):
    repo, revision, package, pin = packaged
    (repo / "plugin-catalog/removed.yaml").write_bytes(b"removed: []\n")
    (repo / ".env").write_text("synthetic private sentinel", encoding="utf-8")
    second = package.with_name("second.zip")
    assert engine.build(repo, revision, second) == pin
    assert package.read_bytes() == second.read_bytes()
    old_manifest, old_files = engine.verify(second, pin, revision, repo=repo)
    assert ".env" not in old_files
    assert old_files["plugin-catalog/removed.yaml"].data != b"removed: []\n"

    (repo / ".env").unlink()
    next_revision = commit(repo)
    next_archive = package.with_name("next.zip")
    next_pin = engine.build(repo, next_revision, next_archive)
    next_manifest, next_files = engine.verify(next_archive, next_pin, next_revision, repo=repo)
    assert old_manifest["stamp"] != next_manifest["stamp"]
    assert old_manifest["source"]["tree"] != next_manifest["source"]["tree"]
    assert next_manifest["engineVersion"] == old_manifest["engineVersion"] == "0.23.6"
    assert json.loads(next_files[engine.STAMP].data)["updateMechanism"] == "external"
    with pytest.raises(source.DistributionRefusal, match="independent"):
        engine.verify(next_archive, pin, next_revision)
    with pytest.raises(source.DistributionRefusal, match="source or commit"):
        engine.verify(next_archive, next_pin, revision)


@pytest.mark.parametrize("name", [
    "hermes_cli/plugins_loader.py", "plugin-catalog/removed.yaml", "plugins/security-guidance/NOTICE",
])
def test_required_application_file_cannot_be_omitted_with_fresh_pin(packaged, name):
    _, revision, package, pin = packaged
    manifest, members = engine.verify(package, pin, revision)
    del manifest["files"][name]
    del members[name]
    malformed = package.with_name("missing.zip")
    malformed_pin = archive.write_package(malformed, manifest, members)
    with pytest.raises(source.DistributionRefusal, match=name):
        engine.verify(malformed, malformed_pin, revision)


@pytest.mark.parametrize(("name", "data", "executable", "reason"), [
    (engine.STAMP, b'{"product":"hermes"}', False, "engine stamp"),
    ("hermes_cli/main.py", b"\x7fELF\x00", False, "binary"),
    ("plugin-catalog/removed.yaml", b"removed: []\n", True, "undeclared executable"),
    ("hermes_cli/undocumented.so", b"\x7fELF\x00", False, "binary"),
    ("pyproject.toml", b"[project]\ndependencies = ['unreviewed @ https://example.invalid/wheel']\n", False,
     "dependency declaration"),
])
def test_semantic_refusals_even_with_valid_archive_inventory(packaged, name, data, executable, reason):
    _, revision, package, pin = packaged
    manifest, members = engine.verify(package, pin, revision)
    members[name] = archive.Member(data, executable)
    manifest["files"][name] = members[name].record()
    malformed = package.with_name("malformed.zip")
    malformed_pin = archive.write_package(malformed, manifest, members)
    with pytest.raises(source.DistributionRefusal, match=reason):
        engine.verify(malformed, malformed_pin, revision)


@pytest.mark.parametrize("name", ["plugin-catalog/removed.yaml", "plugins/plugin_storage.py", "plugin-catalog/accent-picker.yaml"])
def test_pins_bind_catalog_blocklist_and_sdk_and_git_review_detects_omissions(packaged, name):
    repo, revision, package, pin = packaged
    manifest, members = engine.verify(package, pin, revision)
    if name.endswith("accent-picker.yaml"):
        del members[name]
        del manifest["files"][name]
    else:
        members[name] = archive.Member(members[name].data + b"\n# changed\n")
        manifest["files"][name] = members[name].record()
    modified = package.with_name("modified.zip")
    new_pin = archive.write_package(modified, manifest, members)
    with pytest.raises(source.DistributionRefusal, match="independent"):
        engine.verify(modified, pin, revision)
    with pytest.raises(source.DistributionRefusal, match="Git tree"):
        engine.verify(modified, new_pin, revision, repo=repo)


@pytest.mark.parametrize("case", ["corrupt", "traversal", "duplicate", "manifest mode", "changed manifest"])
def test_archive_rejects_corruption_and_noncanonical_entries(packaged, case):
    _, revision, package, pin = packaged
    modified = package.with_name("modified.zip")
    if case == "corrupt":
        with ZipFile(package) as original:
            entry = original.getinfo("LICENSE")
        data = bytearray(package.read_bytes())
        for prefixed in (b"MZ" + data, data + b"unexpected trailer"):
            modified.write_bytes(prefixed)
            with pytest.raises(source.DistributionRefusal, match="outside the canonical archive"):
                engine.verify(modified, pin, revision)
        data[entry.header_offset + 30 + len(entry.filename) + entry.compress_size // 2] ^= 1
        modified.write_bytes(data)
    else:
        with ZipFile(package) as original, ZipFile(modified, "w") as changed:
            for entry in original.infolist():
                contents = original.read(entry)
                if case == "manifest mode" and entry.filename == source.MANIFEST:
                    entry.external_attr |= 0o100 << 16
                if case == "changed manifest" and entry.filename == source.MANIFEST:
                    contents += b" "
                changed.writestr(entry, contents)
            if case == "duplicate":
                with pytest.warns(UserWarning, match="Duplicate name"):
                    changed.writestr("uv.lock", b"not the lock")
            if case == "traversal":
                changed.writestr("../outside", b"not inside the stage")
    with pytest.raises(source.DistributionRefusal):
        engine.verify(modified, pin, revision)


def test_builder_refuses_wrong_repository_short_sha_and_tracked_symlink(packaged):
    repo, revision, package, _ = packaged
    with pytest.raises(source.DistributionRefusal, match="full Git commit"):
        engine.build(repo, revision[:12], package.with_name("short.zip"))
    git(repo, "remote", "set-url", "origin", "https://example.invalid/foreign.git")
    with pytest.raises(source.DistributionRefusal, match="explicit elnox lab"):
        engine.build(repo, revision, package.with_name("foreign.zip"))
    git(repo, "remote", "set-url", "origin", source.REPOSITORY)
    (repo / "hermes_cli/symlink.py").symlink_to(Path("main.py"))
    with pytest.raises(source.DistributionRefusal, match="regular Git blob"):
        engine.build(repo, commit(repo), package.with_name("symlink.zip"))


def test_wrong_manifest_target_and_host_architecture(packaged, monkeypatch):
    _, revision, package, pin = packaged
    manifest, members = engine.verify(package, pin, revision)
    foreign = deepcopy(manifest)
    foreign["runtime"]["target"] = "linux-arm64"
    wrong = package.with_name("wrong-target.zip")
    wrong_pin = archive.write_package(wrong, foreign, members)
    with pytest.raises(source.DistributionRefusal, match="metadata"):
        engine.verify(wrong, wrong_pin, revision)
    monkeypatch.setattr(platform, "machine", lambda: "aarch64")
    with pytest.raises(source.DistributionRefusal, match="Linux x64"):
        engine.stage(package, pin, revision, package.with_name("stage"))


@pytest.mark.skipif(sys.platform != "linux" or platform.machine() != "x86_64", reason="Linux x64 staging only")
def test_stage_refuses_foreign_root_and_recovers_from_interruption(packaged, monkeypatch):
    _, revision, package, pin = packaged
    parent = package.with_name("private")
    parent.mkdir(mode=0o700)
    peer = parent / ".hermes"
    peer.mkdir(mode=0o700)
    sentinel = peer / "config.yaml"
    sentinel.write_bytes(b"stock sentinel\n")
    with pytest.raises(ValueError, match="reserved Hermes"):
        engine.stage(package, pin, revision, peer / "payload")
    assert list(peer.iterdir()) == [sentinel]
    assert sentinel.read_bytes() == b"stock sentinel\n"

    materialize = archive.materialize
    destination = parent / "stage"

    def interrupted(members, scratch):
        (scratch / "partial").write_bytes(b"partial")
        raise OSError("interrupted")

    monkeypatch.setattr(archive, "materialize", interrupted)
    with pytest.raises(OSError, match="interrupted"):
        engine.stage(package, pin, revision, destination)
    assert list(parent.iterdir()) == [peer]
    monkeypatch.setattr(archive, "materialize", materialize)
    engine.stage(package, pin, revision, destination)
    assert source.digest((destination / source.MANIFEST).read_bytes()) == pin
    assert not (destination / "partial").exists()


@pytest.mark.skipif(sys.platform != "linux" or platform.machine() != "x86_64", reason="Linux x64 staging only")
def test_concurrent_stage_publishes_one_complete_copy(packaged, monkeypatch):
    _, revision, package, pin = packaged
    parent = package.with_name("private")
    parent.mkdir(mode=0o700)
    destination = parent / "stage"
    ready, release = Event(), Event()
    materialize = archive.materialize

    def pause(members, scratch):
        ready.set()
        assert release.wait(10)
        materialize(members, scratch)

    monkeypatch.setattr(archive, "materialize", pause)
    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(engine.stage, package, pin, revision, destination)
        try:
            assert ready.wait(10)
            assert not destination.exists()
            with pytest.raises(BlockingIOError):
                pool.submit(engine.stage, package, pin, revision, destination).result(10)
        finally:
            release.set()
        first.result(10)
    assert list(parent.iterdir()) == [destination]
    assert source.digest((destination / source.MANIFEST).read_bytes()) == pin
