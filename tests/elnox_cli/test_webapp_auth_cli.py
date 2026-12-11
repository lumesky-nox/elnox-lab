"""Webapp password, CLI routing, and fail-closed sign-in guidance."""

from __future__ import annotations

import argparse
import io
from pathlib import Path
from unittest.mock import MagicMock

import elnox_yaml as yaml
import pytest

from elnox_cli import dashboard_password, webapp_launcher


def _read_config(home: Path) -> dict:
    return yaml.safe_load((home / "config.yaml").read_text(encoding="utf-8")) or {}


# ---------------------------------------------------------------------------
# elnox webapp password (and backward-compat elnox dashboard password)
# ---------------------------------------------------------------------------


class TestWebappPassword:
    def _run_password(self, tmp_path, monkeypatch, *, command: str, password: str, username: str | None = "ops"):
        from plugins.dashboard_auth.basic import _verify_password

        home = tmp_path / f"home-{command}"
        home.mkdir(mode=0o700)
        (home / "config.yaml").write_text("model: x\n", encoding="utf-8")
        monkeypatch.setenv("ELNOX_HOME", str(home))
        monkeypatch.delenv("ELNOX_MANAGED_DIR", raising=False)
        monkeypatch.setattr("elnox_cli.config.is_managed", lambda: False)
        monkeypatch.setattr("elnox_cli.web_server_port_holder.running_gateway", lambda: None)
        monkeypatch.setattr("elnox_cli.main_dashboard._find_stale_dashboard_pids", lambda **_kw: [])

        fake_stdin = io.TextIOWrapper(io.BytesIO((password + "\n").encode("utf-8")), encoding="utf-8")
        monkeypatch.setattr("sys.stdin", fake_stdin)

        args = argparse.Namespace(username=username, password_stdin=True)
        fn = dashboard_password.cmd_webapp_password if command == "webapp" else dashboard_password.cmd_dashboard_password
        rc = fn(args)
        assert rc == 0
        basic = _read_config(home)["dashboard"]["basic_auth"]
        assert basic["username"] == (username or "admin")
        assert _verify_password(password, basic["password_hash"])
        assert basic["secret"]
        return home

    def test_webapp_password_writes_hash_and_prints_webapp_wording(self, tmp_path, monkeypatch, capsys):
        secret_pw = "throwaway-webapp-pw-941"
        self._run_password(tmp_path, monkeypatch, command="webapp", password=secret_pw)
        out = capsys.readouterr().out
        assert secret_pw not in out
        assert "Webapp sign-in set for user 'ops'" in out
        assert "elnox webapp --host 0.0.0.0" in out
        assert "elnox gateway restart" in out
        assert "elnox dashboard" not in out

    def test_dashboard_password_keeps_backward_compatible_wording(self, tmp_path, monkeypatch, capsys):
        secret_pw = "throwaway-dash-pw-942"
        self._run_password(tmp_path, monkeypatch, command="dashboard", password=secret_pw)
        out = capsys.readouterr().out
        assert secret_pw not in out
        assert "Dashboard sign-in set for user 'ops'" in out
        assert "A gateway or elnox dashboard / elnox serve started from now on uses it." in out

    def test_webapp_password_profile_scope_names_webapp_password(self, tmp_path, monkeypatch):
        root = tmp_path / ".elnox"
        profile = root / "profiles" / "work"
        profile.mkdir(parents=True)
        monkeypatch.setattr("elnox_constants.get_default_elnox_root", lambda: root)
        monkeypatch.setattr("elnox_cli.gateway._profile_arg", lambda _h: "--profile work")
        lines = dashboard_password._profile_scope_lines(profile, command_name="webapp")
        joined = "\n".join(lines)
        assert "elnox -p default webapp password." in joined
        assert "dashboard password" not in joined


# ---------------------------------------------------------------------------
# Full CLI argparse routing for elnox webapp & subcommands
# ---------------------------------------------------------------------------


class TestWebappArgparse:
    def test_full_cli_parser_routes_bare_webapp_and_nested_subcommands(self):
        from elnox_cli import main as cli_main
        from elnox_cli.subcommands import webapp as webapp_subcmd

        parser, subparsers = cli_main._build_cli_parser()

        bare = cli_main._parse_cli_args(parser, subparsers, ["webapp"])
        assert bare.func is cli_main.cmd_webapp
        assert bare.host is None and bare.status is False

        hosted = cli_main._parse_cli_args(parser, subparsers, ["webapp", "--host", "0.0.0.0"])
        assert hosted.func is cli_main.cmd_webapp
        assert hosted.host == "0.0.0.0"

        status = cli_main._parse_cli_args(parser, subparsers, ["webapp", "--status"])
        assert status.func is cli_main.cmd_webapp
        assert status.status is True

        with pytest.raises(SystemExit):
            cli_main._parse_cli_args(parser, subparsers, ["webapp", "register"])

        pw = cli_main._parse_cli_args(
            parser, subparsers, ["webapp", "password", "--username", "ops", "--password-stdin"]
        )
        assert pw.func is webapp_subcmd._cmd_webapp_password
        assert pw.username == "ops" and pw.password_stdin is True


# ---------------------------------------------------------------------------
# Cleaned-up plugin skip reasons & auth-gate error messages
# ---------------------------------------------------------------------------


class TestAuthHintMessages:
    def test_plugin_skip_reasons_omit_insecure_and_point_to_webapp_cli(self, monkeypatch):
        from plugins.dashboard_auth import basic, self_hosted

        ctx = MagicMock()
        monkeypatch.delenv("ELNOX_DASHBOARD_BASIC_AUTH_USERNAME", raising=False)
        monkeypatch.setattr(basic, "_load_config_basic_auth_section", dict)
        basic.register(ctx)
        assert "--insecure" not in basic.LAST_SKIP_REASON
        assert "elnox webapp password" in basic.LAST_SKIP_REASON

        monkeypatch.delenv("ELNOX_DASHBOARD_OIDC_ISSUER", raising=False)
        monkeypatch.delenv("ELNOX_DASHBOARD_OIDC_CLIENT_ID", raising=False)
        monkeypatch.setattr(self_hosted, "_load_config_oauth_section", dict)
        self_hosted.register(ctx)
        assert "--insecure" not in self_hosted.LAST_SKIP_REASON

    def test_no_auth_provider_message_and_gated_note_point_to_webapp_cli(self, monkeypatch):
        from elnox_cli import web_server

        # Webapp listener (listener_public_url set on app.state) points solely to elnox webapp.
        monkeypatch.setattr(web_server.app.state, "listener_public_url", "", raising=False)
        webapp_msg = web_server._no_auth_provider_message("0.0.0.0")
        assert "--insecure" not in webapp_msg
        assert "elnox dashboard register" not in webapp_msg
        assert "elnox webapp password" in webapp_msg
        assert "self-hosted OIDC" in webapp_msg
        assert "dashboard.basic_auth" in webapp_msg
        assert "ELNOX_DASHBOARD_SESSION_TOKEN" in webapp_msg

        monkeypatch.delattr(web_server.app.state, "listener_public_url", raising=False)
        standalone_msg = web_server._no_auth_provider_message("0.0.0.0")
        assert "--insecure" not in standalone_msg
        assert "self-hosted OIDC" in standalone_msg

        note = webapp_launcher._gated_note("0.0.0.0")
        assert note is not None
        assert "elnox webapp password" in note
        assert "elnox dashboard password" not in note
