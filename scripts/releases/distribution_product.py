"""Admission for inherited tooling that carries Hermes publication defaults."""

import os
from pathlib import Path

_ELNOX_REPOSITORIES = {"lumesky-nox/elnox-lab", "lumesky-nox/elnox"}
ELNOX_DISTRIBUTION_REFUSAL = (
    "elnox has no approved release destination or update feed. "
    "Select the owner-approved elnox distribution before preparing a release."
)


def elnox_release_context(project_root: Path | None = None, *, repository: str = "") -> bool:
    if (os.environ.get("ELNOX_DISTRIBUTION")
            or repository.lower() in _ELNOX_REPOSITORIES
            or os.environ.get("GITHUB_REPOSITORY", "").lower() in _ELNOX_REPOSITORIES):
        return True
    if project_root is None:
        return False
    from hermes_cli.steward import is_elnox_distribution

    return is_elnox_distribution(project_root)
