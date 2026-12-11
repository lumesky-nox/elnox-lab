"""Nous Portal OAuth: device-code login, refresh, shared-store mirroring, JWT selection, status.

Split out of ``elnox_cli/auth.py``; origin helpers are imported lazily inside each function
so ``elnox_cli.auth.<name>`` patches still intercept (and no import cycle).
"""

from __future__ import annotations

import logging
import hashlib
import json
import os
import threading
import time
from contextlib import contextmanager, suppress
from datetime import datetime, timezone, UTC
from pathlib import Path
from typing import TYPE_CHECKING, Any, Callable, Dict, FrozenSet, List, Optional
from urllib.parse import urlparse
from elnox_cli.auth_codex import _pool_entries
from elnox_cli.auth_constants import (
    _decode_jwt_claims, AUTH_LOCK_TIMEOUT_SECONDS, AuthError, DEFAULT_NOUS_CLIENT_ID,
    DEFAULT_NOUS_INFERENCE_URL, DEFAULT_NOUS_PORTAL_URL, DEFAULT_NOUS_SCOPE, DEFAULT_NOUS_WELCOME_URL,
    DEVICE_AUTH_POLL_INTERVAL_CAP_SECONDS, MODEL_RATE_LIMITED_CODE,
    NOUS_BILLING_MANAGE_SCOPE, NOUS_DEVICE_CODE_SOURCE, NOUS_INFERENCE_INVOKE_SCOPE,
    NOUS_INVOKE_JWT_MIN_TTL_SECONDS, WELCOME_CLAIM_FLAG, _nous_err, httpx)
from elnox_cli.auth_store_read import read_store_text

if TYPE_CHECKING:  # annotation-only; the runtime import would be a cycle
    from elnox_cli.auth import ProviderConfig

# Log-record parity with the origin module (caplog tests pin "elnox_cli.auth").
logger = logging.getLogger("elnox_cli.auth")

_UNUSABLE_JWT_RELOGIN = "Re-authenticate with: elnox auth add nous"


def _unusable_invoke_jwt_error(reason: str, *, no_refresh_token: bool = False) -> AuthError:
    """Shared ``relogin=True`` error for an access token that is not a usable inference JWT.

    With no refresh token the failure is a state-shape one (nothing to redeem), so it carries the
    terminal ``nous_auth_missing_refresh_token`` code the pool recognises instead of the JWT
    ``reason``, which would bench the row as a transient outage (#113718).
    """
    detail = " and no refresh token is available" if no_refresh_token else ""
    return _nous_err(
        f"Nous Portal access token is not a usable inference JWT ({reason}){detail}. "
        f"{_UNUSABLE_JWT_RELOGIN}",
        "nous_auth_missing_refresh_token" if no_refresh_token else reason, relogin=True)


def _token_fingerprint(token: Any) -> Optional[str]:
    """Return a short hash fingerprint for telemetry without leaking token bytes."""
    cleaned = token.strip() if isinstance(token, str) else ""
    return hashlib.sha256(cleaned.encode("utf-8")).hexdigest()[:12] if cleaned else None


def _oauth_trace(event: str, *, sequence_id: Optional[str] = None, **fields: Any) -> None:
    if os.getenv("ELNOX_OAUTH_TRACE", "").strip().lower() not in {"1", "true", "yes", "on"}:
        return
    payload: dict[str, Any] = {"event": event}
    if sequence_id:
        payload["sequence_id"] = sequence_id
    payload.update(fields)
    logger.info("oauth_trace %s", json.dumps(payload, sort_keys=True, ensure_ascii=False))


def _iso_after(now: datetime, ttl_seconds: int) -> str:
    """ISO timestamp *ttl_seconds* after *now* (UTC)."""
    return datetime.fromtimestamp(now.timestamp() + ttl_seconds, tz=UTC).isoformat()


# Nous agent-key slots; a fresh login persists them as None, quarantine strips them.
_NOUS_EMPTY_AGENT_KEY_FIELDS: dict[str, Any] = {
    "agent_key": None, "agent_key_id": None, "agent_key_expires_at": None,
    "agent_key_expires_in": None, "agent_key_reused": None, "agent_key_obtained_at": None}

_NOUS_STALE_PORTAL_HOSTS: frozenset[str] = frozenset({"api.nousresearch.com"})

#: The fallback deadline for a Portal that does not report one: there the device-code grant
#: hard-expires 30 days after the human approved it and a rotation does NOT extend it (#135518).
#: Access-token refreshes rewrite ``obtained_at`` every 45-60 minutes, so nothing on disk
#: recorded the approval time and a headless gateway reported itself healthy until the refused
#: refresh quarantined it. A Portal that sends ``refresh_token_expires_in`` with each token
#: response (its refresh-session horizon, which slides on rotation) replaces this estimate.
NOUS_DEVICE_CODE_GRANT_LIFETIME_DAYS = 30

#: How far ahead of the deadline ``elnox auth status nous`` flags the grant, so an operator
#: sees the expiry while a re-login is still possible unattended.
_NOUS_GRANT_EXPIRY_WARN_SECONDS = 3 * 24 * 3600


def _apply_nous_grant_expiry(status: dict[str, Any], state: dict[str, Any]) -> None:
    """Set the device-code grant deadline on a Nous status snapshot, in place.

    The deadline is not derivable from anything else on the snapshot: the access token keeps
    rotating, so ``logged_in`` stays true right up to the refused refresh that IS the outage
    (#135518). Every surface that reports Nous status calls this, so none of them can report
    a healthy login while the grant it belongs to is days from dead. Each call replaces what an
    earlier one set, so a state that adopted a renewed grant (or has none) leaves no stale warning.
    """
    for key in ("grant_obtained_at", "grant_expires_at", "grant_expiring"):
        status.pop(key, None)
    grant_expires_at = nous_grant_expires_at(state)
    if not grant_expires_at:
        return
    if state.get("grant_obtained_at"):
        status["grant_obtained_at"] = state.get("grant_obtained_at")
    status["grant_expires_at"] = grant_expires_at
    if nous_grant_expiring(state):
        status["grant_expiring"] = True


def nous_grant_expiring(state: Any) -> bool:
    """Whether *state*'s device-code grant has a known deadline inside the warning window (or past it).
    Such a sign-in is due for a fresh approval: importing or keeping it renews nothing."""
    from elnox_cli.auth import _is_expiring

    grant_expires_at = nous_grant_expires_at(state)
    return bool(grant_expires_at) and _is_expiring(grant_expires_at, _NOUS_GRANT_EXPIRY_WARN_SECONDS)


def nous_grant_expires_at(state: Any) -> Optional[str]:
    """When *state*'s sign-in dies, or ``None`` when unknown.

    The Portal's own horizon (``refresh_expires_at``, from the last token response) wins: it is
    authoritative and, on a Portal whose horizon slides on rotation, moves forward with every
    refresh, so a gateway that keeps refreshing never enters the warning window. Only a Portal
    that reports no horizon falls back to the approval time plus the fixed grant lifetime.
    """
    from elnox_cli.auth import _parse_iso_timestamp

    if not isinstance(state, dict):
        return None
    horizon = state.get("refresh_expires_at")
    if horizon and _parse_iso_timestamp(horizon) is not None:
        return str(horizon)
    granted_at = state.get("grant_obtained_at")
    if not granted_at:
        return None
    started = _parse_iso_timestamp(granted_at)
    # ``is None``, not falsy: a valid pre-1970 timestamp parses to 0.0 and IS a real deadline.
    if started is None:
        return None
    return _iso_after(
        datetime.fromtimestamp(started, tz=UTC),
        NOUS_DEVICE_CODE_GRANT_LIFETIME_DAYS * 24 * 3600)


_ALLOWED_NOUS_INFERENCE_HOSTS: frozenset[str] = frozenset({
    "inference-api.nousresearch.com",
    # Free-tier (anonymous) host: serves the single ``nous/welcome`` model.
    "welcome-api.nousresearch.com"})

def _nous_inference_host_allowed(hostname: Optional[str]) -> bool:
    """Production hosts always; otherwise only the host the operator named in
    ``NOUS_INFERENCE_BASE_URL``.

    A non-production Portal's refresh response names that environment's inference gateway. The
    Portal-returned value is network provenance, so it does not get bearer-receive authority on
    its own — not even for a Nous-owned host: the operator's explicit override is the authority,
    and the network value is accepted exactly when it agrees with it. Then the persisted endpoint,
    the pricing scope and the proxy all follow the environment the operator chose, and the
    per-turn "refusing inference URL host" warning stops.
    """
    if hostname in _ALLOWED_NOUS_INFERENCE_HOSTS:
        return True
    if not hostname:
        return False
    override = _nous_inference_env_override()
    return override is not None and urlparse(override).hostname == hostname


def _validate_nous_inference_url_from_network(url: Optional[str]) -> Optional[str]:
    """Validate a Portal-returned inference URL against the host allowlist.

    Defense-in-depth: a compromised refresh response (MITM, response injection) could otherwise
    redirect every proxy request — bearing the user's inference JWT — to an attacker endpoint.
    """
    cleaned = url.strip() if isinstance(url, str) else ""
    if not cleaned:
        return None
    try:
        parsed = urlparse(cleaned)
    except Exception:
        return None
    if parsed.scheme != "https":
        logger.warning(
            "nous: refusing non-https inference URL scheme %r from Portal response", parsed.scheme)
        return None
    if not _nous_inference_host_allowed(parsed.hostname):
        logger.warning(
            "nous: refusing inference URL host %r from Portal response "
            "(not in allowlist); falling back to default",
            parsed.hostname)
        return None
    return cleaned.rstrip("/")


def _scoped_operator_override(*names: str) -> Optional[str]:
    """The first set operator routing override among ``names`` (``NOUS_INFERENCE_BASE_URL``,
    ``ELNOX_PORTAL_BASE_URL`` / its ``NOUS_PORTAL_BASE_URL`` alias), resolved through the profile
    secret scope, or None.

    ``get_secret`` already reads ``os.environ`` for a single-profile process, so the only time it
    raises is a multi-profile call that has lost its profile scope. That call has no authority to
    route on the launch profile's value — returning the ambient env there would send a secondary's
    tokens to the launch profile's Portal or inference host — so the override is simply absent.
    Absent is not free: default routing then applies, so a non-production deployment's token is
    spent against the production hosts. One WARNING per lost-scope event names the override; the
    downstream "ignoring invalid portal_base_url" line never says which caller lost its scope.
    """
    from agent.secret_scope import UnscopedSecretError, get_secret
    try:
        for name in names:
            value = get_secret(name)
            if value:
                return value
        return None
    except UnscopedSecretError:
        logger.warning(
            "nous: %s unreadable — no profile secret scope on a multiplexed call; treating the "
            "override as absent (default routing applies). The caller needs a profile scope binding.",
            "/".join(names))
        return None


def _nous_inference_env_override() -> Optional[str]:
    """User-set ``NOUS_INFERENCE_BASE_URL`` override (trailing slash stripped) or None.

    Documented dev/staging escape hatch; the env source is trusted, so unlike Portal-returned URLs
    it is intentionally NOT gated by the network host allowlist. Read through the profile-aware
    resolver so a multiplexed profile uses its own override and never inherits the default
    profile's process-wide value (#65941).
    """
    from elnox_cli.auth import _optional_base_url
    return _optional_base_url(_scoped_operator_override("NOUS_INFERENCE_BASE_URL"))


def _nous_portal_env_override() -> Optional[str]:
    """``ELNOX_PORTAL_BASE_URL`` / ``NOUS_PORTAL_BASE_URL`` override or None.

    Documented dev/staging escape hatch (e.g. hosted agents on the staging Portal). Trusted env
    source: must NOT be gated by ``_NOUS_PORTAL_ALLOWED_HOSTS``, which rejects untrusted
    NETWORK-provided values persisted to auth.json, not operator config. Read through the
    profile secret scope like ``_nous_inference_env_override``: it is reached on every routed
    turn (``_nous_effective_routing``), and a raw environ read would POST a multiplexed
    secondary's refresh token to the DEFAULT profile's Portal.
    """
    from elnox_cli.auth import _optional_base_url
    return _optional_base_url(_scoped_operator_override("ELNOX_PORTAL_BASE_URL", "NOUS_PORTAL_BASE_URL"))


def _nous_portal_base_url(state: dict[str, Any]) -> str:
    """ELNOX_PORTAL_BASE_URL / NOUS_PORTAL_BASE_URL is the trusted operator override and wins
    OUTRIGHT, bypassing the host allowlist (which exists to reject an untrusted network-provided
    value, not one the operator configured). Otherwise the stored/default value, allowlist-gated."""
    env_portal_override = _nous_portal_env_override()
    if env_portal_override:
        return env_portal_override.rstrip("/")
    from elnox_cli.auth import _NOUS_PORTAL_ALLOWED_HOSTS, _optional_base_url
    portal_base_url = _optional_base_url(state.get("portal_base_url")) or DEFAULT_NOUS_PORTAL_URL
    portal_base_url = portal_base_url.rstrip("/")
    host = urlparse(portal_base_url).hostname
    if host and host not in _NOUS_PORTAL_ALLOWED_HOSTS:
        logger.warning(
            "auth: ignoring invalid portal_base_url %r (host %r not in allowlist), using default",
            portal_base_url, host)
        return DEFAULT_NOUS_PORTAL_URL
    return portal_base_url


def _scope_values(raw_scope: Any) -> set[str]:
    # OAuth token responses return a space-separated string; collections are kept for JWT ``scp``
    # claims and older stored fixtures.
    scopes: set[str] = set()
    if isinstance(raw_scope, str):
        scopes.update(part for part in raw_scope.replace(",", " ").split() if part.strip())
    elif isinstance(raw_scope, (list, tuple, set, frozenset)):
        scopes.update(*(_scope_values(item) for item in raw_scope if isinstance(item, str)))
    return scopes


def _nous_jwt_deadline(claims: dict[str, Any], obtained_at: Any = None) -> Optional[float]:
    """When a JWT stops working, on THIS machine's clock (epoch seconds), or None without ``exp``.

    ``exp`` is the issuer's clock. A PC clock running ahead read a fresh 15-minute token as already
    expired and discarded every sign-in (#157720, #148580), so when the token carries ``iat`` and we
    recorded when it arrived (``obtained_at``, local clock) the deadline is arrival + issued lifetime.
    """
    from elnox_cli.auth import _parse_iso_timestamp
    exp, iat = claims.get("exp"), claims.get("iat")
    if not isinstance(exp, (int, float)):
        return None
    received = _parse_iso_timestamp(obtained_at)
    if isinstance(iat, (int, float)) and received is not None and exp > iat:
        return received + (float(exp) - float(iat))
    return float(exp)


def _nous_invoke_jwt_status(
    token: Any, *, scope: Any = None, expires_at: Any = None, obtained_at: Any = None,
    min_ttl_seconds: int = NOUS_INVOKE_JWT_MIN_TTL_SECONDS) -> Optional[str]:
    """Return None when the token can be used for inference, else a reason. *obtained_at* is when
    the token arrived (local clock), so expiry is judged by the token's lifetime, not the clock."""
    from elnox_cli.auth import _is_expiring
    claims = _decode_jwt_claims(token)
    if not claims:
        return "access_token_not_jwt"
    scopes = (_scope_values(scope) | _scope_values(claims.get("scope"))
              | _scope_values(claims.get("scp")))
    if NOUS_INFERENCE_INVOKE_SCOPE not in scopes:
        return "missing_inference_invoke_scope"
    deadline = _nous_jwt_deadline(claims, obtained_at)
    skew = max(0, int(min_ttl_seconds))
    if deadline is not None:
        return "invoke_jwt_expiring" if deadline <= (time.time() + skew) else None
    return "invoke_jwt_expiry_unknown_or_expiring" if _is_expiring(expires_at, skew) else None


def _nous_invoke_jwt_is_usable(
    token: Any, *, scope: Any = None, expires_at: Any = None, obtained_at: Any = None,
    min_ttl_seconds: int = NOUS_INVOKE_JWT_MIN_TTL_SECONDS) -> bool:
    from elnox_cli.auth import _nous_invoke_jwt_status
    return _nous_invoke_jwt_status(
        token, scope=scope, expires_at=expires_at, obtained_at=obtained_at,
        min_ttl_seconds=min_ttl_seconds) is None


def _state_invoke_jwt_status(state: dict[str, Any], token: Any) -> Optional[str]:
    """``_nous_invoke_jwt_status`` for *token* using *state*'s scope / expires_at (patchable)."""
    from elnox_cli.auth import _nous_invoke_jwt_status
    return _nous_invoke_jwt_status(
        token, scope=state.get("scope"), expires_at=state.get("expires_at"),
        obtained_at=state.get("obtained_at"))


def _assert_nous_inference_jwt_usable(state: dict[str, Any], *, access_token: Any = None) -> None:
    token = state.get("access_token") if access_token is None else access_token
    reason = _state_invoke_jwt_status(state, token)
    if reason is not None:
        raise _unusable_invoke_jwt_error(reason)


def _remaining_ttl(expires_at: Any, fallback_expires_in: Any) -> int:
    """Seconds until *expires_at* (ISO), else *fallback_expires_in* coerced to a TTL."""
    from elnox_cli.auth import _coerce_ttl_seconds, _parse_iso_timestamp
    expires_epoch = _parse_iso_timestamp(expires_at)
    if expires_epoch is not None:
        return max(0, int(expires_epoch - time.time()))
    return _coerce_ttl_seconds(fallback_expires_in)


def _nous_jwt_expires_at(
    token: Any, fallback_expires_at: Any = None, obtained_at: Any = None) -> Optional[str]:
    deadline = _nous_jwt_deadline(_decode_jwt_claims(token), obtained_at)
    if deadline is not None:
        with suppress(Exception):
            return datetime.fromtimestamp(deadline, tz=UTC).isoformat()
    return fallback_expires_at if isinstance(fallback_expires_at, str) else None


def _set_nous_agent_key_from_invoke_jwt(
    state: dict[str, Any], *, obtained_at: Optional[str] = None) -> None:
    from elnox_cli.auth import _nonempty_str
    access_token = state.get("access_token")
    if not _nonempty_str(access_token):
        return
    existing_obtained_at = state.get("agent_key_obtained_at")
    if not obtained_at:
        reuse = state.get("agent_key") == access_token and _nonempty_str(existing_obtained_at)
        obtained_at = existing_obtained_at if reuse else (state.get("obtained_at") or datetime.now(UTC).isoformat())
    expires_at = _nous_jwt_expires_at(access_token, state.get("expires_at"), state.get("obtained_at"))
    expires_in = _remaining_ttl(expires_at, state.get("expires_in"))
    if expires_at:
        state["expires_at"] = expires_at
        state["expires_in"] = expires_in
    state.update(
        agent_key=access_token, agent_key_id=None, agent_key_expires_at=expires_at,
        agent_key_expires_in=expires_in, agent_key_reused=False, agent_key_obtained_at=obtained_at)


def _select_nous_invoke_jwt(
    state: dict[str, Any], *, access_token: Any = None, sequence_id: Optional[str] = None) -> None:
    from elnox_cli.auth import _nonempty_str
    if _nonempty_str(access_token):
        state["access_token"] = access_token
    _set_nous_agent_key_from_invoke_jwt(state)
    logger.debug("Nous inference auth: using NAS invoke JWT")
    _oauth_trace(
        "nous_invoke_jwt_selected", sequence_id=sequence_id,
        access_token_fp=_token_fingerprint(state.get("access_token")))


# Derived from expires_at/JWT exp and tick down between reads; persisting only these changes makes
# auth.json noisy and defeats the mtime-keyed auth-status cache.
_NOUS_EFFECTIVE_STATE_IGNORED_KEYS = frozenset({"expires_in", "agent_key_expires_in"})


def _nous_effective_provider_state(state: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in state.items() if k not in _NOUS_EFFECTIVE_STATE_IGNORED_KEYS}


NOUS_SHARED_STORE_FILENAME = "nous_auth.json"
_nous_shared_lock_holder = threading.local()


def _nous_shared_auth_dir() -> Path:
    """Directory of the shared Nous token store: ``ELNOX_SHARED_AUTH_DIR`` or ``<root>/shared/``.

    Outside any named profile so all profiles share it (``elnox --profile X auth add nous --type
    oauth`` one-tap imports it). Written on login AND every runtime refresh so the refresh_token
    stays current across profiles; a stale token just falls back to device-code.
    """
    override = os.getenv("ELNOX_SHARED_AUTH_DIR", "").strip()
    if override:
        return Path(override).expanduser()
    from elnox_constants import get_default_elnox_root
    return get_default_elnox_root() / "shared"


def _nous_shared_store_path() -> Path:
    path = _nous_shared_auth_dir() / NOUS_SHARED_STORE_FILENAME
    # Seat belt (mirrors the _auth_file_path() guard): under pytest, refuse a path under the real
    # user's Elnox root so a test that forgot ELNOX_SHARED_AUTH_DIR fails loudly instead of
    # corrupting cross-profile state.
    if os.environ.get("PYTEST_CURRENT_TEST"):
        from elnox_constants import get_default_elnox_root
        real_home_shared = (
            get_default_elnox_root() / "shared" / NOUS_SHARED_STORE_FILENAME).resolve(strict=False)
        try:
            resolved = path.resolve(strict=False)
        except Exception:
            resolved = path
        if resolved == real_home_shared:
            raise RuntimeError(
                f"Refusing to touch real user shared Nous auth store during test run: "
                f"{path}. Set ELNOX_SHARED_AUTH_DIR to a tmp_path in your test fixture.")
    return path


@contextmanager
def _nous_shared_store_lock(timeout_seconds: float = AUTH_LOCK_TIMEOUT_SECONDS):
    """Cross-profile lock for the shared Nous OAuth store.

    Lock ordering invariant: if both this and ``_auth_store_lock`` need to be held, acquire
    ``_auth_store_lock`` FIRST. All runtime refresh paths follow this order.
    """
    from elnox_cli.auth import _file_lock
    try:
        lock_path = _nous_shared_store_path().with_suffix(".lock")
    except RuntimeError:
        yield  # No ELNOX_HOME yet (pre-setup): fall through without locking.
        return
    with _file_lock(
        lock_path, _nous_shared_lock_holder, timeout_seconds,
        f"Timed out waiting for shared Nous auth lock ({lock_path})"):
        yield


def _shared_lock_timeout(timeout_seconds: float) -> float:
    return max(timeout_seconds + 5.0, AUTH_LOCK_TIMEOUT_SECONDS)


# OAuth fields mirrored between a profile's Nous state and the shared cross-profile store.
_NOUS_SHARED_STATE_KEYS = (
    "access_token", "refresh_token", "token_type", "scope", "client_id", "portal_base_url",
    "inference_base_url", "obtained_at", "expires_at",
    # The device-code grant's own approval time; rotates with the grant, never with the token.
    "grant_obtained_at",
    # The Portal's refresh-session horizon from the last token response.
    "refresh_expires_at",
    # Guest (``auth_method: anonymous``) identity: the ``anon_`` credential is the refresh material.
    "auth_method", "account_tier", "anon_token", "user_id", "org_id")
# Shared-store key: an account's latest refresh, kept beside a different identity the store holds.
_SHARED_RENEWAL_KEY = "renewal"


def _nous_state_order(a: dict[str, Any], b: dict[str, Any]) -> Optional[int]:
    """1 when *a* holds the later-ISSUED token pair than *b*, -1 the earlier, 0 tied, None unstamped.

    The forked-grant heal's ordering (``auth_oauth_grants.oauth_pair_order``): JWT ``iat``, then
    ``obtained_at`` (which also breaks an equal whole-second ``iat``); expiry only orders states
    lacking an issue stamp, since a later rotation can carry a shorter TTL.
    A side stamped only by expiry against one stamped only by issue time is a tie (no adopt, no
    push); JWT states carry both claims, so they always order.
    """
    from elnox_cli.auth_oauth_grants import oauth_pair_order
    return oauth_pair_order(a, b)


def _same_known_nous_identity(a: dict[str, Any], b: dict[str, Any]) -> bool:
    """True when *a* and *b* are provably the same identity. An account whose access token carries no
    JWT ``sub`` is UNKNOWN, never "the same" as another unknown one."""
    identity = _nous_identity(a)
    return identity[1] not in (None, "") and identity == _nous_identity(b)


def _merge_shared_nous_oauth_state(state: dict[str, Any]) -> bool:
    """Adopt the shared store's OAuth tokens into a profile-local Nous state when they are NEWER.

    An older shared copy (a failed shared write after this profile refreshed) never overwrites the
    profile: its refresh token is already redeemed, and replaying it trips the Portal's reuse
    detection (forced re-login). When the profile is the newer one it is pushed to the shared
    store instead, so sibling profiles stop reading the stale copy. Caller holds the shared lock.
    """
    from elnox_cli.auth import _nonempty_str, _read_shared_nous_state
    shared = _read_shared_nous_state() or {}
    renewed = shared.get(_SHARED_RENEWAL_KEY)
    if isinstance(renewed, dict) and _nous_identity(renewed) == _nous_identity(state):
        shared = renewed
    shared_refresh = shared.get("refresh_token")
    if not _nonempty_str(shared_refresh):
        return False  # a free-tier identity has no refresh token; nothing to merge into an OAuth state
    refresh_changed = shared_refresh.strip() != str(state.get("refresh_token") or "").strip()
    order = _nous_state_order(shared, state)
    # A quarantined profile has no access token, so its identity reads as unknown: it must still
    # recover from a sibling's re-login (ca6513542d5), so an empty profile adopts on order alone.
    known_same = _same_known_nous_identity(shared, state)
    same = known_same or not _nonempty_str(state.get("access_token"))
    # Unstamped on both sides: no evidence either way, keep the legacy "a different token wins".
    # Never across identities: a profile signed in as one account keeps it (profiles are islands).
    if not (same and (order == 1 or (order is None and refresh_changed))):
        if order == -1 and refresh_changed and known_same:
            _oauth_trace(
                "nous_shared_store_older_than_profile",
                shared_refresh_token_fp=_token_fingerprint(shared_refresh),
                refresh_token_fp=_token_fingerprint(state.get("refresh_token")))
            _write_shared_nous_state(state, renewal=True)
        return False
    # A copy without expiry metadata keeps this profile's only when it rotates the SAME grant: a
    # sibling's new approval is a new grant, and inheriting the old one's deadline warns it expires.
    same_grant = _same_nous_grant(shared, state)
    for key in _NOUS_SHARED_STATE_KEYS:
        value = shared.get(key)
        if value not in {None, ""}:
            state[key] = value
        elif key in _NOUS_GRANT_EXPIRY_KEYS and not same_grant:
            state.pop(key, None)
    return True


#: Per-grant expiry metadata: true of one Portal approval, never of a later one.
_NOUS_GRANT_EXPIRY_KEYS = frozenset({"grant_obtained_at", "refresh_expires_at"})


def _same_nous_grant(a: dict[str, Any], b: dict[str, Any]) -> bool:
    """True when *a* and *b* are provably rotations of one Portal grant: the access token's ``sid``
    (the refresh session, stable across rotation, new on every approval) is known and equal."""
    sid = _decode_jwt_claims(a.get("access_token")).get("sid")
    return sid not in (None, "") and sid == _decode_jwt_claims(b.get("access_token")).get("sid")


def _nous_shared_shape(src: dict[str, Any]) -> dict[str, Any]:
    """The defaulted OAuth core (tokens + routing + expiry) shared across profiles."""
    return {
        "access_token": src.get("access_token"), "refresh_token": src.get("refresh_token"),
        "token_type": src.get("token_type") or "Bearer",
        "scope": src.get("scope") or DEFAULT_NOUS_SCOPE,
        "client_id": src.get("client_id") or DEFAULT_NOUS_CLIENT_ID,
        "portal_base_url": src.get("portal_base_url") or DEFAULT_NOUS_PORTAL_URL,
        # A guest's route defaults to the welcome host: the paid host cross-refuses its JWT.
        "inference_base_url": src.get("inference_base_url") or (
            DEFAULT_NOUS_WELCOME_URL if src.get("auth_method") == "anonymous" else DEFAULT_NOUS_INFERENCE_URL),
        "obtained_at": src.get("obtained_at"), "expires_at": src.get("expires_at"),
        # WELCOME_CLAIM_FLAG travels too: an adopted connector guest that lost it would read as pre-trial.
        **{k: src[k] for k in ("grant_obtained_at", "refresh_expires_at", "auth_method", "account_tier",
                               "anon_token", "user_id", "org_id", "connectors_token",
                               WELCOME_CLAIM_FLAG)
           if src.get(k) not in (None, "")}}


def _nous_identity(state: dict[str, Any]) -> tuple[str, Any]:
    """Who a Nous state is: the guest's ``anon_`` credential, else the account's JWT subject (which,
    unlike the refresh token, survives a refresh)."""
    from elnox_cli.anon_auth import is_guest_state
    if is_guest_state(state):
        return "guest", state.get("anon_token")
    return "account", _decode_jwt_claims(state.get("access_token")).get("sub")


def _shared_copy_is_newer(held: Optional[dict[str, Any]], state: dict[str, Any], *, same: bool) -> bool:
    """True when the shared store already holds a NEWER copy of *state*'s account (a renewal never
    rolls it back to an older, possibly already-redeemed refresh token)."""
    from elnox_cli.anon_auth import is_guest_state
    if held is None or is_guest_state(state):
        return False
    copy = held if same else held.get(_SHARED_RENEWAL_KEY)
    if not isinstance(copy, dict) or not _same_known_nous_identity(copy, state):
        return False
    return _nous_state_order(copy, state) == 1


def _write_shared_nous_state(state: dict[str, Any], *, renewal: bool) -> None:
    """Persist a minimal copy of the Nous OAuth state to the shared store.

    The store holds one identity, which profiles adopt or import. Only a sign-in (or a mint) changes
    it, so only a sign-in can replace a guest there. A *renewal* (a token refresh) of another
    identity is kept beside it under ``renewal``: siblings on that account read their next
    single-use refresh token from there (``_merge_shared_nous_oauth_state``).
    Best-effort: failures are logged and swallowed; per-profile auth.json stays the source of truth.
    """
    from elnox_cli.auth import _nonempty_str, _save_private_json
    refresh_token = state.get("refresh_token")
    # Nothing worth sharing without refresh material: an OAuth refresh_token (with its access token),
    # or a guest's anon_ credential, which is the whole identity and may not have been exchanged yet.
    is_guest = _nonempty_str(state.get("anon_token"))
    if not is_guest and not (_nonempty_str(refresh_token) and _nonempty_str(state.get("access_token"))):
        return
    shared = {
        "_schema": 1, **_nous_shared_shape(state),
        "updated_at": datetime.now(UTC).isoformat()}
    try:
        with _nous_shared_store_lock():
            path = _nous_shared_store_path()
            held = _read_shared_nous_state()
            same = held is not None and _nous_identity(held) == _nous_identity(state)
            if renewal and _shared_copy_is_newer(held, state, same=same):
                _oauth_trace(
                    "nous_shared_store_write_skipped_older", path=str(path),
                    refresh_token_fp=_token_fingerprint(refresh_token))
                return
            if renewal and held is not None and not same:
                shared = {**held, _SHARED_RENEWAL_KEY: _nous_shared_shape(state)}
            else:
                if same and _SHARED_RENEWAL_KEY in held:
                    shared[_SHARED_RENEWAL_KEY] = held[_SHARED_RENEWAL_KEY]
            _save_private_json(path, shared, sort_keys=True)
        _oauth_trace(
            "nous_shared_store_written", path=str(path),
            refresh_token_fp=_token_fingerprint(refresh_token))
    except Exception as exc:
        # WARNING, not DEBUG: a store that is never written leaves every profile on its own
        # rotating refresh token, and siblings then revoke each other with no trace in the logs.
        logger.warning("Failed to write shared Nous auth store: %s", exc)


def _read_shared_nous_state() -> Optional[dict[str, Any]]:
    """Shared Nous OAuth state when present and well-formed, else None.

    None (missing / unreadable / malformed / lacking tokens) means "fall through to device-code".
    """
    from elnox_cli.auth import _nonempty_str
    try:
        path = _nous_shared_store_path()
    except RuntimeError:
        return None  # Test seat belt tripped — treat as missing
    if not path.is_file():
        return None
    try:
        payload = json.loads(read_store_text(path))
    except (OSError, ValueError) as exc:
        logger.debug("Shared Nous auth store at %s is unreadable: %s", path, exc)
        return None
    if not isinstance(payload, dict):
        return None
    has_tokens = _nonempty_str(payload.get("anon_token")) or (
        _nonempty_str(payload.get("access_token")) and _nonempty_str(payload.get("refresh_token")))
    return payload if has_tokens else None


def _clear_shared_nous_state(reason: str) -> None:
    """Remove the shared Nous OAuth store after a terminal token failure."""
    try:
        with _nous_shared_store_lock():
            _nous_shared_store_path().unlink(missing_ok=True)
        _oauth_trace("nous_shared_store_cleared", reason=reason)
    except Exception as exc:
        logger.debug("Failed to clear shared Nous auth store: %s", exc)


def _quarantine_forensics(state: dict[str, Any], error: AuthError, reason: str) -> dict[str, Any]:
    """Redaction-safe forensic record for a quarantine: fingerprints, sizes and booleans only.

    NEVER include a raw token/agent_key (credential-shaped literals get corrupted in logs). The
    12-char SHA-256 prefix correlates to NAS's refreshTokenHash without leaking the secret;
    provenance is client_id + agent_key_id (Nous state has no session_id).
    """
    from elnox_cli.auth import _auth_file_path
    forensic: dict[str, Any] = {
        "reason": reason, "error_code": error.code, "client_id": state.get("client_id"),
        "agent_key_id": state.get("agent_key_id"),
        "refresh_token_fp": _token_fingerprint(state.get("refresh_token"))}
    # On-disk integrity of the auth store at the moment of quarantine.
    try:
        auth_path = _auth_file_path()
        forensic["auth_json_path"] = str(auth_path)
        try:
            st = os.stat(auth_path)
            forensic.update(
                auth_json_size=st.st_size, auth_json_mtime=st.st_mtime, auth_json_exists=True)
        except FileNotFoundError:
            forensic["auth_json_exists"] = False
    except Exception as exc:  # pragma: no cover - never let logging break quarantine
        forensic["auth_json_stat_error"] = repr(exc)
    # Was the token already past its own expiry when it was rejected?
    already_expired: Optional[bool] = None
    expires_at_raw = state.get("expires_at")
    if isinstance(expires_at_raw, str) and expires_at_raw:
        try:
            parsed = datetime.fromisoformat(expires_at_raw)
            already_expired = (parsed.replace(tzinfo=parsed.tzinfo or UTC)
                               < datetime.now(UTC))
        except ValueError:
            already_expired = None
    forensic["token_already_expired"] = already_expired
    return forensic


def _quarantine_nous_oauth_state(state: dict[str, Any], error: AuthError, *, reason: str) -> None:
    """Keep routing metadata but remove dead OAuth material so it is not replayed.

    Only for terminal errors (``*_refresh_failed`` = HTTP 400/401/403 invalid_grant / revoked /
    refresh_token_reused; ``*_auth_missing_refresh_token``), all ``relogin_required=True`` —
    transient 429/5xx never quarantine.
    """
    from elnox_cli.auth import (
        _FLAT_OAUTH_TOKEN_KEYS, _last_auth_error_marker)
    # Forensics BEFORE clearing token material: a hosted agent quarantined here is otherwise only
    # visible as a later "No access token found" WARNING, too late to root-cause. Managed log
    # drains may be WARNING-only, so this MUST be logger.warning.
    logger.warning(
        "Nous OAuth state quarantined (terminal auth death): %s",
        json.dumps(_quarantine_forensics(state, error, reason), sort_keys=True, ensure_ascii=False))
    for key in (*_FLAT_OAUTH_TOKEN_KEYS, *_NOUS_EMPTY_AGENT_KEY_FIELDS):
        state.pop(key, None)
    state["last_auth_error"] = _last_auth_error_marker("nous", error, reason=reason)
    _clear_shared_nous_state(reason)


def _quarantine_nous_pool_entries(
    auth_store: dict[str, Any], error: AuthError, *, reason: str) -> bool:
    """Remove singleton-seeded Nous pool entries that contain dead OAuth state."""
    entries = _pool_entries(auth_store, "nous")
    if entries is None:
        return False
    singleton_sources = {NOUS_DEVICE_CODE_SOURCE, f"manual:{NOUS_DEVICE_CODE_SOURCE}"}
    retained = [
        e for e in entries if not (isinstance(e, dict) and e.get("source") in singleton_sources)]
    removed = len(retained) != len(entries)
    if removed:
        auth_store["credential_pool"]["nous"] = retained
        _oauth_trace("nous_pool_device_code_quarantined", reason=reason, error_code=error.code)
    return removed


def _empty_nous_auth_status() -> dict[str, Any]:
    return {
        "logged_in": False, "portal_base_url": None, "inference_base_url": None,
        "access_expires_at": None, "agent_key_expires_at": None, "has_refresh_token": False,
        "inference_credential_present": False, "credential_source": None}


def _snapshot_nous_pool_status() -> dict[str, Any]:
    """Best-effort status from the credential pool.

    Fallback only: the auth-store provider state is authoritative.
    """
    from elnox_cli.auth import _parse_iso_timestamp
    try:
        from agent.credential_pool import load_pool
        pool = load_pool("nous")
        # A guest's row is not a Portal login: without its trial stamp in auth.json it runs nothing.
        entries = [e for e in pool.entries() if getattr(e, "auth_method", None) != "anonymous"] if (
            pool and pool.has_credentials()) else []
        if not entries:
            return _empty_nous_auth_status()
        entry = max(entries, key=lambda e: (
            _parse_iso_timestamp(getattr(e, "agent_key_expires_at", None)) or 0.0,
            _parse_iso_timestamp(getattr(e, "expires_at", None)) or 0.0,
            -int(getattr(e, "priority", 0) or 0)))
        attr = lambda name, default=None: getattr(entry, name, default)
        if not attr("runtime_api_key"):
            return _empty_nous_auth_status()
        access_token, refresh_token = attr("access_token"), attr("refresh_token")
        auth_type = str(attr("auth_type", "") or "").strip().lower()
        is_portal_oauth = bool(access_token) and (
            auth_type.startswith("oauth") or bool(refresh_token))
        label = attr("label", "unknown")
        return {
            "logged_in": is_portal_oauth,
            "portal_base_url": (
                (attr("portal_base_url") or DEFAULT_NOUS_PORTAL_URL) if is_portal_oauth else None),
            "inference_base_url": (
                attr("inference_base_url") or attr("runtime_base_url") or attr("base_url")),
            "access_token": access_token if is_portal_oauth else None,
            "access_expires_at": attr("expires_at"),
            "agent_key_expires_at": attr("agent_key_expires_at"),
            "has_refresh_token": bool(refresh_token), "inference_credential_present": True,
            "credential_source": f"pool:{label}", "source": f"pool:{label}"}
    except Exception:
        return _empty_nous_auth_status()


def _nous_status_from_state(
    state: dict[str, Any], *, logged_in: bool, source: str) -> dict[str, Any]:
    """Auth-store-backed Nous status snapshot (shared by the live and refresh-free variants)."""
    from elnox_cli.anon_auth import is_guest_state
    access_token = state.get("access_token")
    account_tier = state.get("account_tier")
    return {
        "logged_in": logged_in, "portal_base_url": state.get("portal_base_url"),
        "inference_base_url": state.get("inference_base_url"),
        "access_expires_at": state.get("expires_at"),
        "agent_key_expires_at": state.get("agent_key_expires_at"),
        "has_refresh_token": bool(state.get("refresh_token")), "access_token": access_token,
        "inference_credential_present": bool(access_token or state.get("agent_key")),
        "credential_source": "auth_store", "source": source,
        # Free tier: display surfaces render it with the free-tier copy, never as an account login.
        "account_tier": account_tier if isinstance(account_tier, str) else None,
        "free_tier": is_guest_state(state)}


def _terminal_quarantine_marker(state: dict[str, Any]) -> Optional[dict[str, Any]]:
    """The persisted ``last_auth_error`` when it is a terminal quarantine with no credential left.

    Only terminal while there is no usable credential: if a later login repopulated tokens the stale
    marker must not keep reporting terminal.
    """
    last_err = state.get("last_auth_error")
    if (isinstance(last_err, dict) and last_err.get("relogin_required")
            and not (state.get("access_token") or state.get("refresh_token"))):
        return last_err
    return None


def get_nous_auth_status_local() -> dict[str, Any]:
    """Refresh-free Nous auth snapshot for read-only display surfaces.

    ``logged_in`` = usable invoke JWT, or a refresh token not terminally quarantined — not proof
    the server still accepts it.
    """
    from elnox_cli.anon_auth import guest_without_free_tier
    from elnox_cli.auth import get_provider_auth_state
    try:
        state = get_provider_auth_state("nous")
    except Exception:
        state = None
    if not state or guest_without_free_tier(state):
        return _snapshot_nous_pool_status()
    jwt_reason = _state_invoke_jwt_status(state, state.get("access_token"))
    last_err = _terminal_quarantine_marker(state)
    logged_in = (jwt_reason is None) or (bool(state.get("refresh_token")) and last_err is None)
    status = _nous_status_from_state(state, logged_in=logged_in, source="auth_store_local")
    _apply_nous_grant_expiry(status, state)
    if last_err is not None:
        status.update(
            relogin_required=True, error_code=last_err.get("code"),
            error=last_err.get("message") or "re-login required")
    return status


# Enum values reported on the dashboard /api/status as ``nous_session_valid``. NAS's health sweep
# re-mints the bootstrap session ONLY on "terminal"; "valid" and "unknown" are no-ops. Keep this
# set small and stable — NAS parses it permissively, so new members are non-breaking but rare.
NOUS_SESSION_VALID = "valid"
NOUS_SESSION_TERMINAL = "terminal"
NOUS_SESSION_UNKNOWN = "unknown"


def get_nous_session_validity() -> str:
    """Classify the Nous bootstrap session for the dashboard /api/status probe.

    Local auth-store state only; polled frequently, so it never resolves or refreshes. ANTI-FLAP:
    only a *terminal* failure maps to "terminal" — a rotation blip, network error, or expiring
    token must NOT (that would trigger a spurious NAS re-mint on a healthy box).
    """
    from elnox_cli.auth import get_provider_auth_state
    try:
        state = get_provider_auth_state("nous")
    except Exception:
        state = None
    if not state:
        return NOUS_SESSION_UNKNOWN
    # The persisted quarantine marker (`last_auth_error.relogin_required=True`, written when the
    # refresh path clears dead tokens) is the strongest, most stable terminal signal — report
    # "terminal" even after the in-memory AuthError is long gone.
    if _terminal_quarantine_marker(state) is not None:
        return NOUS_SESSION_TERMINAL
    if _state_invoke_jwt_status(state, state.get("access_token")) is None:
        return NOUS_SESSION_VALID
    # Missing, malformed, expired, or merely expiring credentials are not proof of a terminal
    # session. Runtime paths own refreshes; the health endpoint stays side-effect free.
    return NOUS_SESSION_UNKNOWN


def _pool_first_oauth_status(
    provider_id: str, *, is_expiring: Callable[[str, int], bool], auth_mode: str,
    resolve: Callable[[], dict[str, Any]],
    on_pool_miss: Optional[Callable[[], Optional[dict[str, Any]]]] = None) -> dict[str, Any]:
    """Status snapshot for a store-backed OAuth provider (Codex, xAI).

    Pool first (where `elnox auth` / `elnox model` store device_code tokens), then
    *on_pool_miss* for a pool-derived degraded status, then the legacy state via *resolve*.

    The pool read is an observation (``peek``), not a lease: ``select()`` refreshes an expiring
    single-use token and, when that speculative POST fails transiently, benches the entry with a
    persisted cooldown — every credential-gated listing (``/model`` picker, doctor) then shows the
    provider as unconfigured while the runtime resolver still serves it. Refreshing stays with the
    runtime resolver reached through *resolve*, whose failures persist nothing.
    """
    from elnox_cli.auth import _auth_file_path
    try:
        from agent.credential_pool import load_pool
        pool = load_pool(provider_id)
        if pool and pool.has_credentials():
            entry = pool.peek()
            if entry is not None:
                api_key = (
                    getattr(entry, "runtime_api_key", None) or getattr(entry, "access_token", ""))
                if api_key and not is_expiring(api_key, 0):
                    return {
                        "logged_in": True, "auth_store": str(_auth_file_path()),
                        "last_refresh": getattr(entry, "last_refresh", None),
                        "auth_mode": auth_mode,
                        "source": f"pool:{getattr(entry, 'label', 'unknown')}", "api_key": api_key,
                        # The host this entry's key belongs to, so a caller never pairs it with
                        # another provider default (#121486).
                        "base_url": str(getattr(entry, "runtime_base_url", None)
                                        or getattr(entry, "base_url", None) or "").rstrip("/")}
            if on_pool_miss is not None and (degraded := on_pool_miss()):
                return degraded
    except Exception:
        pass
    try:
        creds = resolve()
        return {
            "logged_in": True, "auth_store": str(_auth_file_path()),
            "last_refresh": creds.get("last_refresh"),
            "auth_mode": creds.get("auth_mode"), "source": creds.get("source"),
            "api_key": creds.get("api_key"), "base_url": creds.get("base_url") or ""}
    except AuthError as exc:
        return {"logged_in": False, "auth_store": str(_auth_file_path()), "error": str(exc)}



