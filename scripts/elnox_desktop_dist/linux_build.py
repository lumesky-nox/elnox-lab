"""Build just the Linux node-pty N-API binding from pinned source and headers."""

import io
import json
from pathlib import Path
import subprocess
from tarfile import open as open_tar
from tempfile import TemporaryDirectory

from scripts.elnox_dist import source
from scripts.elnox_dist.runtime_archive import MIB, atomic_output, checked_file, safe_name
from . import electron, inputs


API = "7.1.1"
API_SRI = "sha512-5m3bsyrjFWE1xf7nz7YXdN4udnVtXK6/Yfgn5qnahL6bCkf2yKt4k3nuTKAtT4r3IG8JNR2ncsIMdZuAzJjHQQ=="
API_URL = f"https://registry.npmjs.org/node-addon-api/-/node-addon-api-{API}.tgz"
API_NOTICE = "89024017b88a9f2b763f79b941a4f2db3b4428edfcacdc0b23866b2da633ad0c"
_FLAGS = ("-std=c++17", "-Wall", "-O2", "-D_FORTIFY_SOURCE=2", "-DNAPI_CPP_EXCEPTIONS",
          "-DNODE_GYP_MODULE_NAME=pty", "-fPIC", "-shared")


def _headers(repo: Path, commit: str, target: str) -> dict:
    locks = source.git(repo, "show", f"{commit}:pnpm-lock.yaml")
    if f"\n  node-addon-api@{API}:\n    resolution: {{integrity: {API_SRI}}}".encode() not in locks:
        raise source.DistributionRefusal("node-addon-api header input differs from the selected Git lock")
    record = json.loads(source.git(repo, "show", f"{commit}:pm/lock.json"))["packages"]["node"]
    name = f"node-v{record['version']}-{target}"
    artifacts = record["artifacts"][target]
    expected = f"https://nodejs.org/dist/v{record['version']}/{name}.tar.xz"
    if artifacts.get("url") != expected:
        raise source.DistributionRefusal("Node header origin differs from the official locked distribution")
    return {"prefix": name + "/include/node/", "version": record["version"], **artifacts}


def _copy_headers(raw: bytes, prefix: str, destination: Path) -> None:
    destination.mkdir(mode=0o700)
    with open_tar(fileobj=io.BytesIO(raw), mode="r:*") as archive:
        for entry in archive:
            if not entry.name.startswith(prefix) or entry.isdir():
                continue
            if not entry.isfile() or not 0 <= entry.size <= 16 * MIB:
                raise source.DistributionRefusal("invalid member in pinned header archive")
            path = destination / safe_name(entry.name.removeprefix(prefix))
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with path.open("xb") as output:
                output.write(archive.extractfile(entry).read())


def build(repo: Path, commit: str, target: str, pty_archive: Path, scratch: Path, output: Path) -> dict:
    if not target.startswith("linux-") or source.host_target() != target:
        raise source.DistributionRefusal("node-pty rebuild requires the matching Linux host")
    selected = _headers(repo, commit, target)
    pty = checked_file(pty_archive, inputs.NPM_LIMIT)
    inputs.npm_payload("node-pty", pty, target)
    scratch.mkdir(mode=0o700)
    inputs._download(scratch / "node.tar.xz", selected["url"], 128 * MIB, selected["sha256"], source.digest)
    inputs._download(scratch / "node-addon-api.tgz", API_URL, 2 * MIB, API_SRI, inputs._integrity)
    with TemporaryDirectory(prefix="elnox-pty-build-", dir=scratch) as temporary:
        root = Path(temporary).resolve()
        _copy_headers((scratch / "node.tar.xz").read_bytes(), selected["prefix"], root / "node-headers")
        _copy_headers((scratch / "node-addon-api.tgz").read_bytes(), "package/", root / "addon-headers")
        with open_tar(fileobj=io.BytesIO(pty), mode="r:gz") as archive:
            (root / "pty.cc").write_bytes(archive.extractfile("package/src/unix/pty.cc").read())
        env = {"PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C", "SOURCE_DATE_EPOCH": "0", "HOME": str(root), "TMPDIR": str(root)}
        compiler = subprocess.run(["/usr/bin/c++", "--version"], cwd=root, env=env, check=True,
                                  text=True, capture_output=True, timeout=15).stdout.splitlines()[0]
        args = [*_FLAGS, "-I", "node-headers", "-I", "addon-headers", "pty.cc", "-lutil", "-o", "pty.node"]
        subprocess.run(["/usr/bin/c++", *args], cwd=root, env=env, check=True, timeout=90)
        payload = checked_file(root / "pty.node", 8 * MIB)
        if electron.architectures(payload) != {target}:
            raise source.DistributionRefusal("rebuilt node-pty has the wrong native architecture")
        licenses = {"LICENSE.md": source.digest((root / "addon-headers" / "LICENSE.md").read_bytes())}
        if licenses["LICENSE.md"] != API_NOTICE:
            raise source.DistributionRefusal("node-addon-api notice differs from the pinned npm header input")
    with atomic_output(output) as stream:
        stream.write(payload)
    return {"target": target, "origin": inputs.npm_url("node-pty"), "source_sri": inputs.NPM["node-pty"][1],
            "headers": selected, "node_addon_api": {"version": API, "origin": API_URL, "sri": API_SRI, "notices": licenses},
            "compiler": compiler, "arguments": args, "sha256": source.digest(payload)}
