"""``free_tier.status`` / ``free_tier.ack_notice`` (pull) and the free-tier branch of ``billing.state``,
driven through the registered RPC handlers against a claimed welcome trial on the desktop's local
backend (the fake account service in ``tests.elnox_cli.anon_portal``)."""

from __future__ import annotations

import pytest

import tui_gateway.server as srv
from elnox_cli import anon_auth
from elnox_cli.auth import _load_auth_store
from tests.elnox_cli.anon_portal import as_local_desktop_backend, claimed_trial, install_portal


def _call(method: str, params: dict | None = None) -> dict:
    return srv._methods[method](1, params or {})["result"]


@pytest.fixture
def nas(tmp_path, monkeypatch):
    """The fake account service, read on the desktop's local backend of a first install."""
    fake = install_portal(monkeypatch, tmp_path)
    as_local_desktop_backend(monkeypatch)
    return fake


@pytest.fixture
def guest(nas, monkeypatch):
    """A guest that claimed the welcome trial."""
    return claimed_trial(monkeypatch)


def _set_guest_off():
    from elnox_constants import get_elnox_home
    (get_elnox_home() / "config.yaml").write_text("nous:\n  guest: false\n", encoding="utf-8")


def test_status_is_pull_from_local_state_and_ack_persists_on_the_identity(guest, monkeypatch):
    status = _call("free_tier.status")
    assert status == {"has_guest": True, "enabled": True, "available": True, "notice_pending": True,
                      "model": "nous/welcome", "label": anon_auth.FREE_TIER_LABEL}

    assert _call("free_tier.ack_notice") == {"acked": True}
    assert _call("free_tier.status")["notice_pending"] is False
    assert _load_auth_store()["providers"]["nous"][anon_auth.GUEST_NOTICE_FLAG] is True

    # nous.guest: false -> the identity exists but carries nothing; no notice either.
    _set_guest_off()
    status = _call("free_tier.status")
    assert status["has_guest"] is True and status["enabled"] is False
    assert status["available"] is False and status["notice_pending"] is False


def test_billing_state_answers_the_free_tier_locally(guest, monkeypatch):
    import agent.billing_view as bv
    monkeypatch.setattr(bv, "build_billing_state", lambda *a, **kw: pytest.fail("free tier must not call the portal"))
    res = _call("billing.state")
    assert res["ok"] is True and res["logged_in"] is False
    assert res["free_tier_account"] is True and res["free_tier_model"] == "nous/welcome"
    assert res["usage"] == {"available": False}

    _set_guest_off()
    monkeypatch.setattr(bv, "build_billing_state", lambda *a, **kw: bv.BillingState(logged_in=False))
    res = _call("billing.state")
    assert res["free_tier_account"] is False and res["free_tier_model"] is None


def test_status_without_an_identity_is_a_pure_read(nas):
    """Polling status does not create a guest or advertise a new trial."""
    status = _call("free_tier.status")
    assert status["has_guest"] is False and status["available"] is False and status["enabled"] is False
    assert nas.calls == []


