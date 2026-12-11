"""The Nous picker row never waits for a pricing fetch when the cache is cold."""

import elnox_cli.models_pricing as mp
from elnox_cli import model_switch_providers as msp


def test_nous_picker_model_ids_reads_pricing_cache_only(monkeypatch):
    seen: list[bool] = []

    def fake_pricing(provider, *, force_refresh=False, cached_only=False):
        seen.append(cached_only)
        return {}

    monkeypatch.setattr(mp, "get_pricing_for_provider", fake_pricing)
    # Keep the sibling Portal calls off the network; only the pricing call shape is under test.
    monkeypatch.setattr("elnox_cli.models.check_nous_free_tier", lambda **kw: False)
    monkeypatch.setattr(mp, "nous_policy_allowed_ids", lambda **kw: None)

    assert msp._nous_picker_model_ids({"nous": ["nous/a"]}, False) == ["nous/a"]
    assert seen == [True]
