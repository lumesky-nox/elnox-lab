"""Select the pinned add-on binaries and notice bytes for the target."""

import io
from tarfile import open as open_tar

from scripts.elnox_dist import native_binary, source
from scripts.elnox_dist.runtime_archive import MIB
from . import electron, inputs


GET_WINDOWS = "napi-9-win32-unknown-x64/node-get-windows.node"
GET_WINDOWS_URL = "https://github.com/sindresorhus/get-windows/releases/download/v9.3.0/napi-9-win32-unknown-x64.tar.gz"
GET_WINDOWS_PIN = "3eecfad06ed44f379bc50e02d738fa5dde274ce0206ced4c58b8f776ec9d76b0"


def windows_binding(data: bytes) -> bytes:
    if source.digest(data) != GET_WINDOWS_PIN:
        raise source.DistributionRefusal("get-windows binding archive differs from the reviewed pin")
    with open_tar(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        members = archive.getmembers()
        regular = [item for item in members if item.isfile()]
        if (len(regular) != 1 or regular[0].name != GET_WINDOWS or regular[0].size > MIB
                or any(not (item.isfile() or item.isdir()) for item in members)):
            raise source.DistributionRefusal("invalid get-windows binding archive layout")
        return archive.extractfile(regular[0]).read()


def select(target: str, npm_files: dict, build: bytes | None = None, build_pin: str | None = None) -> tuple[dict, dict]:
    packages = {}
    native = {}
    for name in inputs.NPM:
        record, payload = inputs.npm_payload(name, npm_files[f"{name}.tgz"], target)
        packages[name] = record
        if name == "node-pty":
            native.update({f"node-pty/{path}": data for path, data in payload.items() if path.startswith("prebuilds/")})
        elif target.startswith("darwin-"):
            native["get-windows/main"] = payload["main"]
    if target == "win32-x64":
        native[f"get-windows/lib/binding/{GET_WINDOWS}"] = windows_binding(npm_files["get-windows-binding.tgz"])
        packages["get-windows"]["binding_archive"] = {"origin": GET_WINDOWS_URL, "sha256": GET_WINDOWS_PIN}
    if build is not None:
        if not target.startswith("linux-") or source.digest(build) != build_pin:
            raise source.DistributionRefusal("Linux node-pty build differs from its independent input pin")
        native["node-pty/build/Release/pty.node"] = build
    elif build_pin is not None:
        raise source.DistributionRefusal("missing pinned Linux node-pty build")
    inventory = {}
    for name, raw in native.items():
        targets = electron.architectures(raw)
        compatible = {"darwin-x64", "darwin-arm64"} if name == "get-windows/main" else {target}
        if target not in targets or targets - compatible:
            raise source.DistributionRefusal(f"native Desktop dependency has wrong architecture at {name}")
        inventory[name] = {"target": target, "arches": sorted(targets), "sha256": source.digest(raw), "size": len(raw),
                           "imports": native_binary.pe_imports(raw, suffixes=electron.PE_RUNTIME_SUFFIXES) if target == "win32-x64" else None}
    return {"packages": packages, "native": inventory, "linux_pty_build_sha256": build_pin}, native
