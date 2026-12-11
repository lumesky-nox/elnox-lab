"""Tests for normalized Nous Portal account entitlement helpers."""

from __future__ import annotations

import base64
import json
import time
from typing import Any

import pytest

from elnox_cli.nous_account import (
    NousPaidServiceAccessInfo,
    NousPortalAccountInfo,
    format_nous_portal_entitlement_message,
    get_nous_portal_account_info,
    nous_portal_topup_url,
    reset_nous_portal_account_info_cache,
)


def _jwt(claims: dict[str, Any]) -> str:
    def _part(payload: dict[str, Any]) -> str:
        raw = json.dumps(payload, separators=(",", ":")).encode()
        return base64.urlsafe_b64encode(raw).decode().rstrip("=")

    return f"{_part({'alg': 'none', 'typ': 'JWT'})}.{_part(claims)}.sig"


def _state(token: str) -> dict[str, Any]:
    return {
        "access_token": token,
        "portal_base_url": "https://portal.example.test",
        "client_id": "hermes-cli",
    }


def _account_payload(
    *,
    allowed: bool,
    subscription: dict[str, Any] | None,
    subscription_credits: float,
    purchased_credits: float,
    member_spend_cap_exceeded: bool | None = None,
    member_spend_cap_usd: float | str | None = None,
    member_spend_usd: float | str | None = None,
    member_spend_cap_remaining_usd: float | str | None = None,
) -> dict[str, Any]:
    psa: dict[str, Any] = {
        "allowed": allowed,
        "paid_access": allowed,
        "reason": "usable_credits" if allowed else "no_usable_credits",
        "organisation_id": "org_123",
        "effective_at_ms": 123456789,
        "has_active_subscription": subscription is not None,
        "active_subscription_is_paid": bool(
            subscription and subscription.get("monthly_charge", 0) > 0
        ),
        "subscription_tier": subscription.get("tier") if subscription else None,
        "subscription_monthly_charge": (
            subscription.get("monthly_charge") if subscription else None
        ),
        "subscription_credits_remaining": subscription_credits,
        "purchased_credits_remaining": purchased_credits,
        "total_usable_credits": subscription_credits + purchased_credits,
    }
    if member_spend_cap_exceeded is not None:
        psa["member_spend_cap_exceeded"] = member_spend_cap_exceeded
        psa["reason"] = "member_spend_cap_exceeded"
    if member_spend_cap_usd is not None:
        psa["member_spend_cap_usd"] = member_spend_cap_usd
    if member_spend_usd is not None:
        psa["member_spend_usd"] = member_spend_usd
    if member_spend_cap_remaining_usd is not None:
        psa["member_spend_cap_remaining_usd"] = member_spend_cap_remaining_usd
    return {
        "user": {
            "email": "alice@example.test",
            "privy_did": "did:privy:alice",
        },
        "organisation": {
            "id": "org_123",
        },
        "subscription": subscription,
        "purchased_credits_remaining": purchased_credits,
        "paid_service_access": psa,
    }


@pytest.fixture(autouse=True)
def _reset_cache():
    reset_nous_portal_account_info_cache()
    yield
    reset_nous_portal_account_info_cache()






def test_no_oauth_token_reports_inference_key_present(monkeypatch):
    monkeypatch.setattr("elnox_cli.auth.get_provider_auth_state", lambda provider: {})

    class _Entry:
        label = "manual-nous"
        access_token = ""
        agent_key = "opaque-runtime-key"
        agent_key_expires_at = "2099-01-01T00:00:00+00:00"
        expires_at = None
        inference_base_url = "https://inference.example.test/v1"
        base_url = "https://inference.example.test/v1"
        priority = 0

        @property
        def runtime_api_key(self):
            return self.agent_key

        @property
        def runtime_base_url(self):
            return self.inference_base_url

    class _Pool:
        def has_credentials(self):
            return True

        def entries(self):
            return [_Entry()]

    monkeypatch.setattr("agent.credential_pool.load_pool", lambda provider: _Pool())

    info = get_nous_portal_account_info()

    assert info.logged_in is False
    assert info.source == "inference_key"
    assert info.inference_credential_present is True
    assert info.credential_source == "pool:manual-nous"
    assert info.paid_service_access is None


