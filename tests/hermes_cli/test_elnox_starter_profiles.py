"""Install the source starter profiles against disposable homes."""

from argparse import Namespace
from pathlib import Path

import pytest

from hermes_cli.config import load_config, set_config_value
from hermes_cli.profile_cmd import cmd_profile
from hermes_cli.profile_distribution import DistributionError, install_distribution
from tools import toolsets
from tui_gateway import server


STARTER_PROFILES = Path(__file__).resolve().parents[2] / "starter-profiles"


@pytest.fixture
def default_home(tmp_path, monkeypatch):
    home = tmp_path / "development-home"
    home.mkdir()
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setenv("HERMES_HOME", str(home))
    return home


@pytest.mark.parametrize(("name", "display", "role"), [
    ("scout", "scout", "a research specialist"),
    ("vector", "VECTOR", "a deep research assistant"),
    ("forge", "FORGE", "a coding assistant"),
    ("axiom", "AXIOM", "a complex reasoning assistant"),
    ("review", "review", "an auditing and reviewing assistant"),
])
def test_starter_installs_only_its_own_content(default_home, monkeypatch, name, display, role):
    default_soul = default_home / "SOUL.md"
    default_soul.write_text("You are my customized home assistant.\n", encoding="utf-8")
    default_sessions = default_home / "sessions"
    default_sessions.mkdir()
    session = default_sessions / "existing.json"
    session.write_text('{"title": "Default profile session"}\n', encoding="utf-8")

    plan = install_distribution(str(STARTER_PROFILES / name))
    profile = default_home / "profiles" / name
    assert plan.target_dir == profile
    assert plan.manifest.name == name
    assert {p.relative_to(profile).as_posix() for p in profile.rglob("*") if p.is_file()} == {
        "SOUL.md", "config.yaml", "distribution.yaml",
    }
    assert (profile / "SOUL.md").read_text(encoding="utf-8").startswith(f"You are {display}, {role} in elnox.")
    assert default_soul.read_text(encoding="utf-8") == "You are my customized home assistant.\n"
    assert session.read_text(encoding="utf-8") == '{"title": "Default profile session"}\n'

    monkeypatch.setenv("HERMES_HOME", str(profile))
    # Model selection alone must not enable the automatic x_search toolset.
    monkeypatch.setattr(toolsets, "_xai_credentials_present", lambda: True)
    config = load_config()
    assert config["model"]["default"] == ""
    if name == "scout":
        assert config["elnox"]["research_modes"] == {"quick": {}, "deep": {}}
    assert toolsets._get_platform_tools(config, "cli") == set()
    assert toolsets._get_platform_tools(config, "acp") == set()
    assert server._load_enabled_toolsets("tui") == []


def test_declining_starter_install_leaves_the_profile_root_alone(default_home, monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _prompt: "n")

    cmd_profile(Namespace(profile_action="install", source=str(STARTER_PROFILES / "scout")))

    assert "Install cancelled." in capsys.readouterr().out
    assert not (default_home / "profiles").exists()


def test_starter_install_refuses_existing_profile_and_preserves_model_edit(default_home, monkeypatch):
    source = str(STARTER_PROFILES / "forge")
    profile = install_distribution(source).target_dir
    config_path = profile / "config.yaml"
    with monkeypatch.context() as scoped:
        scoped.setenv("HERMES_HOME", str(profile))
        set_config_value("model.provider", "openai")
        set_config_value("model.default", "user-selected-model")
    edited_config = config_path.read_bytes()

    with pytest.raises(DistributionError, match="Profile 'forge' already exists"):
        install_distribution(source)

    other = install_distribution(source, name="second-forge")
    assert other.target_dir == default_home / "profiles" / "second-forge"
    assert config_path.read_bytes() == edited_config
    monkeypatch.setenv("HERMES_HOME", str(profile))
    assert load_config()["model"]["default"] == "user-selected-model"
