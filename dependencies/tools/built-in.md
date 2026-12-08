# Built-in tools and tool exposure

The registry declares built-in import order and skips individual modules when their imports fail. Tool definitions are filtered through the active surface, toolsets, available backends and session scope. Plugin-registered tools and MCP-discovered schemas use related registry paths. Tool exposure and authorization are separate decisions. [Built-in module list](../../tools/registry.py#L83) · [Import and fallback](../../tools/registry.py#L129) · [Definitions](../../tools/registry.py#L954) · [Toolsets](../../toolsets.py) · [Execution gate](../../agent/tool_executor.py#L684)

| Tool families | Local and remote boundary |
|---|---|
| Files, terminal, process, workspace, project and goals | Internal capabilities call local filesystem or the selected execution backend. Tool availability and permissions are scoped to the session. [File tools](../../tools/file_tools.py) · [Terminal](../../tools/terminal_tool.py#L1614) |
| Memory, session search, cron, service workflows | Profile storage and local scheduling drive these families. Plugins may add external memory or platform delivery. [Storage assembly](../../persistence_assembly.py#L221) · [Cron tool](../../tools/cronjob_tools.py) |
| Skills and delegation | Built-in skill tools resolve disk content. Delegate tasks use existing tool scope and model routing. Linked or third-party skills may describe further dependencies. [Skill loader](../../tools/skills_tool.py#L735) · [Delegation tool](../../tools/delegate_task_tool.py) |
| Web, browser, image, speech, video | Configured adapters provide actual service calls. Managed Nous, direct vendor credentials, local browser, or a local model can be distinct routes. [Web dispatcher](../../tools/web_tools.py#L310) · [Browser route](../../tools/browser_use_cli.py#L395) · [Image tool](../../tools/image_generation_tool.py) |
| UI tools | Desktop/TUI navigation, panes, preview, theme and tour tools depend on client capabilities and the gateway connection. They are not automatically exposed on every surface. [Preview tool](../../tools/preview_tool.py) · [Tour tool](../../tools/tour_tool.py) |

The inventory contains literal registrations, declared modules, and reviewed external backends. An exact live tool set would require a surface, selected profile, permissions, plugin state and any connected MCP servers. It was not evaluated during this audit.
