"""Offline contract and refusal tests. Synthetic images are never executed."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, UTC
import errno
import json
from pathlib import Path
import stat
import struct
from zipfile import BadZipFile, ZipFile

import pytest

from scripts.elnox_dist import native_binary, runtime, runtime_candidate, runtime_feed, runtime_inputs, source
from scripts.elnox_dist import runtime_archive as archive
from tests.scripts.test_elnox_source_package import commit, git, make_repository, package_for


ROOT = Path(__file__).resolve().parents[2]
TARGET = "linux-x64"
REF = "refs/heads/main"
TOOLCHAIN = {"python": "3.14.9", "zlib": "1.3.1"}
NOW = datetime(2026, 12, 5, tzinfo=UTC)


def _image(machine=62):
    raw = bytearray(64)
    raw[:6] = b"\x7fELF\x02\x01"
    struct.pack_into("<H", raw, 18, machine)
    return archive.Member(bytes(raw), True)


@pytest.fixture
def prepared(tmp_path):
    repository = make_repository(tmp_path)
    locks = {name: (ROOT / name).read_bytes() for name in runtime_inputs.LOCKS}
    for name, raw in locks.items():
        path = repository / name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(raw)
    revision = commit(repository)
    path, pin = package_for(repository, revision)
    provenance = runtime.source_identity(repository, revision, path.read_bytes(), pin)
    package = source.verify(path, pin)
    data = {
        "python/bin/python3.14": _image(),
        "python/lib/python3.14/LICENSE.txt": archive.Member(b"Python Software Foundation test notice"),
        "python/lib/python3.14/encodings/__init__.py": archive.Member(b"# fixture"),
        "python/lib/python3.14/sqlite3/__init__.py": archive.Member(b"# fixture"),
    }
    data.update({runtime.LOCK_PREFIX + name: archive.Member(raw) for name, raw in locks.items()})
    data.update({f"notices/source/{name}": archive.Member(package.files[name]) for name in source.NOTICES})
    origins = {}
    for locked in runtime_inputs.select(locks, TARGET)[1]:
        name = locked.name
        dist_info = f"dependencies/{name}/dist.dist-info"
        data[f"{dist_info}/METADATA"] = archive.Member(f"Name: {name}\nVersion: {locked.version}\n".encode())
        data[f"{dist_info}/LICENSE.txt"] = archive.Member(b"Synthetic license evidence")
        module = runtime_inputs.IMPORTS[name]
        origin = f"dependencies/{name}/{module.replace('.', '/')}.py"
        data[origin] = archive.Member(b"# fixture")
        origins[module] = origin
    runtime_path = repository.parent / "runtime.zip"
    manifest = runtime._manifest(provenance, TARGET, data, TOOLCHAIN)
    runtime_pin = archive.write_package(runtime_path, manifest, data)
    report = {"schema": 1, "product": "elnox", "target": TARGET, "result": "passed", "activation": "unavailable",
              "runtime_manifest_sha256": runtime_pin,
              "native_dependencies": {"python/bin/python3.14": {"fixture": []}},
              "observed": {"python": "3.14.9", "origins": origins, "sqlite_version": "3.53.1",
                           "sqlite_source_id": "synthetic-observation", "sqlite_origin": "built-in",
                           "openssl_version": "synthetic-observation"}}
    evidence = repository.parent / "evidence.json"
    evidence.write_bytes(source.canonical_json(report))
    candidate_path = repository.parent / "candidate.zip"
    candidate_pin = runtime_candidate.prepare(path, runtime_path, runtime_pin, evidence, candidate_path)
    return repository, package, manifest, data, candidate_path, candidate_pin


def test_pinned_git_inputs_and_reproducible_assembly(prepared, tmp_path):
    repo, package, manifest, data, _, _ = prepared
    one, two = tmp_path / "one.zip", tmp_path / "two.zip"
    pin = archive.write_package(one, manifest, data)
    assert archive.write_package(two, manifest, dict(reversed(list(data.items())))) == pin
    assert one.read_bytes() == two.read_bytes()
    assert runtime.verify(one, pin).manifest["sqlite"]["trusted_artifact_sha256"] is None
    original = runtime_inputs.commit_locks(repo, package.commit)
    (repo / "uv.lock").write_bytes(b"Uncommitted content")
    assert runtime_inputs.commit_locks(repo, package.commit) == original


@pytest.mark.parametrize(("name", "replacement", "message"), [
    ("python/bin/python3.14", _image(183), "cross-architecture"),
    ("python/foreign-library.so", _image(), "unexpected"),
    ("dependencies/httpx/injected.pth", archive.Member(b"ordinary text"), "undeclared payload"),
    ("python/lib/python3.14/LICENSE.txt", None, "notice"),
    ("python/lib/python3.14/LICENSE.txt", archive.Member(b"Different notice"), "license record"),
    ("notices/source/docs/internal/UPSTREAM.md", None, "notice paths"),
    ("dependencies/httpx/dist.dist-info/METADATA", archive.Member(b"Name: httpx\nVersion: 0.0.0\n"), "METADATA"),
])
def test_unexpected_components_and_notice_changes_are_refused(prepared, name, replacement, message):
    _, _, manifest, files, _, _ = prepared
    if replacement is None:
        del files[name]
    else:
        files[name] = replacement
    with pytest.raises(source.DistributionRefusal, match=message):
        runtime._manifest(manifest["source"], TARGET, files, TOOLCHAIN)


def test_missing_changed_or_extra_locked_input_is_refused(tmp_path):
    tmp_path = tmp_path / "inputs"
    tmp_path.mkdir()
    item = runtime_inputs.Artifact("cpython", "3.14.9", "cpython.tar.gz", "fixture", "1" * 64)
    with pytest.raises(source.DistributionRefusal, match="exact locked"):
        runtime_inputs.read_inputs(tmp_path, (item,))
    (tmp_path / item.filename).write_bytes(b"incomplete download")
    with pytest.raises(source.DistributionRefusal, match="SHA-256 mismatch"):
        runtime_inputs.read_inputs(tmp_path, (item,))
    (tmp_path / "extra.dll").touch()
    with pytest.raises(source.DistributionRefusal, match="exact locked"):
        runtime_inputs.read_inputs(tmp_path, (item,))


@pytest.mark.parametrize("names", [["../outside"], ["p/a", "p/A"], ["p", "p/a"], ["dir\\wrong"], ["dir/con.txt"]])
def test_archive_member_boundaries(names):
    with pytest.raises(source.DistributionRefusal):
        archive.check_names(names)


def test_interrupted_publication_cleans_up_on_orderly_failure(tmp_path, monkeypatch):
    tmp_path = tmp_path / "publication"
    tmp_path.mkdir()
    destination = tmp_path / "candidate.zip"

    def full(*_args):
        raise OSError(errno.ENOSPC, "fixture capacity limit")

    monkeypatch.setattr(archive.os, "link", full)
    with pytest.raises(OSError, match="capacity limit"):
        with archive.atomic_output(destination) as output:
            output.write(b"incomplete")
    assert not list(tmp_path.iterdir())
    interrupted = tmp_path / ".elnox-incomplete-preserved"
    interrupted.write_bytes(b"partial ZIP")
    with pytest.raises(BadZipFile):
        archive.open_package(archive.checked_file(interrupted), "0" * 64)
    assert interrupted.read_bytes() == b"partial ZIP"


def test_reordered_archive_is_rejected_before_materialization(prepared, tmp_path):
    _, _, manifest, files, _, _ = prepared
    original, reordered = tmp_path / "original.zip", tmp_path / "reordered.zip"
    pin = archive.write_package(original, manifest, files)
    with ZipFile(original) as pinned, ZipFile(reordered, "w") as changed:
        entries = pinned.infolist()
        for item in [entries[0], *reversed(entries[1:])]:
            changed.writestr(item, pinned.read(item))
    with pytest.raises(source.DistributionRefusal, match="noncanonical"):
        runtime.verify(reordered, pin)


def test_concurrent_build_publishes_one_complete_archive(tmp_path):
    tmp_path = tmp_path / "publication"
    tmp_path.mkdir()
    path = tmp_path / "selected.zip"
    member = archive.Member(b"fixture")
    files = {"fixture": member}
    manifest = {"files": {"fixture": member.record()}}

    def build():
        try:
            return archive.write_package(path, manifest, files)
        except (FileExistsError, source.DistributionRefusal):
            return None

    with ThreadPoolExecutor(max_workers=2) as workers:
        results = list(workers.map(lambda _: build(), range(2)))
    digest, = [pin for pin in results if pin]
    assert archive.open_package(archive.checked_file(path), digest)[1] == files
    assert list(tmp_path.iterdir()) == [path]


@pytest.mark.parametrize(("change", "message"), [
    ("expired", "expired"), ("revoked", "revoked"), ("architecture", "different architecture"),
    ("corrupt", "archive digest"), ("conflict", "conflicting"), ("wrong-ref", "approved target or ref"),
])
def test_local_feed_refusals_keep_candidate_and_repo_unchanged(prepared, tmp_path, change, message):
    repo, package, _, _, artifact, pin = prepared
    feed = tmp_path / "feed"
    trust = tmp_path / "trust.json"
    trust_pin = runtime_feed.fixture(artifact, pin, REF, "2027-01-01T00:00:00Z", feed, trust)
    config = json.loads(trust.read_bytes())
    index_path = feed / runtime_feed.INDEX
    index = json.loads(index_path.read_bytes())
    approved = feed / runtime_feed.ARTIFACT
    changes = {
        "expired": lambda: index.update(expires="2020-01-01T00:00:00Z"),
        "revoked": lambda: config.update(revoked=[config["candidate_sha256"]]),
        "architecture": lambda: config.update(target="win32-x64"),
        "corrupt": lambda: approved.write_bytes(b"altered candidate"),
        "conflict": lambda: index["candidates"].append(index["candidates"][0]),
        "wrong-ref": lambda: config.update(ref="refs/heads/elsewhere"),
    }
    changes[change]()
    index_path.write_bytes(source.canonical_json(index))
    config["index_sha256"] = source.digest(index_path.read_bytes())
    trust.write_bytes(source.canonical_json(config))
    trust_pin = source.digest(trust.read_bytes())
    before = approved.read_bytes()
    with pytest.raises(source.DistributionRefusal, match=message):
        runtime_feed.plan(feed, trust, trust_pin, repo, package, target=TARGET, now=NOW)
    assert approved.read_bytes() == before
    assert git(repo, "status", "--porcelain") == ""


def test_local_feed_is_repeatable_and_runtime_cannot_activate(prepared, tmp_path):
    repo, package, _, _, artifact, pin = prepared
    feed = tmp_path / "feed"
    trust = tmp_path / "trust.json"
    trust_pin = runtime_feed.fixture(artifact, pin, REF, "2027-01-01T00:00:00Z", feed, trust)

    def plan():
        return runtime_feed.plan(feed, trust, trust_pin, repo, package, target=TARGET, now=NOW)

    with ThreadPoolExecutor(max_workers=2) as workers:
        first = workers.submit(plan)
        second = workers.submit(plan)
        assert first.result() == second.result()
        assert first.result()["candidate_verified"]
        assert first.result()["activation"] == "unavailable"
        assert not first.result()["upgrade_available"]
    assert native_binary.inspect(_image().data).target == TARGET


def test_cyclonedx_export_preserves_license_evidence_and_diagnostic_sqlite(prepared):
    _, _, _, _, artifact, pin = prepared
    selected = runtime_candidate.verify_bytes(archive.checked_file(artifact), pin)
    sbom = runtime_candidate.sbom(selected)
    assert sbom["bomFormat"] == "CycloneDX"
    assert len(sbom["components"]) == len(runtime_inputs.IMPORTS) + 3
    sqlite = next(item for item in sbom["components"] if item["name"] == "sqlite")
    assert sqlite["properties"] == [{"name": "elnox:verification-scope", "value": "stock-diagnostic"}]
    assert all("notice-sha256" in item["name"] for item in sbom["metadata"]["component"]["properties"])


def test_runtime_cannot_claim_trusted_sqlite_with_an_independent_manifest_pin(prepared, tmp_path):
    _, _, manifest, files, _, _ = prepared
    manifest["sqlite"]["trusted_artifact_sha256"] = "1" * 64
    manifest["sqlite"]["status"] = "trusted"
    path = tmp_path / "claimed-authority.zip"
    pin = archive.write_package(path, manifest, files)
    with pytest.raises(source.DistributionRefusal, match="approved diagnostic contract"):
        runtime.verify(path, pin)


def test_archive_symlink_metadata_is_not_materialized(prepared, tmp_path):
    _, _, manifest, files, _, _ = prepared
    original, altered = tmp_path / "original.zip", tmp_path / "altered.zip"
    pin = archive.write_package(original, manifest, files)
    with ZipFile(original) as pinned, ZipFile(altered, "w") as new:
        for item in pinned.infolist():
            contents = pinned.read(item)
            if item.filename == "python/bin/python3.14":
                item.external_attr = (stat.S_IFLNK | 0o777) << 16
            new.writestr(item, contents)
    with pytest.raises(source.DistributionRefusal, match="invalid runtime package entry"):
        runtime.verify(altered, pin)


def test_native_candidate_rejects_evidence_from_a_different_runtime(prepared, tmp_path):
    repo, _, _, _, candidate_path, pin = prepared
    valid = runtime_candidate.verify_bytes(archive.checked_file(candidate_path), pin)
    evidence = dict(valid.evidence, runtime_manifest_sha256="4" * 64)
    report = tmp_path / "different-runtime-evidence.json"
    report.write_bytes(source.canonical_json(evidence))
    with pytest.raises(source.DistributionRefusal, match="refers to different bytes"):
        runtime_candidate.prepare(repo.parent / "elnox.zip", repo.parent / "runtime.zip",
                                  valid.manifest["runtime_manifest_sha256"], report, tmp_path / "refused.zip")
