"""The desktop's welcome trial (``elnox_cli.welcome_trial``): who may claim it, what a claim leaves
behind, which guests keep the free model, and that a connector guest never asks for inference."""

import contextlib

import pytest

from elnox_cli import anon_auth, install_state, welcome_trial
from tests.elnox_cli.anon_portal import as_local_desktop_backend, claimed_trial, install_portal, off_local_desktop


@pytest.fixture
def portal(monkeypatch, tmp_path):
    return install_portal(monkeypatch, tmp_path)




def test_a_claimed_trial_carries_inference_outside_the_desktop_too(portal, monkeypatch):
    state = claimed_trial(monkeypatch)
    off_local_desktop(monkeypatch)  # the same home, read by a CLI process

    assert anon_auth.free_inference_active()
    assert not anon_auth.guest_without_free_tier(state)


def _chat(db_path, model: str) -> None:
    from persistence_assembly import open_persistence, profile_scope
    from tests.fixtures.storage_seed import seed_messages, seed_session

    with open_persistence(profile_scope(home=db_path.parent)) as db:
        seed_session(db, "s1", "desktop", model=model)
        seed_messages(db, "s1", {"role": "user", "content": "hi"})




LOSSES = {
    "reaped": (lambda: anon_auth.clear_dead_guest("anon_credential_dead"), 1),
    "replaced_by_connector": (lambda: (anon_auth.clear_dead_guest("anon_credential_dead"),
                                       anon_auth.ensure_portal_identity(explicit=True)), 2),
}


@pytest.mark.parametrize("loss", list(LOSSES))
def test_a_lost_trial_is_never_claimed_again_after_a_relaunch(portal, monkeypatch, loss):
    from elnox_cli import free_tier_bootstrap
    from elnox_cli.auth import resolve_provider
    from elnox_cli.auth_constants import AuthError
    from elnox_constants import get_elnox_home

    lose, creates = LOSSES[loss]
    claimed_trial(monkeypatch)
    _chat(get_elnox_home() / "state.db", anon_auth.GUEST_MODEL)
    lose()
    install_state.probe.cache_clear()  # the relaunch
    free_tier_bootstrap.reset_for_tests()
    free_tier_bootstrap.run_bootstrap(announce=False)

    assert portal.creates() == creates
    assert not anon_auth.free_inference_active()
    with pytest.raises(AuthError):
        resolve_provider("auto")
    record = free_tier_bootstrap.current_record()
    assert (record.provider_configured, record.free_tier_account) == (False, False)



def test_a_leftover_guest_pool_row_is_not_reported_as_a_nous_login(portal, monkeypatch):
    from elnox_cli.auth import _load_auth_store, _save_auth_store, resolve_nous_runtime_credentials
    from elnox_cli.auth_nous import get_nous_auth_status_local

    claimed_trial(monkeypatch)
    resolve_nous_runtime_credentials()  # the trial ran, so the pool holds the guest's exchanged token
    store = _load_auth_store()
    store["providers"].pop("nous")  # the claim is lost; only the pool row is left
    _save_auth_store(store)

    # Provider setup would otherwise tag Nous Portal "Connected" for a credential that runs nothing.
    assert get_nous_auth_status_local()["logged_in"] is False






def _root_run():
    from elnox_cli.config_effective import load_user_config_effective
    from elnox_constants import get_default_elnox_root

    section = load_user_config_effective(get_default_elnox_root() / "config.yaml").get("onboarding") or {}
    return section.get("run")


def _relaunch():
    from elnox_cli import free_tier_bootstrap

    install_state.probe.cache_clear()
    free_tier_bootstrap.reset_for_tests()
    free_tier_bootstrap.run_bootstrap(announce=False)


@pytest.mark.parametrize("used", [False, True], ids=["fresh", "used"])
def test_the_first_desktop_boot_records_that_onboarding_is_due(portal, monkeypatch, used):
    from elnox_cli.onboarding_run import set_run

    as_local_desktop_backend(monkeypatch)
    if used:
        install_state.mark_machine_used()
    _relaunch()
    assert _root_run() is (None if used else True)

    if not used:  # once: a run that ended is not made due again by a later boot
        set_run(False)
        _relaunch()
        assert _root_run() is False


def test_a_missed_first_launch_stays_due_after_the_user_chats(portal, monkeypatch):
    from elnox_cli.onboarding_run import should_run
    from elnox_constants import get_elnox_home

    as_local_desktop_backend(monkeypatch)
    _relaunch()                                         # first boot; the app never opened onboarding
    _chat(get_elnox_home() / "state.db", "anthropic/claude")   # then the user chatted
    install_state.probe.cache_clear()

    assert install_state.probe().existing
    assert should_run() is True
def test_one_due_answer_walks_the_provider_ladder_once(portal, monkeypatch):
    from elnox_cli import auth

    as_local_desktop_backend(monkeypatch)
    real, calls = auth.resolve_provider, []
    monkeypatch.setattr(auth, "resolve_provider", lambda *a, **kw: (calls.append(kw), real(*a, **kw))[1])

    assert welcome_trial.inference_available() is False  # fresh, without a configured account
    assert len(calls) == 1


def _cron_model() -> str:
    from cron.scheduler import _load_cron_job_config

    return _load_cron_job_config({"id": "j", "name": "j", "prompt": "x"}, "j", "j").model


def _kanban_worker_model(monkeypatch, tmp_path) -> str:
    from dataclasses import asdict
    from types import SimpleNamespace
    from contextlib import closing
    from elnox_cli import kanban_db as kb
    from elnox_cli.config import load_config
    from elnox_cli.kanban_db_connect import connect
    from elnox_constants import get_elnox_home
    from gateway.session_contract import SessionActor
    from gateway.session_kanban import build_kanban_policy
    from gateway.session_policy import restore_policy

    home = str(get_elnox_home())
    monkeypatch.setenv("ELNOX_KANBAN_HOME", str(tmp_path / "kanban"))
    monkeypatch.delenv("ELNOX_KANBAN_DB", raising=False)
    monkeypatch.setattr("elnox_cli.profiles.resolve_profile_env", lambda name: home)
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    kb.create_board("trial")
    with closing(connect(board="trial")) as conn:
        task_id = kb.create_task(conn, title="t", assignee="default", workspace_kind="dir", workspace_path=str(workspace))
        kb.recompute_ready(conn)
        task = kb.claim_task(conn, task_id)
    connection = SimpleNamespace(authority=SimpleNamespace(profile_id=home), native_owner=True,
                                 actor=SessionActor("owner", home, frozenset({"session:create"}), "transport"))
    params = dict(board="trial", task_id=task.id, run_id=task.current_run_id, claim_lock=task.claim_lock)
    policy, _ = build_kanban_policy(connection, params, load_config())
    return restore_policy(asdict(policy)).model


def test_a_configured_model_beats_the_trial_for_cron_jobs_and_kanban_workers(portal, monkeypatch, tmp_path):
    from elnox_constants import get_elnox_home

    monkeypatch.delenv("ELNOX_MODEL", raising=False)
    claimed_trial(monkeypatch)
    off_local_desktop(monkeypatch)
    (get_elnox_home() / "config.yaml").write_text(
        "model:\n  provider: openrouter\n  default: anthropic/claude-sonnet-4\n", encoding="utf-8")

    assert _cron_model() == "anthropic/claude-sonnet-4"
    assert _kanban_worker_model(monkeypatch, tmp_path) == "anthropic/claude-sonnet-4"


def test_a_named_profile_never_looks_ready_on_the_default_profiles_trial(portal, monkeypatch, tmp_path):
    """The Desktop asks per named profile (``strict_profile_scope``): the default profile's trial is
    shared at runtime by the root ``auth.json`` fallback, but it is not that profile's setup."""
    import os
    from elnox_cli.main import _has_any_provider_configured

    claimed_trial(monkeypatch)
    root = os.environ["ELNOX_HOME"]
    named = tmp_path / "named"
    (named / "profiles").mkdir(parents=True)
    monkeypatch.setattr("elnox_constants.get_default_elnox_root", lambda **_kw: __import__("pathlib").Path(root))
    monkeypatch.setenv("ELNOX_HOME", str(named))

    assert anon_auth.free_inference_active()  # runtime still shares the root trial
    assert not _has_any_provider_configured(strict_profile_scope=True)


def test_first_run_on_the_free_tier_says_which_model_actually_answers(portal, monkeypatch, capsys):
    """The free tier serves only ``nous/welcome``; the setup summary names it even when the seeded
    config.yaml still carries the template's ``model.default``."""
    from elnox_cli import setup_quick

    claimed_trial(monkeypatch)
    setup_quick._print_first_run_primer({"model": {"default": "anthropic/claude-opus-4.6"}})

    assert f"Model: {anon_auth.GUEST_MODEL} (free)" in capsys.readouterr().out
