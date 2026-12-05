"""Stage the reviewed Hermes engine version for an offline elnox payload."""

from datetime import UTC, datetime
from pathlib import Path

from . import source
from .runtime_archive import atomic_output


# docs/internal/UPSTREAM.md records the imported tree and reviewed release.
IMPORT = "6a375b5383e59ceaf7bd8a04f88aa921c61e61d5"
HERMES_COMMIT = "a6d60eda2aa6d0bf59189a79647ca8e35600a141"
HERMES_VERSION = "0.23.6"


def write(repo: Path, commit: str, output: Path) -> str:
    """Write an install-stamp v2 input without granting update or enrollment authority."""
    source.require_commit(repo, commit)
    try:
        source.git(repo, "merge-base", "--is-ancestor", IMPORT, commit)
    except source.DistributionRefusal as exc:
        raise source.DistributionRefusal("source does not descend from the reviewed Hermes import") from exc
    if output.name != "install-stamp.json":
        raise source.DistributionRefusal("choose a new staged install-stamp.json")
    commit_date = int(source.git(repo, "show", "-s", "--format=%ct", commit))
    stamp = {
        "schemaVersion": 2, "product": "elnox", "commit": commit, "commitDate": commit_date, "branch": None,
        "builtAt": datetime.fromtimestamp(commit_date, UTC).isoformat(), "dirty": False,
        "source": "build", "distribution": "elnox", "updateMechanism": "external",
        "baseVersion": HERMES_VERSION, "displayVersion": f"elnox development ({commit[:12]})",
        "distance": None, "payload": "runtime", "tag": None,
        "engineProvenance": {"product": "hermes-agent", "commit": HERMES_COMMIT, "import": IMPORT},
    }
    raw = source.canonical_json(stamp)
    with atomic_output(output) as staged:
        staged.write(raw)
    return source.digest(raw)
