"""Shared gateway startup and drain predicates for cron control admission."""

from __future__ import annotations

from typing import Any, Optional

FIRE_STARTUP_WAIT_SECONDS = 7.0


def runner_is_draining(runner: Any) -> bool:
    """Whether ``runner`` refuses new work (an in-process drain, or one an external supervisor started)."""
    return bool(getattr(runner, "_draining", False) or getattr(runner, "_external_drain_active", False))


def startup_verdict(runner: Any) -> Optional[bool]:
    """True once ``runner`` finished starting (``_running``: every platform connect attempted and its
    adapters published), False while it drains (refuse; a restart keeps ``_running`` True and a stop
    mid-boot never sets it), None while it is still starting."""
    if runner_is_draining(runner):
        return False
    return True if getattr(runner, "_running", True) else None
