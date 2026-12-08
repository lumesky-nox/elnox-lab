# Nous endpoint map

These are default addresses or templates confirmed from the pinned source. Effective addresses can depend on config, credentials, environment, and server responses. Route families below are recorded as service groups in the inventory.

| Surface | Endpoint or address | Evidence |
|---|---|---|
| Device OAuth, exchange, and refresh | `https://portal.nousresearch.com/api/oauth/device/code`, `/api/oauth/token` | [Device request](../../hermes_cli/auth_device_flow.py#L308) · [Refresh](../../hermes_cli/auth_nous.py#L842) |
| Account grant | `/api/oauth/account` | [Caller](../../hermes_cli/nous_account.py#L612) |
| Guest bootstrap | `/api/anonymous/create`, `/api/anonymous/token` | [Contract and callers](../../hermes_cli/anon_auth.py#L1) |
| Inference | `https://inference-api.nousresearch.com/v1`, `https://welcome-api.nousresearch.com/v1` | [Defaults](../../hermes_cli/auth_constants.py#L54) |
| Account and billing UI | Portal `/billing` and `/manage-subscription`; HTTP API `/api/billing/{state,subscription,charge,...}` | [UI destinations](../../hermes_cli/portal_cli.py#L10) · [API calls](../../hermes_cli/nous_billing.py#L345) |
| Hosted machine control and data | Portal `/api/agents`, `/api/agents/eligibility`, `/api/agents/{id}`, `/api/agents/{id}/start`; allocated `*.agents.nousresearch.com` and staging suffix | [Control plane](../../hermes_cli/cloud_agents/portal.py#L181) · [Host recognition](../../apps/shared/src/hermes-cloud.ts#L8) |
| Gateway sign-in registration | Portal `/api/oauth/self-hosted-client`; local or exposed Webapp `/auth/callback` | [Registration](../../hermes_cli/dashboard_register.py#L58) · [Callback validation](../../hermes_cli/webapp_access.py#L106) |
| Managed vendor calls | `https://{vendor}-gateway.nousresearch.com`, overridable | [URL composition](../../tools/managed_tool_gateway.py#L137) |
| Remote config | `https://config-config.nousresearch.com` with configured backend request path | [Client](../../plugins/config_backends/remote/client.py#L20) |
| Telegram pairing | `https://setup.hermes-agent.nousresearch.com/v1/telegram/pairings`, then `/{pairing_id}` | [Base](../../hermes_cli/telegram_managed_bot.py#L17) · [Calls](../../hermes_cli/telegram_managed_bot.py#L88) |
| Diagnostics and telemetry | Portal `/api/diagnostics/upload-url`; `https://telemetry.nousresearch.com/v1/telemetry` | [Diagnostics](../../hermes_cli/diagnostics_upload.py#L13) · [Telemetry](../../hermes_cli/observability/shared_metrics_send_config.py#L15) |
| Docs and hosted installers | `https://hermes-agent.nousresearch.com/docs/`, `/docs/llms.txt`, `/docs/llms-full.txt`, `/install.sh`, `/install.ps1` | [Skills index](../../skills/autonomous-ai-agents/hermes-agent/SKILL.md#L31) · [Install references](../../hermes_cli/uninstall.py#L1245) |
| Marketplace and catalog | `https://hermesagent.com/marketplace`; `https://hermes-agent.nousresearch.com/docs/api/plugin-catalog.json` | [Market link](../../website/docusaurus.config.ts#L187) · [Catalog URL](../../hermes_cli/plugin_catalog.py#L41) |
| Releases, mirror and recommendations | `https://hermes-assets.nousresearch.com`, `https://web-assets.nousresearch.com/dynamic`, `https://github.com/NousResearch/hermes-agent` and its public raw/API forms | [Release readers](../../hermes_cli/source_releases.py#L16) · [Mirror](../../pm/artifact-mirror.json#L2) · [Recommendations](../../hermes_cli/models.py#L351) |
| MCP client identity metadata | `https://nousresearch.github.io/hermes-agent/docs/oauth/client-metadata.json` | [OAuth flow](../../tools/mcp/auth/flows.py#L628) |

The [inventory](../inventory.csv) records URL literals independently of reviewed service groups. For example, a Nous URL in `HTTP-Referer` on a request to a different provider is request metadata. The destination receives that string, and its presence alone does not establish a call to Nous. [Header construction](../../agent/anthropic_adapter.py#L409)
