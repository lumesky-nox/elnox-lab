"""Immutable Electron binaries and npm inputs selected for the Desktop rehearsal."""

import base64
from hashlib import sha512
import io
import json
from pathlib import Path
from tarfile import open as open_tar
from urllib.request import urlopen

from scripts.elnox_dist.runtime_archive import MIB, atomic_output, checked_file
from scripts.elnox_dist.source import DistributionRefusal, digest, git


ELECTRON = "44.10.2"
PINNED_ELECTRON = {
    "darwin-arm64": "1ef6142549160fe8572ca989212cb5fc3efd5fade445b5ac25639bfa9408a80d",
    "darwin-x64": "846033297c88ec2f9f90cd88cf2d6fc12c52ba4a1797d230c20806dff21a21bb",
    "linux-arm64": "17c7e2740c397957255d2eda16f8f9042230f84ffb458400a9cc14f9e0dd6879",
    "linux-x64": "d2f9319dc81d6786c684a80f63d728421761f55a27a3ae3bd373250f0f40fdca",
    "win32-x64": "7af18e85a1537b832924ae3b0e5146602f2f4f4b0c77c74e4ae0dc251ca338f9",
}
ELECTRON_URL = f"https://github.com/electron/electron/releases/download/v{ELECTRON}/electron-v{ELECTRON}-{{target}}.zip"
ELECTRON_LIMIT = 256 * MIB
NPM = {
    "node-pty": ("1.1.0", "sha512-20JqtutY6JPXTUnL0ij1uad7Qe1baT46lyolh2sSENDd4sTzKZ4nmAFkeAARDKwmlLjPx6XKRlwRUxwjOy+lUg==", "LICENSE"),
    "get-windows": ("9.3.0", "sha512-DrOfQSmIcsFax28FfSUjbLTfeOkAG7yeh6NCb/9zzRkDuClXaqYqHuQBPUqcqd1uYS70ygYERSooacMAwvbyVw==", "license"),
}
NPM_LIMIT = 32 * MIB


def electron_url(target: str) -> str:
    if target not in PINNED_ELECTRON:
        raise DistributionRefusal(f"unsupported Desktop target {target}")
    return ELECTRON_URL.format(target=target)


def npm_url(name: str) -> str:
    return f"https://registry.npmjs.org/{name}/-/{name}-{NPM[name][0]}.tgz"


def lock_identity(repo: Path, commit: str) -> dict:
    raw = git(repo, "show", f"{commit}:pnpm-lock.yaml")
    package = git(repo, "show", f"{commit}:apps/desktop/package.json")
    declared = json.loads(package)
    if declared["devDependencies"].get("electron") != ELECTRON:
        raise DistributionRefusal("Desktop source Electron version differs from the approved artifact table")
    for name, (version, integrity, _) in NPM.items():
        if (declared["dependencies"].get(name) != version
                or f"\n  {name}@{version}:\n    resolution: {{integrity: {integrity}}}".encode() not in raw):
            raise DistributionRefusal(f"Desktop source pin differs for {name}")
    return {"pnpm_lock_sha256": digest(raw), "desktop_package_sha256": digest(package)}


def acquire(directory: Path, target: str) -> None:
    origin = electron_url(target)
    directory.mkdir(mode=0o700)
    _download(directory / "electron.zip", origin, ELECTRON_LIMIT, PINNED_ELECTRON[target], digest)
    for name, (_, integrity, _) in NPM.items():
        _download(directory / f"{name}.tgz", npm_url(name), NPM_LIMIT, integrity, _integrity)
    if target == "win32-x64":
        from .modules import GET_WINDOWS_PIN, GET_WINDOWS_URL

        _download(directory / "get-windows-binding.tgz", GET_WINDOWS_URL, MIB, GET_WINDOWS_PIN, digest)


def _integrity(data: bytes) -> str:
    return "sha512-" + base64.b64encode(sha512(data).digest()).decode("ascii")


def _download(path, url, limit, expected, check):
    with urlopen(url, timeout=120) as response:
        data = response.read(limit + 1)
    if len(data) > limit or check(data) != expected:
        raise DistributionRefusal(f"downloaded input does not match the reviewed pin for {path.name}")
    with atomic_output(path) as output:
        output.write(data)


def npm_payload(name: str, data: bytes, target: str) -> tuple[dict, dict]:
    version, integrity, license_file = NPM[name]
    if _integrity(data) != integrity:
        raise DistributionRefusal(f"locked npm artifact does not match {name} {version}")
    prefix = f"prebuilds/{target}/"
    requirements = {license_file, "package.json"}
    if name == "node-pty" and target.startswith("win32"):
        requirements.add("deps/winpty/LICENSE")
    selected = {}
    with open_tar(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        for item in archive:
            relative = item.name.removeprefix("package/")
            relevant_binary = (name == "node-pty" and relative.startswith(prefix)
                               and (relative.endswith((".node", ".exe", ".dll", "/spawn-helper"))))
            if relative in requirements or relevant_binary or (name == "get-windows" and relative == "main"):
                if not item.isfile() or relative in selected or item.size > 24 * MIB:
                    raise DistributionRefusal("unexpected npm member type, size or duplicate path")
                selected[relative] = archive.extractfile(item).read()
    if requirements - selected.keys():
        raise DistributionRefusal(f"missing locked npm package metadata or notices for {name}")
    package = json.loads(selected.pop("package.json"))
    if package.get("name") != name or package.get("version") != version:
        raise DistributionRefusal(f"npm metadata differs for {name}")
    metadata = {"name": name, "version": version, "license": package["license"], "sri": integrity,
                "origin": npm_url(name), "notices": {key: digest(selected[key]) for key in requirements - {"package.json"}}}
    return metadata, selected


def read_inputs(directory: Path, target: str) -> dict:
    entries = {"electron.zip": checked_file(directory / "electron.zip", ELECTRON_LIMIT)}
    entries.update({f"{name}.tgz": checked_file(directory / f"{name}.tgz", NPM_LIMIT) for name in NPM})
    if target == "win32-x64":
        entries["get-windows-binding.tgz"] = checked_file(directory / "get-windows-binding.tgz", MIB)
    return entries
