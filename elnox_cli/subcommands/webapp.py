"""``elnox webapp``: open the Desktop workspace in a browser, served by the gateway."""

from __future__ import annotations

from typing import Callable


def _cmd_webapp_password(args):
    from elnox_cli.dashboard_password import cmd_webapp_password

    return cmd_webapp_password(args)


def build_webapp_parser(
    subparsers,
    *,
    cmd_webapp: Callable,
    cmd_webapp_password: Callable | None = None,
) -> None:
    parser = subparsers.add_parser(
        "webapp",
        help="Open the Elnox Desktop workspace in a browser",
        description=(
            "Open the Elnox Desktop workspace in a browser. The gateway serves it when "
            "webapp.enabled is true in config.yaml; this command turns that on when it is off, builds "
            "the bundle when needed, starts the gateway (restarting it once when it runs from before the "
            "change) and opens a one-use sign-in link."
        ),
    )
    parser.add_argument("--host", default=None,
                        help="Address the gateway serves the Webapp on, saved as webapp.host (default 127.0.0.1; "
                             "an address beyond this machine needs sign-in)")
    parser.add_argument("--port", type=int, default=None,
                        help="Port the gateway serves the Webapp on, saved as webapp.port (default 9120)")
    parser.add_argument("--no-open", action="store_true", help="Print the one-use link instead of opening a browser")
    parser.add_argument("--force-build", action="store_true",
                        help="Rebuild the Webapp bundle even when its build receipt is current")
    parser.add_argument("--skip-build", action="store_true", help="Use the existing Webapp bundle as is")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--build-only", action="store_true", help="Build the Webapp bundle and stop")
    action.add_argument("--status", action="store_true", help="Show whether the gateway is serving the Webapp")
    action.add_argument("--sign-out", action="store_true",
                        help="Sign out every Webapp tab (each needs a new link from elnox webapp)")
    parser.set_defaults(func=cmd_webapp)

    webapp_subparsers = parser.add_subparsers()

    password_parser = webapp_subparsers.add_parser(
        "password",
        help="Set or change the Webapp username and password",
        description=(
            "Set or change the username and password for the gateway Webapp sign-in gate. Stores only "
            "an scrypt password hash (config.yaml, dashboard.basic_auth) and creates a signing secret "
            "when missing. Reads the password from a hidden prompt, or from standard input with "
            "--password-stdin; never from the command line. Restart the gateway to apply changes."
        ),
    )
    password_parser.add_argument(
        "--username",
        default=None,
        help="Username to sign in with (default: the configured one, else 'admin')",
    )
    password_parser.add_argument(
        "--password-stdin",
        dest="password_stdin",
        action="store_true",
        help="Read the password from the first line of standard input (for scripts and UIs)",
    )
    password_parser.set_defaults(func=cmd_webapp_password or _cmd_webapp_password)
