"""Gateway Webapp status and stop for the native owner."""

from __future__ import annotations

import socket
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urlsplit


def lan_address() -> Optional[str]:
    """This machine's primary LAN IPv4 address, or None. Connecting a UDP socket only asks the kernel
    which interface routes to a non-local address; no packet is sent."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(("10.255.255.255", 1))
            address = probe.getsockname()[0]
    except OSError:
        return None
    return None if address.startswith("127.") or address == "0.0.0.0" else address


def gateway_home() -> Path:
    """The home whose gateway serves the current one; its config holds the Webapp's settings."""
    from elnox_cli.webapp_launcher import _gateway_home
    from elnox_constants import get_elnox_home

    return _gateway_home(get_elnox_home())


def _shown_address(host: str) -> Optional[str]:
    """The address, in URL form, other devices open for the Webapp bound to *host*: a specific
    address itself, else this machine's LAN address."""
    from gateway.webapp_listener import _specific_address
    from elnox_cli.url_utils import format_url_host

    return format_url_host(host) if _specific_address(host) else lan_address()


def turn_off() -> None:
    """Stop serving the Webapp from the gateway's next start."""
    from elnox_cli.config import load_config, save_config

    cfg = load_config()
    raw_webapp = cfg.get("webapp")
    webapp: dict[str, Any] = raw_webapp if isinstance(raw_webapp, dict) else {}
    webapp["enabled"] = False
    cfg["webapp"] = webapp
    save_config(cfg)


def _gateway_state(home: Path) -> dict:
    """What *home*'s gateway serves now (``serving``, ``starting``, ``off``, ``unavailable`` with a
    ``reason``, or ``stopped`` when none answers). It reads the config at start, so it can lag until a
    restart; a gateway older than the Webapp serves none (``off``, with the restart as the reason)."""
    from elnox_cli.webapp_launcher import OLDER_GATEWAY, GatewayUnreachable, _control, older_gateway

    try:
        response = _control(home, "webapp-status")
    except GatewayUnreachable:
        return {"state": "stopped", "url": None, "reason": None}
    if older_gateway(response):
        return {"state": "off", "url": None, "reason": OLDER_GATEWAY}
    if not response.get("ok"):
        return {"state": "unavailable", "url": None, "reason": str(response.get("error") or "")}
    return dict(response["result"])


def _mode(settings) -> Optional[str]:
    """Who the configured Webapp serves: ``public`` (its own URL pins the callback and Host),
    ``lan`` (a wildcard bind, or one specific address of this machine), ``local`` (a loopback bind, as
    ``elnox webapp`` sets it up), or None when it is off."""
    from gateway.webapp_listener import _is_wildcard, _specific_address

    if not settings.enabled:
        return None
    if settings.public_url:
        return "public"
    return "lan" if _is_wildcard(settings.host) or _specific_address(settings.host) else "local"


def access_status() -> dict:
    """Everything the Web Access pane shows, read for the gateway home in scope. The ``webapp:``
    block is read once, by the gateway's own reader, so the pane shows the address and port the
    gateway will serve, and no public URL it would refuse."""
    from gateway.webapp_listener import webapp_settings

    home = gateway_home()
    settings = webapp_settings(home)
    return {
        "enabled": settings.enabled,
        "mode": _mode(settings),
        "port": settings.port,
        "gateway": _gateway_state(home),
        "lan_address": _shown_address(settings.host),
        "public_url": settings.public_url,
    }


def serves_config(status: dict) -> bool:
    """Whether the gateway in *status* (:func:`access_status`) serves the Webapp its config turns
    on, on the configured port, so it has restarted onto that config. The pane decides the same way."""
    gateway = status["gateway"]
    if not status["enabled"] or gateway.get("state") != "serving" or not gateway.get("url"):
        return False
    try:
        return urlsplit(gateway["url"]).port == status["port"]
    except ValueError:  # an address with no readable port is not one this config names
        return False

