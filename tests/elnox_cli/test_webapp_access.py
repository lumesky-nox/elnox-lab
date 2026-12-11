"""Webapp status, native-owner admission, and stop/restart behavior."""

from __future__ import annotations

import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient


@pytest.fixture()
def client(monkeypatch):
    """Native Desktop on this computer, calling the gateway's own listener as its Web Access pane
    does: one native grant per request."""
    from tests.elnox_cli.native_gateway_client import native_desktop_client

    return native_desktop_client(monkeypatch)


@pytest.fixture()
def restarts(monkeypatch):
    """Capture the gateway restart that applies the config instead of spawning it."""
    import elnox_cli.web_server_gateway as gw

    calls: list[str] = []

    def _restart(profile, *, what, label):
        calls.append(what)
        return {"restart_started": True}

    monkeypatch.setattr(gw, "_restart_gateway_after", _restart)
    return calls


@pytest.fixture(autouse=True)
def builds(monkeypatch):
    """Capture the Webapp bundle builds (``elnox_cli.webapp.prepare_webapp_renderer``) instead of
    compiling the renderer."""
    from elnox_cli import webapp

    roots: list = []

    def prepare(project_root, **_options):
        roots.append(project_root)
        return webapp.webapp_dist_dir(project_root)

    monkeypatch.setattr(webapp, "prepare_webapp_renderer", prepare)
    return roots


def _config() -> dict:
    from elnox_cli.config import load_config

    return load_config()


@pytest.mark.parametrize(("webapp", "mode"), [
    ({"enabled": True}, "local"),
    ({"enabled": True, "host": "::1"}, "local"),
    ({"enabled": True, "host": "0.0.0.0"}, "lan"),
    ({"enabled": True, "public_url": "https://elnox.example.test"}, "public"),
    ({"enabled": False, "host": "0.0.0.0", "public_url": "https://elnox.example.test"}, None),
])
def test_status_names_the_mode_the_config_serves(client, webapp, mode):
    """The pane's mode follows the config: the documented loopback setup (``webapp.enabled: true``)
    serves this computer only, a wildcard host serves the network, and ``webapp.public_url`` serves
    the user's own URL. A loopback Webapp is never shown as "My own URL" with no address."""
    from elnox_cli.config import save_config

    save_config({**_config(), "webapp": webapp})

    status = client.get("/api/webapp-access/status")
    assert status.status_code == 200, status.text
    assert status.json()["mode"] == mode


@pytest.mark.parametrize("enabled", [True, False])
@pytest.mark.parametrize("public_url", [
    "https://user:secret@hermes.example.test",
    "https://elnox.example.test/?next=x",
    "https://elnox.example.test:99999",
    "elnox.example.test",
])
def test_status_never_shows_a_public_url_the_gateway_refuses(client, public_url, enabled):
    """The pane shows the ``webapp:`` block as the gateway reads it, with the gateway's own reader: a
    ``webapp.public_url`` the gateway refuses shows as none, whether the Webapp is on or off, and
    the port the user chose still shows."""
    from elnox_cli.config import save_config

    save_config({**_config(), "webapp": {"enabled": enabled, "port": 9333, "public_url": public_url}})

    status = client.get("/api/webapp-access/status").json()
    assert (status["enabled"], status["mode"], status["public_url"], status["port"]) == (False, None, "", 9333)

@pytest.fixture()
def lan_browser(monkeypatch):
    """The gateway's Webapp on all interfaces behind password sign-in, and a browser on the LAN
    signed in with a cookie session."""
    import plugins.dashboard_auth.basic as basic_plugin
    from elnox_cli import web_server
    from elnox_cli.dashboard_auth import clear_providers, register_provider
    from elnox_cli.dashboard_auth.routes import _reset_password_rate_limit

    monkeypatch.delenv("ELNOX_DASHBOARD_PUBLIC_URL", raising=False)
    for key, value in (("bound_host", "0.0.0.0"), ("bound_port", 9120), ("auth_required", True),
                       ("trusted_public_hosts", frozenset()), ("ui_surface", "webapp"),
                       ("listener_public_url", "")):
        monkeypatch.setattr(web_server.app.state, key, value, raising=False)
    clear_providers()
    register_provider(basic_plugin.BasicAuthProvider(
        username="admin", password_hash=basic_plugin.hash_password("hunter2"), secret=b"s" * 32))
    _reset_password_rate_limit()
    browser = TestClient(web_server.app, base_url="http://192.168.1.50:9120")
    login = browser.post("/auth/password-login", json={"provider": "basic", "username": "admin", "password": "hunter2"})
    assert login.status_code == 200, login.text
    yield browser
    clear_providers()


def test_a_browser_signed_in_over_the_network_cannot_use_web_access(lan_browser, restarts):
    """Web Access decides what this machine exposes, so only its owner here may use it. A browser
    signed in behind the sign-in gate may be on another device: every Web Access route answers it
    403 and changes nothing, while the same session still reaches an ordinary route."""
    page = {"Origin": "http://192.168.1.50:9120", "Sec-Fetch-Site": "same-origin"}

    assert lan_browser.get("/api/config").status_code == 200
    assert lan_browser.get("/api/webapp-access/status").status_code == 403
    assert lan_browser.post("/api/webapp-access/stop?profile=default", headers=page).status_code == 403
    assert restarts == []
    assert not _config()["webapp"]["enabled"]


@pytest.fixture()
def webapp_tab(monkeypatch):
    """A tab of the default Webapp (loopback, no sign-in gate), which may be a browser on another
    machine through ``ssh -L 9120:127.0.0.1:9120``: it holds the browser credential, which on this
    listener is the loopback session token."""
    from elnox_cli import web_server

    for key, value in (("ui_surface", "webapp"), ("auth_required", False), ("bound_host", "127.0.0.1"),
                       ("trusted_public_hosts", frozenset())):
        monkeypatch.setattr(web_server.app.state, key, value, raising=False)
    tab = TestClient(web_server.app, base_url="http://127.0.0.1:9120", raise_server_exceptions=False)
    tab.headers[web_server._SESSION_HEADER_NAME] = web_server._SESSION_TOKEN
    yield tab
    tab.close()


def test_a_webapp_tab_cannot_use_web_access(webapp_tab, restarts):
    """Web Access decides what this machine exposes, so only native Desktop on this computer may use
    it: each of its requests carries a one-use grant from the gateway's private control socket, which
    answers only this OS user, and no Origin, and a browser tab can present neither. The browser
    credential is not that proof, even where it is the loopback session token: every Web Access
    route answers a Webapp tab 403 and changes nothing (the pane being hidden in the browser is UI
    only)."""
    assert webapp_tab.get("/api/webapp-access/status").status_code == 403
    assert webapp_tab.post("/api/webapp-access/stop").status_code == 403
    assert webapp_tab.post("/api/webapp-access/restart").status_code == 403
    assert restarts == []
    assert not _config().get("webapp", {}).get("enabled")


def test_native_desktop_uses_web_access_on_the_webapps_own_listener(client, monkeypatch):
    """With the Webapp on, native Desktop dials the gateway's listener that serves it, and its Web
    Access pane keeps working there."""
    from elnox_cli import web_server

    monkeypatch.setattr(web_server.app.state, "ui_surface", "webapp", raising=False)

    assert client.get("/api/webapp-access/status").status_code == 200


def test_restart_applies_the_saved_config_and_does_nothing_else(client, restarts, builds):
    """The pane's "Restart gateway" (a saved change the gateway has not applied yet) restarts the
    gateway serving the profile and nothing else: no Portal registration, no build, no config
    write."""
    from elnox_cli.config import read_raw_config, save_config

    save_config({**_config(), "webapp": {"enabled": True, "host": "0.0.0.0"}})
    saved = read_raw_config()

    response = client.post("/api/webapp-access/restart")
    assert response.status_code == 200, response.text
    assert response.json()["restart_started"] is True
    assert response.json()["mode"] == "lan"
    assert restarts == ["applying Web Access"]
    assert builds == []
    assert read_raw_config() == saved


def test_a_restart_refused_by_a_running_chat_is_reported_as_busy(client, monkeypatch):
    """When a running chat refuses the gateway restart, the change stays saved and the answer says
    so in a field the pane can word plainly (``restart_busy``), beside the CLI's own refusal text."""
    import elnox_cli.web_server_gateway as gw

    refusal = ("Refusing to restart the gateway: 1 live session(s) would be interrupted.\n"
               "    POST /api/gateway/restart?interrupt=true   # interrupts 1 live session(s)")
    monkeypatch.setattr(gw, "live_session_refusal", lambda _profile, _verb: refusal)

    response = client.post("/api/webapp-access/restart")
    assert response.status_code == 200, response.text
    assert response.json()["restart_started"] is False
    assert response.json()["restart_busy"] is True


def _lock_is_free(lock) -> bool:
    """Whether another thread can take *lock* now (the caller's own hold of an RLock does not count)."""
    import threading

    free: list[bool] = []

    def probe() -> None:
        taken = lock.acquire(timeout=1)
        if taken:
            lock.release()
        free.append(taken)

    other = threading.Thread(target=probe, daemon=True)
    other.start()
    other.join(5)
    return free == [True]


@pytest.mark.parametrize("action", ["stop", "restart"])
def test_the_gateway_restart_and_status_run_outside_the_config_lock(client, monkeypatch, action):
    """Stop writes the config under the config lock every config, skills and tools request
    takes, then restart the gateway and read its status outside that lock: the restart spawn and the
    status query (a control-socket round trip of up to 5 seconds) hold no other request up."""
    import elnox_cli.web_server_gateway as gw
    from elnox_cli import webapp_access
    from elnox_cli.config_backend import CONFIG_MUTATION_LOCK as lock
    free_during: dict[str, bool] = {}

    def restart(_profile, *, what, label):
        free_during["restart"] = _lock_is_free(lock)
        return {"restart_started": True}

    real_state = webapp_access._gateway_state

    def gateway_state(home):
        free_during["status"] = _lock_is_free(lock)
        return real_state(home)

    monkeypatch.setattr(gw, "_restart_gateway_after", restart)
    monkeypatch.setattr(webapp_access, "_gateway_state", gateway_state)
    response = client.post(f"/api/webapp-access/{action}")
    assert response.status_code == 200, response.text
    assert free_during == {"restart": True, "status": True}


def test_a_gateway_older_than_the_webapp_reads_as_serving_none_until_it_restarts(monkeypatch, tmp_path):
    """A gateway that predates the Webapp answers its status with "unknown verb". It serves no Webapp,
    so Web Access reports it ``off`` with a reason that names the restart (the pane then offers
    Restart gateway), never ``unavailable``, which the pane's restart wait takes as the final answer."""
    from pathlib import Path

    from elnox_cli import webapp_access, webapp_launcher

    answer = {"ok": False, "error": "unknown verb: 'webapp-status'", "protocol": 1,
              "supported_verbs": ["identify", "session-ticket", "status"]}
    monkeypatch.setattr(webapp_launcher, "_control", lambda _home, _verb, params=None: answer)
    state = webapp_access._gateway_state(Path(tmp_path))
    assert state["state"] == "off", state
    assert webapp_launcher.RESTART_COMMAND in state["reason"]
