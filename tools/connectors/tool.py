#!/usr/bin/env python3
"""Enable or authorize a configured native MCP server."""

from typing import Any, Callable, Optional

from tools.connectors.catalog_tool import MANAGE_CATALOG_SCHEMA, manage_catalog
from tools.connectors.mcp import _configured_names, run_mcp_operation
from tools.registry import registry, tool_error

MCP_ACTIONS = ("enable", "authorize")


def manage_connections(
    args: dict[str, Any],
    *,
    mcp_backend: Optional[Any] = None,
    session_id: Optional[str] = None,
    tool_call_id: Optional[str] = None,
    connection_callback: Optional[Callable[[dict[str, Any]], Optional[str]]] = None,
) -> str:
    action = str(args.get("action") or "").strip().lower()
    if action not in MCP_ACTIONS:
        return tool_error("Choose enable or authorize for a configured MCP server. "
                          "Add a new server with `elnox mcp add` or in Connections.")
    raw = args.get("connectors")
    if not isinstance(raw, list) or not raw:
        return tool_error("Provide 'connectors' as a non-empty list of {name, mcp: true} targets.")
    names: list[str] = []
    for target in raw:
        if (not isinstance(target, dict) or set(target) != {"name", "mcp"}
                or target["mcp"] is not True or not isinstance(target["name"], str)
                or not (name := target["name"].strip().lower())):
            return tool_error("Each target must name a configured MCP server with {name, mcp: true}. "
                              "URLs, transport and credentials are never accepted by this tool.")
        if name not in names:
            names.append(name)
    return run_mcp_operation(names, action, backend=mcp_backend,
                             connection_callback=connection_callback, session_id=session_id,
                             tool_call_id=tool_call_id)


MANAGE_CONNECTIONS_SCHEMA = {
    "name": "manage_connections",
    "description": (
        "Enable a disabled configured MCP server, or authorize one through its OAuth flow. "
        "The user adds new servers through Connections or `elnox mcp add`. "
        "The approval card waits for the user; if a link is returned, ask the user to open it. "
        "Do not repeat a skipped or timed-out request unless the user asks again. "
        "Connected tools are available through tool_describe/tool_call. This tool cannot remove "
        "servers, revoke access, or change server URLs or credentials."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "action": {"type": "string", "enum": list(MCP_ACTIONS)},
            "connectors": {"type": "array", "minItems": 1, "items": {
                "type": "object",
                "properties": {"name": {"type": "string"}, "mcp": {"type": "boolean", "enum": [True]}},
                "required": ["name", "mcp"], "additionalProperties": False,
            }},
        },
        "required": ["action", "connectors"],
    },
}


def _native_servers_configured() -> bool:
    return bool(_configured_names())


registry.register(
    name="manage_connections", toolset="connections", schema=MANAGE_CONNECTIONS_SCHEMA,
    handler=lambda args, **kw: manage_connections(
        args, session_id=kw.get("session_id"), tool_call_id=kw.get("tool_call_id"),
    ),
    check_fn=_native_servers_configured,
    emoji="🔗",
)

# Registry dispatch has no card callback, so it answers with the CLI pointer.
registry.register(
    name="manage_catalog",
    toolset="catalog",
    schema=MANAGE_CATALOG_SCHEMA,
    handler=lambda args, **kw: manage_catalog(args, session_id=kw.get("session_id")),
    emoji="🧩",
)
