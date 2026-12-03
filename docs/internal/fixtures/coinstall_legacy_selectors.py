"""Check hypothetical launch shapes against v0.23.6's real, read-only classifiers.

From the checkout use an isolated editable Python environment and run this file
with PYTHONPATH=. . Inputs are synthetic strings. No OS objects are queried.
"""
from gateway.status import looks_like_gateway_runtime_command_line
from hermes_cli.gateway_windows import hermes_owns_windows_service
from hermes_cli.main_dashboard import _parse_dashboard_runtime
from hermes_cli.update_cmd_windows import _hermes_holder_subcommand


def main():
    for entry, selected in [
        ("/fixture/hermes/bin/hermes", True),
        ("/fixture/elnox/python -m hermes_cli.main", True),
        ("/fixture/elnox/bin/elnox", False),
        ("/fixture/elnox/python -m elnox_entry", False),
    ]:
        command = f"{entry} gateway run"
        assert looks_like_gateway_runtime_command_line(command) == selected, command
        assert (_hermes_holder_subcommand(command) == "gateway") == selected, command
        assert (_parse_dashboard_runtime(f"{entry} dashboard") is not None) == selected
    roots = ("C:/fixture/Hermes",)
    assert hermes_owns_windows_service("HermesGateway", "C:/fixture/elnox/runner.exe", roots)
    assert hermes_owns_windows_service("ElnoxGateway", "C:/fixture/Hermes/bin/runner.exe", roots)
    assert not hermes_owns_windows_service("ElnoxGateway", "C:/fixture/elnox/bin/runner.exe", roots)
    print("Four launcher shapes and three SCM ownership cases passed.")


if __name__ == "__main__":
    main()
