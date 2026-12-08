# elnox CLI Reference

Live sources when anything looks stale: `elnox --help`, `elnox <command> --help`,
https://hermes-agent.nousresearch.com/docs/reference/cli-commands

### Global Flags

```
elnox [flags] [command]        (no subcommand = interactive chat)

  --version, -V             Show version
  -z, --oneshot PROMPT      One-shot: print ONLY the final response (for scripts/pipes)
  -m MODEL  --provider P    Model/provider override for this invocation
  -t, --toolsets LIST       Comma-separated toolsets for this invocation
  --resume, -r SESSION      Resume session by ID or title
  --continue, -c [NAME]     Resume by name, or most recent session
  --worktree, -w            Isolated git worktree mode (parallel agents)
  --skills, -s SKILL        Preload skills (comma-separate or repeat)
  --profile, -p NAME        Use a named profile
  --yolo                    Skip dangerous command approval
  --tui / --cli             Force the Ink TUI / classic REPL
  --ignore-rules            Skip AGENTS.md/SOUL.md/memory/skill injection
  --safe-mode               Disable ALL customizations (troubleshooting)
  --pass-session-id         Include session ID in system prompt
```

### Chat

```
elnox chat [flags]
  -q, --query TEXT          Single query, non-interactive
  --image PATH              Attach a local image to a single query
  -Q, --quiet               Suppress banner, spinner, tool previews
  --checkpoints             Enable filesystem checkpoints (/rollback)
  --max-turns N             Cap tool-calling iterations
  --source TAG              Session source tag (default: cli)
```
(plus the global flags above)

### Configuration

```
elnox setup [section]      Wizard (model|tts|terminal|gateway|tools|agent)
elnox model                Interactive model/provider picker
elnox fallback [add|remove|list]  Fallback provider chain
elnox config [show|edit|get|set|unset|path|env-path|check|migrate]
elnox login / logout       OAuth sign-in / clear stored auth
elnox doctor [--fix]       Check dependencies and config
elnox status [--full]      Component summary (--full: every section)
```

### Tools & Skills

```
elnox tools [list|enable NAME|disable NAME]   Per-platform toolsets (curses UI with no args)

elnox skills list|browse|search QUERY|inspect ID
elnox skills install ID    Hub identifier OR a direct https://…/SKILL.md URL
elnox skills config        Enable/disable skills per platform
elnox skills check|update|uninstall|publish PATH
elnox skills tap add REPO  Add a GitHub repo as a skill source
elnox bundles              Skill bundles (one /<name> alias loads several skills)
```

### MCP Servers

```
elnox MCP add NAME (--url or --command) | remove | list | test NAME
elnox MCP add NAME --url URL --auth oauth   Remote server with OAuth sign-in
elnox MCP configure NAME             Toggle tool selection
elnox mcp-serve                      Run elnox as an MCP server (mcp-serve plugin)
```
Details (transport, tool discovery): `references/native-mcp.md`.

### Gateway (Messaging Platforms)

```
elnox gateway run|install|start|stop|restart|status|setup
```

20+ platforms: Telegram, Discord, Slack, WhatsApp (Baileys + Business Cloud API), iMessage (Photon — `elnox photon setup`), Signal, Email, SMS, Matrix, Mattermost, Teams, LINE, SimpleX, ntfy, Google Chat, Home Assistant, DingTalk, Feishu, WeCom, Weixin, API Server, Webhooks. Open WebUI connects via the API Server adapter. Most adapters ship under `plugins/platforms/`.
Docs: https://hermes-agent.nousresearch.com/docs/user-guide/messaging/

### Sessions

```
elnox sessions list|browse|rename ID TITLE|delete ID|export OUT|prune|stats
```

### Cron / Webhooks

```
elnox cron list|create SCHED|edit ID|pause|resume|run ID|remove|status
    Schedules: '30m', 'every 2h', '0 9 * * *', ISO timestamp
elnox webhook subscribe NAME|list|remove NAME|test NAME
```
Webhook payloads/routes: `references/webhooks.md`.

### Profiles

```
elnox profile list|create NAME (--clone|--clone-all|--clone-from)|use|show|delete
elnox profile rename A B | alias NAME | export NAME | import FILE
elnox profile migrate-identity A B   Retry a completed rename's session/routing identity migration
```

### Credentials & Pools

```
elnox auth                 Interactive credential manager
elnox auth add [PROVIDER]  Add OAuth or API-key credential (nous, openai-codex, qwen-oauth, …)
elnox auth list|remove P IDX|reset PROVIDER|status
```
Multiple credentials per provider form a pool that rotates automatically and skips exhausted keys.

### Other

```
elnox desktop / gui        Native desktop app
elnox dashboard            Web admin panel + embedded chat (--stop / --status)
elnox proxy                OpenAI-compatible local proxy backed by an OAuth provider
elnox portal               Quick setup / sign in via Nous Portal
elnox kanban <verb>        Multi-agent work-queue board
elnox project              Named multi-folder workspaces (see references/projects-and-folders.md)
elnox skin list|use|set    Switch/tweak skins (see references/themes.md)
elnox pets <verb>          Pet mascots (see references/petdex.md)
elnox memory setup|status|off|reset   Memory provider
elnox secrets bitwarden|onepassword   External secret stores
elnox moa                  Mixture-of-Agents slots
elnox hooks / security / backup / import / checkpoints / console
elnox logs [-f] [errors]   View agent/error logs
elnox send                 One-off message through a gateway platform
elnox pairing / plugins / insights / journey / computer-use
elnox acp                  ACP server (IDE integration)
elnox completion bash|zsh|fish
elnox update / uninstall
```

Plugin- and provider-supplied subcommands (e.g. `elnox photon setup`) only appear once their plugin is installed/active. Importing from OpenClaw, Claude Code, Codex CLI or Cursor (`elnox import-agent <agent>`, plus the older `elnox claw migrate|cleanup`) comes from the `agent-importers` plugin; a fresh `elnox setup` that finds one of those agents offers to install it.

### Where to Find Things

| Looking for... | Location |
|---|---|
| Config options | `elnox config edit` · [Configuration docs](https://hermes-agent.nousresearch.com/docs/user-guide/configuration) |
| Tools / toolsets | `elnox tools list` · [Tools reference](https://hermes-agent.nousresearch.com/docs/reference/tools-reference) |
| Skills catalog | `elnox skills browse` · [Skills catalog](https://hermes-agent.nousresearch.com/docs/reference/skills-catalog) |
| Provider setup | `elnox model` · [Providers guide](https://hermes-agent.nousresearch.com/docs/integrations/providers) |
| Env variables | `elnox config env-path` · [Env vars reference](https://hermes-agent.nousresearch.com/docs/reference/environment-variables) |
| Gateway logs | `~/.elnox/logs/gateway.log` (or `elnox logs`) |
| Sessions | `elnox sessions browse` (reads state.db) |
