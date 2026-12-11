"""Nous free tier core: identity lifecycle, token-acquisition seam, routing pin, opt-out.

Behaviour contracts on the public seams (``ensure_portal_identity``, ``resolve_provider``,
``resolve_runtime_provider``, ``normalize_model_for_provider``), driven through a fake portal so
the wire contract is exercised, never mocked away.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

import pytest

from elnox_cli import anon_auth
from elnox_cli.auth import _load_auth_store, resolve_provider
from tests.elnox_cli.anon_portal import PORTAL, WELCOME, claimed_trial, install_portal, make_jwt as _jwt, off_local_desktop


@pytest.fixture
def portal(monkeypatch, tmp_path):
    return install_portal(monkeypatch, tmp_path)


def _write_config(monkeypatch, **nous):
    home = Path(os.environ["ELNOX_HOME"])
    (home / "config.yaml").write_text("nous:\n" + "".join(f"  {k}: {str(v).lower()}\n" for k, v in nous.items()))
    from elnox_cli import config as cfg_mod
    for attr in ("_config_cache", "_cached_config"):
        if hasattr(cfg_mod, attr):
            monkeypatch.setattr(cfg_mod, attr, None, raising=False)


def _shared_store(tmp_path) -> dict:
    p = tmp_path / "shared-store" / "nous_auth.json"
    return json.loads(p.read_text()) if p.exists() else {}


class TestIdentityLifecycle:




    def test_a_claimed_trial_carries_inference_on_every_surface(self, portal, monkeypatch):
        claimed_trial(monkeypatch)
        off_local_desktop(monkeypatch)     # a CLI shell beside the desktop
        assert anon_auth.free_inference_active() is True
        assert resolve_provider("auto") == "nous"


class TestExplicitProvision:
    """``ensure_portal_identity(explicit=True)`` is the creator under both the welcome-trial claim and
    the connectors path. It mints once; every later caller adopts that identity through the shared
    store, so two callers never create two identities. ``nous.guest: false`` still wins."""





class TestResolverIsUnchanged:
    def test_guest_is_last_resort_and_explicit_key_wins(self, portal, monkeypatch):
        claimed_trial(monkeypatch)
        assert resolve_provider("auto") == "nous"
        monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test")
        assert resolve_provider("auto") == "openrouter"

    def test_runtime_routes_to_welcome_host(self, portal, monkeypatch):
        claimed_trial(monkeypatch)
        from elnox_cli.runtime_provider import resolve_runtime_provider
        runtime = resolve_runtime_provider()
        assert runtime["provider"] == "nous"
        assert runtime["base_url"].rstrip("/") == WELCOME
        assert runtime["api_key"]


class TestRouteFallback:
    """A guest never falls back to the paid host: the gateway cross-refuses an anonymous JWT there."""

    def test_exchange_without_inference_url_routes_to_welcome_literal(self, portal, monkeypatch):
        portal.inference_base_url = None
        claimed_trial(monkeypatch)
        from elnox_cli.runtime_provider import resolve_runtime_provider
        runtime = resolve_runtime_provider()
        assert runtime["base_url"].rstrip("/") == WELCOME
        state = _load_auth_store()["providers"]["nous"]
        assert state["inference_base_url"].rstrip("/") == WELCOME

    def test_disallowed_inference_host_heals_to_welcome_literal(self, portal, monkeypatch):
        portal.inference_base_url = "https://welcome-api.staging-nousresearch.com/v1"
        claimed_trial(monkeypatch)
        from elnox_cli.runtime_provider import resolve_runtime_provider
        runtime = resolve_runtime_provider()
        assert runtime["base_url"].rstrip("/") == WELCOME

    def test_guest_state_without_url_never_resolves_to_the_paid_host(self, portal):
        from elnox_cli.auth_nous import _nous_effective_routing
        guest = {"auth_method": "anonymous", "anon_token": "anon_x"}
        _portal, stored, effective, _client = _nous_effective_routing(guest)
        assert stored.rstrip("/") == WELCOME and effective.rstrip("/") == WELCOME
        _portal, stored, _effective, _client = _nous_effective_routing({"refresh_token": "r"})
        assert stored.rstrip("/") == "https://inference-api.nousresearch.com/v1"

    def test_shared_store_shape_keeps_a_guest_on_the_welcome_host(self, portal):
        from elnox_cli.auth_nous import _nous_shared_shape
        shape = _nous_shared_shape({"auth_method": "anonymous", "anon_token": "anon_x"})
        assert shape["inference_base_url"].rstrip("/") == WELCOME


class TestTokenAcquisitionSeam:
    def test_expired_guest_jwt_reexchanges_and_never_hits_oauth_token(self, portal, monkeypatch):
        claimed_trial(monkeypatch)
        from elnox_cli.auth import _auth_store_lock, _save_auth_store
        with _auth_store_lock():
            store = _load_auth_store()
            store["providers"]["nous"]["access_token"] = _jwt(exp=int(time.time()) - 10)
            store["providers"]["nous"]["expires_at"] = "2000-01-01T00:00:00+00:00"
            _save_auth_store(store)
        portal.calls.clear()
        from elnox_cli.auth_nous import resolve_nous_runtime_credentials
        creds = resolve_nous_runtime_credentials()
        paths = [p for _, p in portal.calls]
        assert paths == ["/api/anonymous/token"]
        assert "/api/oauth/token" not in paths
        assert creds["base_url"].rstrip("/") == WELCOME
        assert "quarantine" not in json.dumps(_load_auth_store())

    def test_dead_credential_is_retired_and_never_replaced(self, portal, monkeypatch):
        """The trial is claimed once per OS user: a guest NAS no longer knows is cleared and the
        error surfaces; inference never mints a replacement."""
        first = claimed_trial(monkeypatch)
        portal.dead_tokens.add(first["anon_token"])
        from elnox_cli.auth_nous import resolve_nous_runtime_credentials
        with pytest.raises(anon_auth.AnonCredentialDead):
            resolve_nous_runtime_credentials(force_refresh=True)
        assert "nous" not in _load_auth_store().get("providers", {})
        assert portal.minted == 1



class TestModelPin:
    """The pin is a property of the selected ROUTE (welcome host), never of profile state: a paid
    pool credential routed to the portal host keeps its model even beside a guest singleton."""




class TestLogout:

    def test_logout_of_real_account_clears_shared_store(self, portal, tmp_path):
        from types import SimpleNamespace
        from elnox_cli.auth import logout_command
        from elnox_cli.auth_nous import persist_nous_credentials
        persist_nous_credentials({"access_token": _jwt(client_id="hermes-cli", account_tier="free"),
                                  "refresh_token": "rt-1", "expires_at": "2030-01-01T00:00:00+00:00",
                                  "auth_method": "oauth_device_code"})
        assert _shared_store(tmp_path).get("refresh_token") == "rt-1"
        logout_command(SimpleNamespace(provider="nous"))
        assert _shared_store(tmp_path) == {}
        assert "nous" not in _load_auth_store().get("providers", {})




class TestRotationNeverRewritesTheConversationModel:
    """A credential rotation adopts an entry only if its route can serve the conversation's model.
    The model is never changed by a swap; an ineligible entry is refused (swap returns False)."""

    def _agent(self, api_mode="chat_completions", model="nous/paid-model"):
        from types import SimpleNamespace
        return SimpleNamespace(provider="nous", api_mode=api_mode, base_url="https://inference-api.nousresearch.com/v1",
                               api_key="k", model=model, _client_kwargs={}, _credential_pool_entry_id="p",
                               _reapply_route_client_config=lambda **kw: None, _replace_primary_openai_client=lambda **kw: None,
                               _anthropic_client=SimpleNamespace(close=lambda: None),
                               _build_direct_anthropic_client=lambda key, url: object(), _anthropic_oauth_flag=lambda key: False)

    def test_paid_conversation_refuses_a_welcome_route_on_every_wire_mode(self, portal):
        from types import SimpleNamespace
        from agent.client_lifecycle import ClientLifecycleMixin
        for mode, model in (("chat_completions", "nous/paid-model"), ("anthropic_messages", "anthropic/claude-sonnet")):
            agent = self._agent(mode, model)
            ok = ClientLifecycleMixin._swap_credential(agent, SimpleNamespace(id="g", runtime_api_key="jwt", runtime_base_url=WELCOME))
            assert ok is False
            assert agent.model == model and agent.api_key == "k" and agent._credential_pool_entry_id == "p"

    def test_welcome_conversation_may_move_to_the_portal_host(self, portal):
        from types import SimpleNamespace
        from agent.client_lifecycle import ClientLifecycleMixin
        agent = self._agent(model=anon_auth.GUEST_MODEL); agent.base_url = WELCOME
        ok = ClientLifecycleMixin._swap_credential(agent, SimpleNamespace(id="p2", runtime_api_key="key", runtime_base_url="https://inference-api.nousresearch.com/v1"))
        assert ok is True and agent.model == anon_auth.GUEST_MODEL


class TestBootstrapNeverCreates:
    """``free_tier_bootstrap.run_bootstrap`` only records who carries inference: it never mints.
    The welcome-trial claim and the connectors path are the creators; every other site is a read."""

    def _fresh(self):
        from elnox_cli import free_tier_bootstrap as fb
        fb.reset_for_tests()
        return fb

    def test_bootstrap_on_a_fresh_machine_mints_nothing(self, portal, monkeypatch):
        monkeypatch.setattr("agent.bedrock_adapter.has_aws_credentials", lambda *_a, **_kw: False)
        from tests.elnox_cli.anon_portal import as_local_desktop_backend
        as_local_desktop_backend(monkeypatch)              # the trial is claimable here; boot still never claims it
        record = self._fresh().run_bootstrap(announce=False)
        assert record.has_identity is False and record.free_tier_account is False
        assert portal.calls == [], "boot never reaches the portal"

    def test_bootstrap_records_a_claimed_trial_and_a_second_run_is_free(self, portal, monkeypatch):
        claimed_trial(monkeypatch)
        fb = self._fresh()
        record = fb.run_bootstrap(announce=False)
        assert record.free_tier_account and record.has_identity and record.provider_configured
        assert record.inference_provider == "nous" and record.other_providers is False
        again = fb.run_bootstrap(announce=False)
        assert again is record and portal.minted == 1
        assert fb.wait_for_record(timeout=0) is record



class TestIdentityOfRecordIsTheSharedStore:



    def test_mint_persists_before_any_exchange_and_first_use_exchanges_once(self, portal, monkeypatch):
        first = claimed_trial(monkeypatch)
        assert anon_auth.is_guest_state(first) and "access_token" not in first
        assert [p for _, p in portal.calls] == ["/api/anonymous/create"], "mint alone; exchange is lazy"
        from elnox_cli.auth_nous import resolve_nous_runtime_credentials
        creds = resolve_nous_runtime_credentials()
        assert creds["api_key"]
        assert portal.minted == 1, "a stored credential is exchanged, never re-minted"
        assert [p for _, p in portal.calls].count("/api/anonymous/token") == 1





