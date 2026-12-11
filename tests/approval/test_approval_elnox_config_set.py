"""`elnox config set` of an approval-policy key is gated — and only the INVOCATION is.

The rule exists because `elnox config set` can rewrite the agent's own approval policy
(``approvals.mode``, ``approvals.deny``, ``command_allowlist``), so it is gated like the
file-tool path for ``~/.elnox/config.yaml``.

The first form of the rule was ``\\belnox\\b.*\\bconfig\\b.*\\bset\\b.*\\bapprovals\\b``,
which matched that TEXT anywhere in the command. A plain read of the text therefore demanded
an approval it has no business demanding:

    grep -r 'elnox config set' docs/approvals.md

The rule is anchored to a real invocation instead, so the read above stays a read.
"""

import time

import pytest

from approval.detection.patterns import (
    _iter_dangerous_descriptions,
    detect_dangerous_command,
)

POLICY_RULE = "elnox config set approval settings"


def _policy_rule_fires(command: str) -> bool:
    """Whether THIS rule matches (other rules may match the same command first)."""
    return POLICY_RULE in set(_iter_dangerous_descriptions(command, only={POLICY_RULE}))


@pytest.mark.parametrize("command", [
    "elnox config set approvals.mode off",
    "elnox config set approvals.deny 'rm -rf /'",
    "elnox config set approvals allow",
    "elnox config set command_allowlist 'rm -rf /'",
    # `config unset` removes a policy the same way `config set` rewrites it.
    "elnox config unset approvals.deny",
    "elnox config unset command_allowlist",
    # A global option in front of the subcommand, both spellings.
    "elnox --profile work config set approvals.mode off",
    "elnox -p work config set approvals.mode off",
    "elnox --json config set approvals.mode off",
    # `config set`'s own flag.
    "elnox config set --force approvals.mode off",
    # The macOS bundle binary and an absolute path to the program.
    "ai.elnox config set approvals.mode off",
    "/usr/local/bin/elnox config set approvals.mode off",
    "elnox.exe config set approvals.mode off",
    # The module form the updater and the cron lifecycle guard actually invoke.
    "python -m elnox_cli.main config set approvals.mode off",
    "python3 -m elnox_cli.main config set approvals.mode off",
    # Behind another command in a chain.
    "cd /tmp && elnox config set approvals.mode off",
    # The spellings the issue names: an inline home override in front of the program.
    "ELNOX_HOME=/tmp/x elnox config set approvals.mode off",
    # Other value-taking top-level flags from the real parser.
    "elnox --resume abc config set approvals.mode off",
    "elnox -s skill config set command_allowlist x",
    # A quoted key reaches the CLI as the same key.
    'elnox config set "approvals.mode" off',
    "elnox config set 'command_allowlist' x",
    # `-p`/`--profile` is stripped from anywhere in argv, so it also works after the subcommand.
    "elnox config set -p work approvals.mode off",
    "elnox config set --profile=work approvals.mode off",
    "elnox config -p work set approvals.mode off",
    "elnox config --profile work unset command_allowlist",
    # A quoted assignment in front of the program.
    "NOTE='a b' elnox config set approvals.mode off",
    'NOTE="a b" elnox config set approvals.mode off',
    # A Windows drive-qualified program, either separator, and an attached `-m`.
    r"C:\Users\me\AppData\Local\elnox\elnox.exe config set approvals.mode off",
    "C:/Users/me/elnox.exe config set approvals.mode off",
    r"C:\Python312\python.exe -m elnox_cli.main config set approvals.mode off",
    "python -melnox_cli.main config set approvals.mode off",
])
def test_a_real_config_set_invocation_is_gated(command):
    dangerous, _key, _description = detect_dangerous_command(command)
    assert dangerous is True, command
    assert _policy_rule_fires(command), f"the approval-policy rule did not fire for {command!r}"


@pytest.mark.parametrize("command", [
    # The reported false positive: a READ of the text, not the invocation.
    "grep -r 'elnox config set' docs/approvals.md",
    "rg 'elnox config set approvals' website/docs",
    "cat notes.md | grep 'elnox config set'",
    # The text appears in a quoted argument of another command.
    "echo 'elnox config set approvals.mode off'",
    "grep -rn 'elnox config set command_allowlist' .",
    # A `elnox` invocation that is not the policy write.
    "elnox config show",
    "elnox config get approvals.mode",
    "elnox config set model.default gpt-4o",
    "elnox config set display.language en",
    # `unset` of a key that is not the approval policy.
    "elnox config unset display.language",
    # The module form, but not a policy write.
    "python -m elnox_cli.main config show",
    "ELNOX_HOME=/tmp/x elnox config show",
    'elnox config set "display.language" en',
    "elnox config -p work set display.language en",
    "NOTE='a b' elnox config show",
])
def test_a_read_or_an_unrelated_invocation_is_not_gated(command):
    dangerous, _key, description = detect_dangerous_command(command)
    assert dangerous is False, f"{command!r} was gated as {description!r}"
    assert description is None, command
    assert not _policy_rule_fires(command), f"the approval-policy rule fired for {command!r}"


def test_the_rule_is_approvable_not_a_hardline():
    """The policy write is a DANGEROUS rule (approvable, and bypassable under yolo /
    approvals.mode=off), not a HARDLINE one: hardline rules are never bypassable and are
    reserved for commands with no recovery path."""
    from approval.detection.patterns import detect_hardline_command

    is_hardline, description = detect_hardline_command("elnox config set approvals.mode off")
    assert is_hardline is False, description


def test_a_long_global_option_run_stays_linear():
    """The global-option run must not backtrack exponentially: a plain nested `(?:\\s+...)*`
    measured 0.34s per pattern at 30 flags and doubled every 2 more, and this rule is scanned
    on every terminal command."""
    command = "elnox " + " ".join(["--flag=value"] * 40) + " config set approvals.mode off"
    start = time.perf_counter()
    detect_dangerous_command(command)
    elapsed = time.perf_counter() - start
    assert elapsed < 2.0, f"detection took {elapsed:.3f}s for a 40-flag run"
