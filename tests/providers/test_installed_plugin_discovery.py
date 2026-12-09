"""A provider installed by ``elnox plugins install`` must actually be found.

The installer clones into ``$ELNOX_HOME/plugins/<name>/`` (flat), provider
discovery only scanned ``plugins/model-providers/<name>/``, and PluginManager
skips ``kind: model-provider`` on purpose — so the documented install path
reported success and registered nothing. These tests pin the join, and that
discovery keeps its hands off every other plugin in that directory.
"""

from __future__ import annotations

import os
import sys
import textwrap
import time
from pathlib import Path

import pytest

_PROFILE_SOURCE = textwrap.dedent(
    """
    from providers import register_provider
    from providers.base import ProviderProfile

    register_provider(ProviderProfile(name="{name}", aliases=("{name}-alias",),
                                      base_url="acp://{name}", auth_type="external_process"))
    """
)


def _clear_provider_caches():
    import providers as _pkg

    _pkg._REGISTRY.clear()
    _pkg._ALIASES.clear()
    _pkg._PROVIDER_LIST_CACHE = None
    _pkg._discovered = False
    for mod in list(sys.modules):
        if mod.startswith(("plugins.model_providers", "_elnox_user_provider")):
            del sys.modules[mod]


def _write_plugin(directory: Path, *, name: str, manifest: str | None):
    directory.mkdir(parents=True, exist_ok=True)
    if manifest is not None:
        (directory / "plugin.yaml").write_text(manifest, encoding="utf-8")
    # Registers a provider on import, so an unwanted import is *visible*.
    (directory / "__init__.py").write_text(_PROFILE_SOURCE.format(name=name), encoding="utf-8")


@pytest.fixture
def elnox_home(tmp_path, monkeypatch):
    monkeypatch.setenv("ELNOX_HOME", str(tmp_path))
    _clear_provider_caches()
    yield tmp_path
    _clear_provider_caches()


def test_flat_installed_model_provider_plugins_are_discovered_alongside_nested_ones(elnox_home):
    _write_plugin(elnox_home / "plugins" / "installed-acp", name="installed-acp",
                  manifest='name: installed-acp\nkind: "model-provider"\n')
    _write_plugin(elnox_home / "plugins" / "model-providers" / "nested-acp", name="nested-acp",
                  manifest="name: nested-acp\nkind: model-provider\n")
    from providers import get_provider_profile

    assert get_provider_profile("installed-acp").base_url == "acp://installed-acp"
    assert get_provider_profile("installed-acp-alias") is not None
    assert get_provider_profile("nested-acp") is not None


def test_installed_provider_checks_manifest_host_floor_before_import(elnox_home, monkeypatch):
    from elnox_cli import plugins_manifest
    from providers import get_provider_profile, plugin_load_error

    monkeypatch.setattr(plugins_manifest, "running_elnox_version", lambda: "1.0.0")
    _write_plugin(elnox_home / "plugins" / "newer-provider", name="newer-provider",
                  manifest='name: newer-provider\nkind: model-provider\nrequires_hermes: ">=2.0.0"\n')
    _write_plugin(elnox_home / "plugins" / "supported-provider", name="supported-provider",
                  manifest='name: supported-provider\nkind: model-provider\nrequires_hermes: ">=1.0.0"\n')

    assert get_provider_profile("newer-provider") is None
    assert "requires elnox >=2.0.0" in plugin_load_error("newer-provider")
    assert get_provider_profile("supported-provider") is not None


def test_other_plugins_in_the_flat_directory_are_left_to_the_plugin_manager(elnox_home):
    _write_plugin(elnox_home / "plugins" / "other-standalone", name="other-standalone",
                  manifest="name: other-standalone\nkind: standalone\n")
    _write_plugin(elnox_home / "plugins" / "manifestless", name="manifestless", manifest=None)
    _write_plugin(elnox_home / "plugins" / "broken-manifest", name="broken-manifest",
                  manifest="kind: [this is: not valid\n")
    from providers import get_provider_profile, list_providers

    assert not [p for p in list_providers() if p.name in ("other-standalone", "manifestless", "broken-manifest")]
    assert get_provider_profile("openrouter") is not None  # bundled set still intact


def test_disabled_plugins_are_never_imported_or_registered(elnox_home):
    # Flat install keys by manifest name; legacy layout keys as model-providers/<dir> (#137671).
    (elnox_home / "config.yaml").write_text(
        "plugins:\n  disabled:\n    - installed-acp\n    - model-providers/nested-acp\n", encoding="utf-8")
    _write_plugin(elnox_home / "plugins" / "installed-acp", name="installed-acp",
                  manifest='name: installed-acp\nkind: "model-provider"\n')
    _write_plugin(elnox_home / "plugins" / "kept-acp", name="kept-acp",
                  manifest='name: kept-acp\nkind: "model-provider"\n')
    _write_plugin(elnox_home / "plugins" / "model-providers" / "nested-acp", name="nested-acp",
                  manifest="name: nested-acp\nkind: model-provider\n")
    from providers import get_provider_profile, list_providers

    assert not [p for p in list_providers() if p.name in ("installed-acp", "nested-acp")]
    assert get_provider_profile("installed-acp") is None
    assert get_provider_profile("installed-acp-alias") is None  # alias registration never happened
    assert get_provider_profile("nested-acp") is None
    assert not [m for m in sys.modules if "installed_acp" in m or "nested_acp" in m]  # no import side effects
    assert get_provider_profile("openrouter") is not None  # bundled set unaffected
    assert get_provider_profile("kept-acp").base_url == "acp://kept-acp"


def test_disabled_by_manifest_name_when_directory_name_differs(elnox_home):
    # A flat manifest keys the plugin by its manifest name, not its directory name.
    (elnox_home / "config.yaml").write_text(
        "plugins:\n  disabled:\n    - claude-subscription-directsdk-experimental\n", encoding="utf-8")
    _write_plugin(elnox_home / "plugins" / "directsdk-experimental",
                  name="claude-subscription-directsdk-experimental",
                  manifest="name: claude-subscription-directsdk-experimental\nkind: model-provider\n")
    from providers import get_provider_profile

    assert get_provider_profile("claude-subscription-directsdk-experimental") is None
    assert not [m for m in sys.modules if "directsdk_experimental" in m]


def test_enabling_a_disabled_plugin_finds_it_without_touching_the_plugin_dirs(elnox_home, monkeypatch):
    # Desktop's Plugins page edits only config.yaml; the plugin dirs keep their settled mtimes.
    import providers

    monkeypatch.setattr(providers, "_PLUGIN_DIR_STAMP_TTL_SECONDS", 0.0)
    config = elnox_home / "config.yaml"
    config.write_text("plugins:\n  disabled:\n    - installed-acp\n", encoding="utf-8")
    _write_plugin(elnox_home / "plugins" / "installed-acp", name="installed-acp",
                  manifest="name: installed-acp\nkind: model-provider\n")
    settled = time.time() - 60
    os.utime(elnox_home / "plugins", (settled, settled))
    assert providers.get_provider_profile("installed-acp") is None

    config.write_text("plugins:\n  disabled: []\n", encoding="utf-8")

    assert providers.get_provider_profile("installed-acp").base_url == "acp://installed-acp"
