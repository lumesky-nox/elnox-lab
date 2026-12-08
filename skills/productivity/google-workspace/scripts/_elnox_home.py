"""Resolve ELNOX_HOME for standalone skill scripts.

Skill scripts may run outside the elnox process (e.g. system Python,
nix env, CI) where ``elnox_constants`` is not importable.  This module
provides the same ``get_elnox_home()`` and ``display_elnox_home()``
contracts as ``elnox_constants`` without requiring it on ``sys.path``.

When ``elnox_constants`` IS available it is used directly so that any
future enhancements (profile resolution, Docker detection, etc.) are
picked up automatically.  The fallback path replicates the core logic
from ``elnox_constants.py`` using only the stdlib.

All scripts under ``google-workspace/scripts/`` should import from here
instead of duplicating the ``ELNOX_HOME = Path(os.getenv(...))`` pattern.
"""

from __future__ import annotations

import os
from pathlib import Path

try:
    from elnox_constants import display_elnox_home
    from elnox_constants import get_elnox_home
except (ModuleNotFoundError, ImportError):

    def get_elnox_home() -> Path:
        """Return the elnox home directory (default: ~/.elnox).

        Mirrors ``elnox_constants.get_elnox_home()``."""
        val = os.environ.get("ELNOX_HOME", "").strip()
        return Path(val) if val else Path.home() / ".elnox"

    def display_elnox_home() -> str:
        """Return a user-friendly ``~/``-shortened display string.

        Mirrors ``elnox_constants.display_elnox_home()``."""
        home = get_elnox_home()
        try:
            return "~/" + home.relative_to(Path.home()).as_posix()
        except ValueError:
            return str(home)
