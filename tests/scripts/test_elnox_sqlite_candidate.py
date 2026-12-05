"""SQLite package refusals exercised without loading any native code."""

from zipfile import ZipFile

import pytest

from scripts import elnox_sqlite_candidate as candidate, elnox_sqlite_pe
from scripts.elnox_dist import runtime_archive as archive, source


def test_changed_upstream_archive_is_refused(tmp_path):
    path = tmp_path / "sqlite.zip"
    with ZipFile(path, "w") as package:
        package.writestr("sqlite3.dll", b"substitution")
        package.writestr("sqlite3.def", b"EXPORTS\n")
    with pytest.raises(source.DistributionRefusal, match="pinned upstream digests"):
        candidate._inputs(path.read_bytes())


def test_new_manifest_pin_cannot_authorize_substituted_sqlite(tmp_path):
    path = tmp_path / "candidate.zip"
    files = {"sqlite3.dll": archive.Member(b"substitution", True),
             "sqlite3.def": archive.Member(b"EXPORTS\n"),
             "PUBLIC-DOMAIN-NOTICE.txt": archive.Member(candidate.NOTICE)}
    manifest = {"format": "elnox-sqlite-abi-candidate-v1",
                "trusted_artifact_sha256": source.digest(files["sqlite3.dll"].data),
                "files": {name: item.record() for name, item in files.items()}}
    pin = archive.write_package(path, manifest, files)
    with pytest.raises(source.DistributionRefusal, match="differs from the approved input"):
        candidate.verify(path, pin)


def test_missing_notice_cannot_be_verified():
    with pytest.raises(source.DistributionRefusal, match="payload or notice is incomplete"):
        candidate._manifest({"sqlite3.dll": archive.Member(b"substitution", True)})


@pytest.mark.parametrize("inspect", [elnox_sqlite_pe.exports, elnox_sqlite_pe.sqlite_imports])
def test_symbol_reader_rejects_an_incomplete_image(inspect):
    with pytest.raises(source.DistributionRefusal):
        inspect(b"MZ")


def test_embedded_native_probe_compiles():
    compile(candidate._PROBE, "<sqlite-native-check>", "exec")
