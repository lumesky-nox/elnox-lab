"""Human CLI and ACP labels keep the inherited executable names."""

import pytest

from acp_adapter.entry import _parse_args
from hermes_cli._parser import build_top_level_parser
from hermes_cli._startup_fast import print_fast_version_info


def test_cli_help_describes_the_product_and_compatibility_command():
    parser, _, _ = build_top_level_parser()
    output = parser.format_help()
    assert "usage: hermes" in output
    assert "elnox — AI assistant" in output
    assert "requires an approved channel" in output


def test_version_output_is_branded(capsys):
    print_fast_version_info(check_updates=False)
    assert capsys.readouterr().out.startswith("elnox v")


def test_acp_help_is_branded_without_renaming_the_editor_command(capsys):
    with pytest.raises(SystemExit) as exit_status:
        _parse_args(["--help"])
    assert exit_status.value.code == 0
    output = capsys.readouterr().out
    assert "usage: hermes-acp" in output
    assert "Run elnox ACP over stdio." in output
    assert "--setup" in output
