"""Resolve ELNOX_HOME for standalone skill scripts.

Skill scripts may run outside the elnox process (system Python, nix env,
CI) where ``elnox_constants`` is not importable.  This module provides the
same ``get_elnox_home()`` contract without requiring it on ``sys.path``.

When ``elnox_constants`` IS available it is used directly so profile
resolution and any future enhancements are picked up automatically.
"""

from __future__ import annotations

import os
from pathlib import Path

try:
    from elnox_constants import get_elnox_home
except (ModuleNotFoundError, ImportError):

    def get_elnox_home() -> Path:
        """Return the elnox home directory (default: ``~/.elnox``)."""
        val = os.environ.get("ELNOX_HOME", "").strip()
        return Path(val) if val else Path.home() / ".elnox"
