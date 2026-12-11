"""Shared session identity for native MCP and plugin catalog operations."""

from __future__ import annotations

from typing import Optional

# Kept for decoding historical hosted call transcripts.
MAX_CALLS_PER_DISPATCH = 10


def operation_session_key(session_id: Optional[str]) -> str:
    """The key an operation is registered under: the gateway session key the RPCs look up by
    (``ELNOX_SESSION_KEY``), falling back to the agent's session id where no gateway bound one.
    The agent id alone is wrong on the desktop: compaction rotates it mid-turn while the gateway
    key stays, and a card keyed by the old id can no longer be driven."""
    from gateway.session_context import get_session_env

    return get_session_env("ELNOX_SESSION_KEY", "") or str(session_id or "")


def session_platform() -> str:
    from gateway.session_context import get_session_env

    platform = get_session_env("ELNOX_SESSION_PLATFORM", "") or get_session_env("ELNOX_SESSION_SOURCE", "")
    return str(platform or "").strip().lower()
