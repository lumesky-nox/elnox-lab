"""Check compiled assets and notices against externally pinned review evidence."""

import base64

import pytest

from scripts.elnox_desktop_dist import application, asset_review, candidate
from scripts.elnox_dist import source
from scripts.elnox_dist.runtime_archive import write_package
from tests.scripts.test_elnox_desktop_distribution import build_input as build_input  # noqa: PLC0414 -- register the shared pytest fixture
from tests.scripts.test_elnox_desktop_distribution import _app, _elf


IMAGE = "dist/icon.png"
FONT = "dist/assets/rehearsal.woff2"
CSS = "dist/assets/rehearsal.css"
NOTICE = "notices/assets/fixture.txt"
INLINE = CSS + "#asset-data-uri-1"


@pytest.fixture
def inputs(build_input):
    files, build = build_input
    files[FONT] = b"synthetic font"
    files[CSS] = b'p{background:url("data:image/png;base64,' + base64.b64encode(b"inline image") + b'")}'
    files[NOTICE] = b"exact approved fixture notice"
    build["components"] = [{"name": "Fixture", "version": "1", "origin": "locked fixture origin", "license": "MIT",
                            "notice": NOTICE, "files": [IMAGE, FONT, CSS]}]
    component = {key: build["components"][0][key] for key in ("name", "version", "origin", "license")}
    record = {key: build[key] for key in ("source_commit", "source_tree", "target", "platform_icon")}

    def entry(raw):
        return {"sha256": source.digest(raw), "component": dict(component), "author": "Fixture author",
                "notices": {NOTICE: source.digest(files[NOTICE])}, "evidence": ["independent fixture source"],
                "redistribution": "supported", "release": "eligible-after-owner-approval"}

    record.update(format=asset_review.FORMAT, schema=1, product="elnox", status="evidence-complete",
                  files={path: entry(files[path]) for path in (IMAGE, FONT, CSS)},
                  embedded_assets={INLINE: entry(b"inline image")})
    return files, build, record


def test_complete_inventory_verifies_without_changing_v1_manifest(inputs):
    files, build, record = inputs
    raw = source.canonical_json(record)
    reviewed = asset_review.read(raw, source.digest(raw))
    members = _app(files, build)
    qualified = application.manifest(members, reviewed_assets=reviewed)
    assert qualified == application.manifest(members)
    assert qualified["contents"][FONT]["sha256"] == reviewed["files"][FONT]["sha256"]


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ("missing-font-notice", "notice pins"),
        ("missing-image-provenance", "incomplete component provenance"),
        ("unknown-license", "incomplete component provenance"),
        ("incorrect-license-file", "notice differs"),
        ("modified-asset", "verified source bytes"),
        ("omitted-asset", "reviewed file inventory"),
        ("bundled-binary", "undeclared"),
        ("changed-icon", "platform icon"),
        ("nonexistent-file", "outside the verified application"),
        ("replaced-notice", "notice differs"),
        ("inconsistent-version", "component or version"),
        ("missing-inline-asset", "CSS inline assets"),
        ("unresolved-artwork", "unresolved redistribution"),
    ],
)
def test_independent_review_refuses_changed_or_incomplete_inputs(inputs, change, message):
    files, build, record = inputs
    mutations = {
        "missing-font-notice": lambda: record["files"][FONT].update(notices={}),
        "missing-image-provenance": lambda: record["files"][IMAGE].update(evidence=[]),
        "unknown-license": lambda: record["files"][FONT]["component"].update(license="NOASSERTION"),
        "incorrect-license-file": lambda: record["files"][FONT]["notices"].update({NOTICE: "0" * 64}),
        "modified-asset": lambda: files.update({FONT: b"changed font"}),
        "omitted-asset": lambda: record["files"].pop(FONT),
        "bundled-binary": lambda: files.update({"dist/assets/unlisted.node": _elf()}),
        "changed-icon": lambda: record.update(platform_icon="dist/unselected.png"),
        "nonexistent-file": lambda: build["components"][0]["files"].append("dist/absent.png"),
        "replaced-notice": lambda: files.update({NOTICE: b"different publisher notice"}),
        "inconsistent-version": lambda: build["components"][0].update(version="2"),
        "missing-inline-asset": lambda: record["embedded_assets"].clear(),
        "unresolved-artwork": lambda: record["files"][IMAGE].update(redistribution="unresolved"),
    }
    mutations[change]()
    with pytest.raises(source.DistributionRefusal, match=message):
        application.manifest(_app(files, build), reviewed_assets=record)


def test_asset_review_cannot_authorize_itself_with_a_new_embedded_hash(inputs):
    _, _, record = inputs
    pin = source.digest(source.canonical_json(record))
    record["files"][IMAGE]["sha256"] = "0" * 64
    with pytest.raises(source.DistributionRefusal, match="independent pin"):
        asset_review.read(source.canonical_json(record), pin)


def test_new_complete_assembly_requires_a_pin_separate_from_the_build(tmp_path):
    with pytest.raises(source.DistributionRefusal, match="independently pinned asset review"):
        candidate.prepare({}, "1" * 64, tmp_path, tmp_path, tmp_path, tmp_path / "candidate.zip",
                          tmp_path / "app.zip", None, None, False)


def test_application_candidate_reads_review_bytes_from_independently_pinned_member(tmp_path, inputs):
    files, build, record = inputs
    members = _app(files, build)
    path = tmp_path / "app.zip"
    app_pin = write_package(path, application.manifest(members), members)
    review = source.canonical_json(record)
    trust = {key: build[key] for key in ("source_commit", "source_tree", "target", "pnpm_lock_sha256", "desktop_package_sha256")}
    trust.update(desktop_build_manifest_sha256=app_pin, asset_review_sha256=source.digest(review), linux_pty_build_sha256=None)
    package = source.SourcePackage(build["source_commit"], "0" * 64,
                                   {"LICENSE": files["notices/source/LICENSE"],
                                    "docs/internal/UPSTREAM.md": files["notices/source/UPSTREAM.md"]})
    data = {"desktop-build.zip": path.read_bytes(), "asset-review.json": review}
    pty = {"node-pty/build/Release/pty.node": _elf()}
    assert candidate._app(data, trust, pty, {"packages": {}}, package)["provenance"] == build

    data["asset-review.json"] = source.canonical_json({**record, "status": "blocked"})
    with pytest.raises(source.DistributionRefusal, match="independent pin"):
        candidate._app(data, trust, pty, {"packages": {}}, package)
    trust["asset_review_sha256"] = source.digest(data["asset-review.json"])
    with pytest.raises(source.DistributionRefusal, match="unresolved redistribution"):
        candidate._app(data, trust, pty, {"packages": {}}, package)
