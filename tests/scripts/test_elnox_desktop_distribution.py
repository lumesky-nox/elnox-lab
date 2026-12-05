"""Offline fixtures for Desktop archive, trust and publication boundaries."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, UTC
import errno
import struct
from zipfile import ZipFile

import pytest

from scripts.elnox_desktop_dist import application, asar, candidate, electron, feed, identity, inputs, layout, modules
from scripts.elnox_dist import source
from scripts.elnox_dist.runtime_archive import Member, atomic_output


def _asar(files, unpacked=()):
    header = {"files": {}}
    body = bytearray()
    for name, raw in files.items():
        *directory, filename = name.split("/")
        entry = header
        for part in directory:
            entry = entry["files"].setdefault(part, {"files": {}})
        checksum = source.digest(raw)
        proof = {"algorithm": "SHA256", "hash": checksum, "blockSize": 1024, "blocks": [checksum]}
        node = {"size": len(raw), "integrity": proof}
        if name in unpacked:
            node["unpacked"] = True
        else:
            node["offset"] = str(len(body))
            body.extend(raw)
        entry["files"][filename] = node
    index = source.canonical_json(header).rstrip(b"\n")
    padding = b"\0" * (-len(index) % 4)
    size = len(index + padding) + 8
    return struct.pack("<IIII", 4, size, size - 4, len(index)) + index + padding + body


def _elf(cpu=62):
    elf = bytearray(64)
    elf[:6] = b"\x7fELF\x02\x01"
    struct.pack_into("<H", elf, 18, cpu)
    return bytes(elf)


_NATIVE = "dist/node_modules/node-pty/build/Release/pty.node"


@pytest.fixture
def build_input():
    files = {"package.json": source.canonical_json({"name": identity.NAME, "productName": identity.IDENTITY["application_name"],
                                                     "main": application.MAIN, "version": "0.0.0-rehearsal", "private": True, "type": "module"}),
             application.MAIN: b"// main artifact fixture", application.PRELOAD: b"// preload artifact fixture",
             application.HTML: b'<script type="module" src="./assets/index-fixed.js"></script>',
             "dist/assets/index-fixed.js": b"// renderer artifact fixture", "dist/icon.png": b"asset fixture",
             "notices/source/LICENSE": b"source license fixture", "notices/source/UPSTREAM.md": b"upstream attribution fixture",
             _NATIVE: _elf()}
    build = {"schema": 1, "product": "elnox", "target": "linux-x64", "source_commit": "0" * 40, "source_tree": "1" * 40,
             "electron": inputs.ELECTRON, "build_id": "2" * 64, "pnpm_lock_sha256": "3" * 64, "desktop_package_sha256": "4" * 64,
             "platform_icon": "dist/icon.png",
             "native": {_NATIVE: {"component": "node-pty", "origin": "fixture", "sha256": source.digest(files[_NATIVE])}},
             "components": [{"name": "fixture icon", "version": "1", "origin": "fixture", "license": "MIT",
                             "notice": "notices/source/LICENSE", "files": ["dist/icon.png"]}]}
    return files, build


def _app(files, build):
    return {"app.asar": Member(_asar(files, {_NATIVE})), "desktop-build.json": Member(source.canonical_json(build)),
            **({application.UNPACKED + _NATIVE: Member(files[_NATIVE], True)} if _NATIVE in files else {})}


def test_renderer_main_preload_and_unpacked_module_are_reconstructed(build_input):
    files, build = build_input
    manifest = application.manifest(_app(files, build), {_NATIVE.removeprefix(application.NATIVE_ROOT): _elf()})
    assert manifest["main"]["sha256"] == source.digest(files[application.MAIN])
    assert manifest["preload"]["sha256"] == source.digest(files[application.PRELOAD])
    assert manifest["renderer"]["dist/assets/index-fixed.js"]["sha256"] == source.digest(files["dist/assets/index-fixed.js"])
    assert manifest["native"][_NATIVE]["architectures"] == ["linux-x64"]


@pytest.mark.parametrize(("path", "replacement", "message"), [
    (application.HTML, None, "required renderer"),
    ("dist/assets/index-fixed.js", None, "local JavaScript"),
    (application.PRELOAD, None, "required renderer"),
    ("notices/source/UPSTREAM.md", None, "upstream notice inventory"),
    ("package.json", b'{"name":"hermes"}', "rehearsal metadata"),
    (_NATIVE, _elf(183), "cross-target"),
    (_NATIVE, b"replaced module", "native binary header"),
    ("dist/other.node", _elf(), "undeclared"),
    ("dist/unknown.woff2", b"font without attribution", "asset or upstream notice"),
])
def test_corrupt_or_unapproved_application_inputs(build_input, path, replacement, message):
    files, build = build_input
    if replacement is None:
        del files[path]
    else:
        files[path] = replacement
    with pytest.raises(source.DistributionRefusal, match=message):
        application.manifest(_app(files, build))


def test_repacked_files_cannot_replace_independently_selected_bytes(build_input):
    files, build = build_input
    with pytest.raises(source.DistributionRefusal, match="independently selected"):
        application.manifest(_app(files, build), {_NATIVE.removeprefix(application.NATIVE_ROOT): b"another binding"})
    with pytest.raises(source.DistributionRefusal, match="independently approved bytes"):
        application.manifest(_app(files, build), exact_notices={"notices/source/LICENSE": "0" * 64})


def test_incomplete_trailing_or_substituted_asar_members():
    package = _asar({"packed": b"first", "external": b"second"}, {"external"})
    assert asar.inspect(package, {"external": Member(b"second")})["packed"].data == b"first"
    with pytest.raises(source.DistributionRefusal, match="unpacked"):
        asar.inspect(package, {})
    with pytest.raises(source.DistributionRefusal, match="integrity"):
        asar.inspect(package, {"external": Member(b"second"[::-1])})
    with pytest.raises(source.DistributionRefusal, match="trailing"):
        asar.inspect(package + b"altered suffix", {"external": Member(b"second")})
    with pytest.raises(source.DistributionRefusal):
        asar.inspect(package[:-3], {"external": Member(b"second")})


def test_traversal_links_and_wrong_upstream_package_refused():
    with pytest.raises(source.DistributionRefusal, match="unsafe archive member"):
        asar.inspect(_asar({"../outside": b"fixture"}), {})
    with pytest.raises(source.DistributionRefusal, match="unsafe archive member"):
        electron._links({"Electron.app/Contents/Frameworks/link": "../../outside"}, set())
    with pytest.raises(source.DistributionRefusal, match="upstream SHA-256"):
        electron.inspect(b"not the approved runtime", "linux-x64")
    with pytest.raises(source.DistributionRefusal, match="unsupported Desktop target"):
        electron.inspect(b"fixture", "win32-arm64")
    with pytest.raises(source.DistributionRefusal, match="reviewed pin"):
        modules.windows_binding(b"substituted binding archive")


def test_rehearsal_identity_stays_separate_from_hermes_and_signing():
    identity.validate(identity.IDENTITY)
    for claim in ({"application_data_namespace": "Hermes"}, {"signing_identity": "fixture signer"},
                  {"publisher": "Nous Research"}, {"update_feed": "https://github.com/NousResearch/hermes-agent"}):
        with pytest.raises(source.DistributionRefusal, match="distribution authority"):
            identity.validate({**identity.IDENTITY, **claim})


@pytest.fixture
def local_feed(tmp_path):
    entry = {"target": "linux-x64", "commit": "0" * 40, "archive_sha256": "1" * 64,
             "manifest_sha256": "2" * 64, "trust_sha256": "3" * 64}
    record = {"format": feed.FORMAT, "schema": 1, "product": "elnox", "channel": identity.IDENTITY["channel"],
              "publisher": None, "signature": {"status": "unsigned-rehearsal"}, "expires": "2026-12-06T00:00:00Z",
              "ref": "refs/heads/rehearsal", "entry": entry, "revoked": []}
    return tmp_path / "feed.json", record, datetime(2026, 12, 5, tzinfo=UTC)


@pytest.mark.parametrize(("change", "message"), [
    ({"publisher": "Hermes Publisher"}, "publisher"),
    ({"signature": {"status": "signed", "issuer": "unknown"}}, "signature"),
    ({"expires": "2026-12-04T00:00:00Z"}, "expired"),
    ({"entry": []}, "conflicting"),
    ({"revoked": ["1" * 64]}, "revoked"),
    ({"channel": "latest"}, "unapproved"),
])
def test_read_only_feed_refuses_rewritten_incompatible_or_stale_authority(local_feed, change, message):
    path, record, now = local_feed
    raw = source.canonical_json({**record, **change})
    path.write_bytes(raw)
    with pytest.raises(source.DistributionRefusal, match=message):
        feed._selection(path, source.digest(raw), "linux-x64", now)


def test_concurrent_feed_reads_are_idempotent(local_feed):
    path, record, now = local_feed
    raw = source.canonical_json(record)
    pin = source.digest(raw)
    path.write_bytes(raw)
    with ThreadPoolExecutor(max_workers=4) as pool:
        assert list(pool.map(lambda _: feed._selection(path, pin, "linux-x64", now), range(8))) == [record] * 8
    with pytest.raises(source.DistributionRefusal, match="incompatible"):
        feed._selection(path, pin, "win32-x64", now)
    assert path.read_bytes() == raw


def test_missing_production_input_refuses_before_creating_candidate(tmp_path):
    output = tmp_path / "candidate.zip"
    with pytest.raises(source.DistributionRefusal, match="missing required independently pinned renderer"):
        candidate.prepare({}, "fixture", tmp_path, tmp_path, tmp_path, output, None, None, None, False)
    assert not output.exists()


def test_interrupted_write_and_existing_output_are_atomic(tmp_path):
    output = tmp_path / "publication" / "artifact.zip"
    output.parent.mkdir()
    with pytest.raises(OSError, match="full"):
        with atomic_output(output) as staged:
            staged.write(b"partial")
            raise OSError(errno.ENOSPC, "disk full")
    assert not list(output.parent.iterdir())
    output.write_bytes(b"existing")
    with pytest.raises(source.DistributionRefusal, match="unused output"):
        with atomic_output(output):
            raise AssertionError("existing bytes must remain untouched")
    assert output.read_bytes() == b"existing"


def test_portable_metadata_keeps_development_identity_and_carries_no_feed():
    import plistlib

    plist = plistlib.dumps({"CFBundleIdentifier": "com.github.Electron", "SUFeedURL": "https://upstream.invalid"})
    mac = layout._platform_metadata("darwin-arm64", b"icon fixture", plist)
    selected = plistlib.loads(mac["Contents/Info.plist"])
    assert selected["CFBundleIdentifier"] == identity.IDENTITY["macos_bundle_id"]
    assert selected["CFBundleExecutable"] == identity.NAME
    assert "SUFeedURL" not in selected
    linux = layout._platform_metadata("linux-x64", b"icon fixture", None)
    assert b"Exec=elnox-desktop-rehearsal\n" in linux[identity.IDENTITY["linux_desktop_file"]]
    windows = layout._platform_metadata("win32-x64", b"icon fixture", None)
    assert b'"publisher":null' in windows["elnox-portable-identity.json"]


def test_portable_layout_verifies_contents_and_refuses_changed_bytes(tmp_path):
    package = tmp_path / "portable.zip"
    path = identity.NAME + "/asset.txt"
    value = b"static content"
    manifest = {"schema": 1, "format": layout.FORMAT, "target": "linux-x64", "product": "elnox",
                "activation": "unavailable", "signing": "unsigned", "identity": identity.IDENTITY,
                "candidate_manifest_sha256": "1" * 64, "candidate_archive_sha256": "2" * 64,
                "files": {path: {"sha256": source.digest(value), "size": len(value), "mode": 0o100644}}}
    raw = source.canonical_json(manifest)
    pin = source.digest(raw)
    for contents in (value, value[::-1]):
        with ZipFile(package, "w") as archive:
            archive.writestr(layout._info(path, 0o100644), contents)
            archive.writestr(layout._info(layout.MANIFEST, 0o100644), raw)
        if contents == value:
            assert layout.verify(package, pin)["activation"] == "unavailable"
        else:
            with pytest.raises(source.DistributionRefusal, match="bytes or permissions changed"):
                layout.verify(package, pin)
