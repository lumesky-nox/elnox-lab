"""Resolve the reviewable diagnostic input graph from committed locks."""

from dataclasses import asdict, dataclass
import json
from pathlib import Path, PurePosixPath
import re
import tomllib
from urllib.parse import urlsplit
from urllib.request import urlopen

from . import source
from .runtime_archive import MAX_INPUT, MIB, atomic_output, checked_file


LOCKS = ("pm/lock.json", "uv.lock")
# The narrow pure HTTP graph is based on the Alt 1 diagnostic at this
# revision. It is a smoke-test graph, with provider and gateway code excluded.
WINDOWS_RUNTIME_REVIEW = "01f64a390749fe84ffea535355d62a6fad883b05"
IMPORTS = {
    "anyio": "anyio", "certifi": "certifi", "click": "click", "colorama": "colorama",
    "h11": "h11", "httpcore": "httpcore", "httpx": "httpx", "idna": "idna",
    "markdown-it-py": "markdown_it", "mdurl": "mdurl", "pygments": "pygments",
    "python-dotenv": "dotenv", "rich": "rich", "ruamel-yaml": "ruamel.yaml",
    "starlette": "starlette", "typing-extensions": "typing_extensions", "tzdata": "tzdata",
    "uvicorn": "uvicorn",
}


@dataclass(frozen=True)
class Artifact:
    name: str
    version: str
    filename: str
    url: str
    sha256: str

    def record(self) -> dict:
        return asdict(self)


def commit_locks(repo: Path, commit: str) -> dict[str, bytes]:
    source.require_commit(repo, commit)
    return {name: source._blob(repo, commit, name, limit=8 * MIB) for name in LOCKS}


def _pin(value: str) -> str:
    if not re.fullmatch(r"[0-9a-f]{64}", value):
        raise source.DistributionRefusal("artifact lock requires an exact SHA-256")
    return value


def _wheel_artifacts(raw: bytes) -> tuple[Artifact, ...]:
    locked = tomllib.loads(raw.decode())["package"]
    chosen = [entry for entry in locked if entry["name"] in IMPORTS]
    if sorted(item["name"] for item in chosen) != sorted(IMPORTS):
        raise source.DistributionRefusal("diagnostic wheel graph is incomplete or ambiguous")
    selected = []
    for entry in sorted(chosen, key=lambda item: item["name"]):
        if any(edge["name"] not in IMPORTS for edge in entry.get("dependencies", ())):
            raise source.DistributionRefusal(f"locked dependency graph changed for {entry['name']}")
        wheels = [w for w in entry.get("wheels", ()) if w["url"].endswith("-none-any.whl")]
        if len(wheels) != 1:
            raise source.DistributionRefusal(f"expected one pure locked wheel for {entry['name']}")
        url = wheels[0]["url"]
        parsed = urlsplit(url)
        filename = PurePosixPath(parsed.path).name
        if (parsed.scheme != "https" or parsed.netloc != "files.pythonhosted.org"
                or not re.fullmatch(r"[A-Za-z0-9_.-]+\.whl", filename) or parsed.query or parsed.fragment):
            raise source.DistributionRefusal("locked wheel endpoint or filename is outside the diagnostic policy")
        selected.append(Artifact(entry["name"], entry["version"], filename, url,
                                 _pin(wheels[0]["hash"].removeprefix("sha256:"))))
    return tuple(selected)


def select(locks: dict[str, bytes], target: str) -> tuple[Artifact, tuple[Artifact, ...]]:
    if target not in source.TARGETS:
        raise source.DistributionRefusal("unsupported runtime target")
    pm = json.loads(locks["pm/lock.json"])["packages"]["python"]
    version = pm["version"]
    if not re.fullmatch(r"3\.(?:11|12|13|14)\.\d+\+\d{8}", version):
        raise source.DistributionRefusal("unrecognized CPython version in toolchain lock")
    tag = version.split("+")[1]
    item = pm["artifacts"][target]
    url = item["url"]
    suffixes = {"linux-x64": "x86_64-unknown-linux-gnu", "linux-arm64": "aarch64-unknown-linux-gnu",
                "darwin-x64": "x86_64-apple-darwin", "darwin-arm64": "aarch64-apple-darwin",
                "win32-x64": "x86_64-pc-windows-msvc"}
    expected = (f"https://github.com/astral-sh/python-build-standalone/releases/download/{tag}/"
                f"cpython-{version}-{suffixes[target]}-install_only.tar.gz")
    if url != expected:
        raise source.DistributionRefusal("interpreter build URL differs from the pinned target and toolchain")
    return Artifact("cpython", version, "cpython.tar.gz", url, _pin(item["sha256"])), _wheel_artifacts(locks["uv.lock"])


def read_inputs(directory: Path, artifacts: tuple[Artifact, ...]) -> dict[str, bytes]:
    if directory.absolute() != directory.resolve(strict=True):
        raise source.DistributionRefusal("select an unaliased input directory")
    if {path.name for path in directory.iterdir()} != {item.filename for item in artifacts}:
        raise source.DistributionRefusal("runtime inputs must match the exact locked artifact inventory")
    files = {}
    for artifact in artifacts:
        data = checked_file(directory / artifact.filename, MAX_INPUT if artifact.name == "cpython" else 8 * MIB)
        if source.digest(data) != artifact.sha256:
            raise source.DistributionRefusal(f"locked input SHA-256 mismatch for {artifact.name}")
        files[artifact.name] = data
    return files


def acquire(repo: Path, commit: str, target: str, directory: Path) -> None:
    """Explicit network step. Assembly and verification never call this function."""
    interpreter, wheels = select(commit_locks(repo, commit), target)
    if directory.absolute().parent != directory.parent.resolve(strict=True):
        raise source.DistributionRefusal("choose an input directory in an unaliased location")
    directory.mkdir(mode=0o700)
    for artifact in (interpreter, *wheels):
        limit = MAX_INPUT if artifact.name == "cpython" else 8 * MIB
        with urlopen(artifact.url, timeout=90) as stream:
            content = stream.read(limit + 1)
        if len(content) > limit or source.digest(content) != artifact.sha256:
            raise source.DistributionRefusal(f"download differs from the locked input for {artifact.name}")
        with atomic_output(directory / artifact.filename) as output:
            output.write(content)
