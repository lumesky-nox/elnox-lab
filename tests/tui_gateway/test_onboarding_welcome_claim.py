"""Onboarding first-run route eligibility, profile scoping and boot caching."""

from __future__ import annotations

import threading
from pathlib import Path

import pytest

from session_rules.onboarding_flow import Facts
from elnox_cli import install_state
from tests.elnox_cli.anon_portal import as_local_desktop_backend, install_portal
from tui_gateway import server


@pytest.fixture
def root(tmp_path, monkeypatch) -> Path:
    home = tmp_path / "elnox-root"
    home.mkdir()
    monkeypatch.setenv("ELNOX_HOME", str(home))
    monkeypatch.setattr(server, "_elnox_home", str(home))
    monkeypatch.setattr(server, "_db", None)
    monkeypatch.setattr("agent.onboarding_facts.read_facts", lambda **kw: Facts(os="macos", arch="arm64"))
    return home


@pytest.fixture
def portal(root, tmp_path, monkeypatch):
    fake = install_portal(monkeypatch, tmp_path)
    monkeypatch.setitem(server._methods, "session.resume",
                        lambda rid, params: {"result": {"session_id": f"rt-{params['session_id']}"}})
    monkeypatch.setitem(server._methods, "prompt.submit", lambda rid, params: {"result": {"status": "streaming"}})
    return fake


def _call(method: str, params: dict | None = None) -> dict:
    return server.handle_request({"jsonrpc": "2.0", "id": 9, "method": method, "params": params or {}})


def test_only_the_local_desktop_backend_opens_onboarding_by_itself(portal, root, monkeypatch):
    assert _call("onboarding.state")["result"]["eligible"] is False   # CLI / SSH / URL backend

    as_local_desktop_backend(monkeypatch)
    install_state.mark_machine_used()
    assert _call("onboarding.state")["result"] == {"run": False, "eligible": False, "session_id": None, "run_id": None}

    (root / ".env").write_text("OPENROUTER_API_KEY=sk-or-test\n", encoding="utf-8")  # a key saved later
    assert _call("onboarding.state")["result"]["eligible"] is True


def test_eligible_follows_the_default_profile_not_the_launch_profile(portal, root, monkeypatch):
    from elnox_cli import profiles
    work = profiles.create_profile("work", no_alias=True)
    monkeypatch.setenv("ELNOX_HOME", str(work))
    monkeypatch.setattr(server, "_elnox_home", str(work))
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    (root / ".env").write_text("OPENROUTER_API_KEY=sk-or-test\n", encoding="utf-8")
    as_local_desktop_backend(monkeypatch)
    install_state.mark_machine_used()

    assert _call("onboarding.state")["result"]["eligible"] is True


def test_the_dev_fresh_install_switch_treats_a_used_machine_as_new(portal, monkeypatch):
    as_local_desktop_backend(monkeypatch)
    install_state.mark_machine_used()

    assert _call("onboarding.state", {"assume_fresh": True})["result"]["run"] is True
    assert _call("onboarding.start")["error"]["code"] == 5080
    assert portal.creates() == 0


def test_the_due_answer_is_worked_out_at_boot_and_served_from_there(portal, monkeypatch):
    from elnox_cli import auth, free_tier_bootstrap

    as_local_desktop_backend(monkeypatch)
    free_tier_bootstrap.run_bootstrap(announce=False)
    real, callers = auth.resolve_provider, []
    monkeypatch.setattr(auth, "resolve_provider",
                        lambda *a, **kw: (callers.append(threading.current_thread().name), real(*a, **kw))[1])
    server.start_due_boot()

    answers = [_call("onboarding.state")["result"] for _ in range(3)]

    assert answers[0]["run"] is True and answers[0]["eligible"] is False and answers == [answers[0]] * 3
    assert callers and set(callers) == {"onboarding-due"}  # the requests themselves never walk the ladder




def test_the_cached_due_answer_follows_managed_policy(portal, monkeypatch, tmp_path):
    from elnox_cli import free_tier_bootstrap

    managed = tmp_path / "managed"
    managed.mkdir()
    monkeypatch.setenv("ELNOX_MANAGED_DIR", str(managed))
    as_local_desktop_backend(monkeypatch)
    free_tier_bootstrap.run_bootstrap(announce=False)
    cached = _call("onboarding.state")["result"]
    assert (cached["run"], cached["eligible"]) == (True, False)
    (managed / "config.yaml").write_text("onboarding:\n  run: false\n", encoding="utf-8")
    assert _call("onboarding.state")["result"]["run"] is False
