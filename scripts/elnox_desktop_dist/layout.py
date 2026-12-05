"""Produce a portable directory ZIP from a full candidate without executing its application."""

from hashlib import file_digest
import io
import json
from pathlib import Path
import plistlib
import stat
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from scripts.elnox_dist import source
from scripts.elnox_dist.runtime_archive import MIB, atomic_output, check_names, checked_file, open_package
from . import application, asar, candidate, electron, identity, inputs


FORMAT = "elnox-desktop-layout-v1"
MANIFEST = "elnox-layout.json"


def _platform_metadata(target: str, icon: bytes, original_plist: bytes | None) -> dict[str, bytes]:
    record = identity.metadata(target)
    if target.startswith("darwin-"):
        original = plistlib.loads(original_plist)
        for key in ("CFBundleURLTypes", "SUFeedURL", "SMPrivilegedExecutables"):
            original.pop(key, None)
        original.update({key: value for key, value in record.items() if key.startswith("CFBundle")})
        original["CFBundleIconFile"] = identity.NAME + ".icns"
        return {"Contents/Info.plist": plistlib.dumps(original, fmt=plistlib.FMT_BINARY),
                f"Contents/Resources/{identity.NAME}.icns": icon}
    if target.startswith("linux-"):
        entry = "[Desktop Entry]\n" + "\n".join(f"{field}={record[field]}" for field in ("Type", "Name", "Exec", "Icon")) + "\nTerminal=false\n"
        return {record["desktop_file"]: entry.encode(), f"{identity.NAME}.png": icon}
    # This file accompanies the portable layout. It does not register an MSIX identity.
    return {"elnox-portable-identity.json": source.canonical_json(record), f"{identity.NAME}.ico": icon}


def _entries(archive: ZipFile, original: dict, shell: dict, members: dict, trusted: dict, target: str):
    mac = target.startswith("darwin-")
    prefix = f"{identity.IDENTITY['application_name']}.app/" if mac else f"{identity.NAME}/"
    resources = "Contents/Resources/" if mac else "resources/"
    app_manifest, app_files = open_package(members["desktop-build.zip"].data, trusted["desktop_build_manifest_sha256"])
    asar_unpacked = {name.removeprefix(application.UNPACKED): item for name, item in app_files.items() if name.startswith(application.UNPACKED)}
    icon_path = app_manifest["provenance"]["platform_icon"]
    icon = asar.inspect(app_files[application.ASAR].data, asar_unpacked)[icon_path].data
    overrides = _platform_metadata(target, icon, archive.read("Electron.app/Contents/Info.plist") if mac else None)
    executable = shell["metadata"]["upstream_executable"]
    for name, (item, kind) in original.items():
        relative = name.removeprefix("Electron.app/") if mac else name
        if relative in overrides or relative == resources + "default_app.asar":
            continue
        if name == executable:
            folder, _, _ = relative.rpartition("/")
            filename = identity.NAME + (".exe" if target == "win32-x64" else "")
            relative = folder + "/" + filename if folder else filename
        mode = stat.S_IFLNK | 0o777 if kind == "link" else stat.S_IFREG | (0o755 if item.external_attr >> 16 & 0o100 else 0o644)
        yield prefix + relative, archive.read(item), mode
    for name, payload in overrides.items():
        yield prefix + name, payload, stat.S_IFREG | 0o644
    for name, item in app_files.items():
        if name != application.PROVENANCE:
            yield prefix + resources + name, item.data, stat.S_IFREG | (0o755 if item.executable else 0o644)
    for name in ("source.zip", "runtime.zip"):
        yield prefix + resources + "elnox/" + name, members[name].data, stat.S_IFREG | 0o644


def _info(name: str, mode: int) -> ZipInfo:
    info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
    info.create_system = 3
    info.external_attr = mode << 16
    return info


def prepare(package: Path, pin: str, trust: dict, trust_pin: str, output: Path) -> str:
    if output.suffix != ".zip":
        raise source.DistributionRefusal("use an unused .zip path for a portable rehearsal layout")
    raw = checked_file(package, candidate.ARCHIVE_LIMIT)
    selected, members = candidate.verify_bytes(raw, pin, trust, trust_pin)
    if selected.manifest["status"] != "verified":
        raise source.DistributionRefusal("the portable layout requires the approved full Desktop build")
    target = selected.manifest["target"]
    manifest = {"schema": 1, "format": FORMAT, "target": target, "product": "elnox", "activation": "unavailable",
                "signing": "unsigned", "identity": identity.IDENTITY, "candidate_manifest_sha256": pin,
                "candidate_archive_sha256": source.digest(raw), "files": {}}
    del raw
    with electron._verified_archive(members["electron.zip"].data, target) as (archive, original, shell), \
            atomic_output(output) as stream, ZipFile(stream, "w", compression=ZIP_DEFLATED, compresslevel=5) as staged:
        for name, payload, mode in _entries(archive, original, shell, members, trust, target):
            if name in manifest["files"]:
                raise source.DistributionRefusal(f"conflicting Desktop layout member {name}")
            manifest["files"][name] = {"sha256": source.digest(payload), "size": len(payload), "mode": mode}
            staged.writestr(_info(name, mode), payload, compress_type=ZIP_DEFLATED, compresslevel=5)
        check_names(manifest["files"])
        metadata = source.canonical_json(manifest)
        staged.writestr(_info(MANIFEST, stat.S_IFREG | 0o644), metadata)
    return source.digest(metadata)


def verify(path: Path, expected: str) -> dict:
    raw = checked_file(path, candidate.ARCHIVE_LIMIT)
    with ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        names = [item.filename for item in entries]
        if (not names or names[-1] != MANIFEST or entries[-1].file_size > 12 * MIB
                or len(entries) > 25000 or sum(item.file_size for item in entries) > 1024 * MIB):
            raise source.DistributionRefusal("unsupported Desktop layout archive inventory")
        check_names(names)
        data = archive.read(MANIFEST)
        if source.digest(data) != expected:
            raise source.DistributionRefusal("Desktop layout manifest does not match its independent SHA-256 pin")
        manifest = json.loads(data)
        if (not isinstance(manifest, dict) or set(manifest) != {"schema", "format", "target", "product", "activation", "signing",
                                                              "identity", "candidate_manifest_sha256", "candidate_archive_sha256", "files"}
                or manifest["format"] != FORMAT or manifest["schema"] != 1 or manifest["product"] != "elnox"
                or manifest["target"] not in inputs.PINNED_ELECTRON
                or manifest["activation"] != "unavailable" or manifest["signing"] != "unsigned"
                or source.canonical_json(manifest) != data or set(manifest["files"]) != set(names[:-1])
                or not asar.valid_pin(manifest["candidate_manifest_sha256"]) or not asar.valid_pin(manifest["candidate_archive_sha256"])):
            raise source.DistributionRefusal("Desktop layout metadata claims unsupported authority or inventory")
        identity.validate(manifest["identity"])
        links = {}
        files = set()
        for item in entries[:-1]:
            mode = item.external_attr >> 16
            if item.orig_filename != item.filename or item.flag_bits & 1 or mode not in {0o100644, 0o100755, 0o120777}:
                raise source.DistributionRefusal("Desktop layout contains an unsafe file type or permission")
            if stat.S_ISLNK(mode):
                prefix = f"{identity.IDENTITY['application_name']}.app/Contents/Frameworks/"
                if not manifest["target"].startswith("darwin-") or not item.filename.startswith(prefix) or not 0 < item.file_size < 260:
                    raise source.DistributionRefusal("unexpected symbolic link in the portable Desktop layout")
                links[item.filename] = archive.read(item).decode("utf-8")
            else:
                files.add(item.filename)
            with archive.open(item) as stream:
                observed = {"sha256": file_digest(stream, "sha256").hexdigest(), "size": item.file_size, "mode": mode}
            if manifest["files"][item.filename] != observed:
                raise source.DistributionRefusal(f"Desktop layout bytes or permissions changed at {item.filename}")
        electron._links(links, files)
    return manifest
