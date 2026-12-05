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
DEPENDENCY_NOTICE = "notices/assets/dependency.txt"


@pytest.fixture
def inputs(build_input):
    files, build = build_input
    files[FONT] = b"synthetic font"
    files[CSS] = (b'/* url("ignored.png") */ .quoted\\"{display:block} @font-face{src:url("data:font/woff2;base64,'
                  + base64.b64encode(b"inline font") + b'")}i{mask:url(../icon.png?v=1)}')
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
                  embedded_assets={INLINE: entry(b"inline font")})
    files[DEPENDENCY_NOTICE] = b"exact fixture dependency notice"
    dependency = {"name": "Dependency", "version": "2", "origin": "locked dependency origin", "license": "MIT"}
    build["components"].append({**dependency, "notice": DEPENDENCY_NOTICE, "files": [CSS]})
    record["files"][CSS]["stylesheet"] = {
        "status": "complete", "unresolved": [], "references": {IMAGE: source.digest(files[IMAGE])},
        "contributors": [
            {"component": dict(component), "sources": {"src/app.css": source.digest(b"source stylesheet")},
             "notices": {NOTICE: source.digest(files[NOTICE])}},
            {"component": dependency, "sources": {"pkg/dist/base.css": source.digest(b"dependency stylesheet")},
             "notices": {DEPENDENCY_NOTICE: source.digest(files[DEPENDENCY_NOTICE])}},
        ],
    }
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


@pytest.mark.parametrize(("change", "message"), [
    ("notice-missing", "notice pins"),
    ("dependency-version", "component or version"),
    ("css-bytes", "verified source bytes"),
    ("reference", "references differ"),
    ("external-reference", "unexpected CSS asset reference"),
    ("inline-font", "verified source bytes"),
    ("missing-attribution", "incomplete component provenance"),
    ("omitted-contributor", "missing component attribution"),
    ("notice-bytes", "notice differs"),
    ("new-css", "reviewed file inventory"),
    ("ambiguous-source", "ambiguous or incomplete"),
    ("unresolved-source", "source attribution is incomplete"),
])
def test_stylesheet_review_refuses_invalid_attribution(inputs, change, message):
    files, build, record = inputs
    css = record["files"][CSS]
    attribution = css["stylesheet"]
    dependency = attribution["contributors"][1]
    mutations = {
        "notice-missing": lambda: dependency["notices"].clear(),
        "dependency-version": lambda: build["components"][1].update(version="3"),
        "css-bytes": lambda: files.update({CSS: files[CSS] + b" p{color:red}"}),
        "reference": lambda: files.update({CSS: files[CSS].replace(b"../icon.png?v=1", b"rehearsal.woff2")}),
        "external-reference": lambda: files.update({CSS: files[CSS].replace(b"../icon.png?v=1", b"//assets.test/x.png")}),
        "inline-font": lambda: files.update({CSS: files[CSS].replace(base64.b64encode(b"inline font"),
                                                                    base64.b64encode(b"different font"))}),
        "missing-attribution": lambda: dependency.pop("component"),
        "omitted-contributor": lambda: attribution["contributors"].pop(),
        "notice-bytes": lambda: files.update({DEPENDENCY_NOTICE: b"wrong license text"}),
        "new-css": lambda: files.update({"dist/assets/additional.css": b"a{color:red}"}),
        "ambiguous-source": lambda: dependency["sources"].update(attribution["contributors"][0]["sources"]),
        "unresolved-source": lambda: attribution["unresolved"].append("ambiguous archived source"),
    }
    mutations[change]()
    if change in {"reference", "external-reference", "inline-font"}:
        css["sha256"] = source.digest(files[CSS])
    with pytest.raises(source.DistributionRefusal, match=message):
        application.manifest(_app(files, build), reviewed_assets=record)


def test_replacement_requires_fresh_application_and_review_pins(inputs, tmp_path):
    files, build, record = inputs
    original_review = source.digest(source.canonical_json(record))
    original_package = tmp_path / "original.zip"
    original = _app(files, build)
    original_pin = write_package(original_package, application.manifest(original), original)

    files[IMAGE] = b"synthetic replacement artwork"
    replacement_package = tmp_path / "replacement.zip"
    replacement = _app(files, build)
    replacement_pin = write_package(replacement_package, application.manifest(replacement), replacement)
    assert original_pin != replacement_pin
    with pytest.raises(source.DistributionRefusal, match="pin"):
        application.open_build(replacement_package.read_bytes(), original_pin)
    with pytest.raises(source.DistributionRefusal, match="verified source bytes"):
        application.manifest(replacement, reviewed_assets=record)

    record["files"][IMAGE]["sha256"] = source.digest(files[IMAGE])
    record["files"][CSS]["stylesheet"]["references"][IMAGE] = source.digest(files[IMAGE])
    reviewed_bytes = source.canonical_json(record)
    with pytest.raises(source.DistributionRefusal, match="independent pin"):
        asset_review.read(reviewed_bytes, original_review)
    reviewed = asset_review.read(reviewed_bytes, source.digest(reviewed_bytes))
    assert application.open_build(replacement_package.read_bytes(), replacement_pin, reviewed_assets=reviewed)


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
