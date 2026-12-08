"""Persona seeding, customization and legacy template migration."""

import os
from unittest.mock import patch

from hermes_cli.config import ensure_hermes_home


class TestEnsureHermesHome:

    def test_creates_default_soul_md_if_missing(self, tmp_path):
        with patch.dict(os.environ, {"HERMES_HOME": str(tmp_path)}):
            ensure_hermes_home()
            soul_path = tmp_path / "SOUL.md"
            assert soul_path.exists()
            assert soul_path.read_text(encoding="utf-8").startswith(
                "You are Fenko, the permanent home assistant in elnox."
            )

    def test_fenko_name_can_be_customized_without_reseeding(self, tmp_path):
        from agent.prompt_builder import load_soul_md
        from hermes_cli.config import _ensure_default_soul_md

        with patch.dict(os.environ, {"HERMES_HOME": str(tmp_path)}):
            ensure_hermes_home()
            soul = tmp_path / "SOUL.md"
            customized = soul.read_text(encoding="utf-8").replace("Fenko", "Juniper", 1)
            soul.write_text(customized, encoding="utf-8")
            _ensure_default_soul_md(tmp_path)
            assert soul.read_text(encoding="utf-8") == customized
            assert load_soul_md(home_override=tmp_path) == customized


    def test_upgrades_legacy_template_soul_md(self, tmp_path):
        # Older installers seeded a comment-only scaffold that shadowed the
        # runtime default. A SOUL.md still matching that scaffold carries no
        # user persona and should be upgraded in place to DEFAULT_SOUL_MD.
        from hermes_cli.default_soul import DEFAULT_SOUL_MD, _LEGACY_TEMPLATE_SOULS

        with patch.dict(os.environ, {"HERMES_HOME": str(tmp_path)}):
            soul_path = tmp_path / "SOUL.md"
            soul_path.write_text(_LEGACY_TEMPLATE_SOULS[0] + "\n", encoding="utf-8")
            ensure_hermes_home()
            assert soul_path.read_text(encoding="utf-8") == DEFAULT_SOUL_MD

    # The pre-#95681 DEFAULT_SOUL_MD text, hardcoded (not read from the
    # module) so this fixture keeps testing the OLD text regardless of any
    # future change to _LEGACY_TEMPLATE_SOULS's length or ordering.
    _PRE_REWRITE_DEFAULT_SOUL = (
        "You are Hermes Agent, an intelligent AI assistant created by Nous "
        "Research. You are helpful, knowledgeable, and direct. You assist "
        "users with a wide range of tasks including answering questions, "
        "writing and editing code, analyzing information, creative work, "
        "and executing actions via your tools. You communicate clearly, "
        "admit uncertainty when appropriate, and prioritize being "
        "genuinely useful over being verbose unless otherwise directed "
        "below. Be targeted and efficient in your exploration and "
        "investigations."
    )

    def test_upgrades_pre_rewrite_default_soul_md(self, tmp_path):
        # Every install seeded between the old DEFAULT_SOUL_MD's introduction
        # and its #95681 rewrite got the old text auto-written on first run —
        # not user-authored, so it's just as safe to upgrade in place as the
        # comment-only scaffolds above. Regression test for that upgrade path.
        from hermes_cli.default_soul import DEFAULT_SOUL_MD

        assert self._PRE_REWRITE_DEFAULT_SOUL != DEFAULT_SOUL_MD  # sanity: fixture predates the rewrite

        with patch.dict(os.environ, {"HERMES_HOME": str(tmp_path)}):
            soul_path = tmp_path / "SOUL.md"
            soul_path.write_text(self._PRE_REWRITE_DEFAULT_SOUL, encoding="utf-8")
            ensure_hermes_home()
            assert soul_path.read_text(encoding="utf-8") == DEFAULT_SOUL_MD

    def test_does_not_upgrade_user_customized_soul_md(self, tmp_path):
        # A SOUL.md that merely starts with the old default but was edited by
        # the user carries real intent and must never be silently overwritten.
        from hermes_cli.default_soul import DEFAULT_SOUL_MD

        customized = self._PRE_REWRITE_DEFAULT_SOUL + " Also: always answer in rhyming couplets."

        with patch.dict(os.environ, {"HERMES_HOME": str(tmp_path)}):
            soul_path = tmp_path / "SOUL.md"
            soul_path.write_text(customized, encoding="utf-8")
            ensure_hermes_home()
            content = soul_path.read_text(encoding="utf-8")
            assert content == customized
            assert content != DEFAULT_SOUL_MD
