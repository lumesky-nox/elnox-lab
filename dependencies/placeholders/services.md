# Services and shared dependencies

The [change log](nous-changes.md) and [registry](placeholders.csv) distinguish removed entry points from systems still present in source.

| Remaining functional group | Why it remains |
|---|---|
| Portal credentials, refresh and entitlement | Shared provider, gateway and profile state still references the legacy OAuth storage and account helpers. The normal login and inference entry points were removed or blocked. Some old states can still activate shared callers. |
| Existing Cloud routing, transfer and gateway registration | Saved connection, Webapp relay and terminal access code mix generic SSH or user-owned remotes with hosted identity. Removing Cloud entirely requires handling persisted connection state while preserving the independent transport and auth boundary. |
| Account-backed connectors | Existing connector tooling dispatches both managed calls and independent MCP. The guest eligibility gate and main managed tool resolvers are off, while existing authenticated connector consumers and direct hosted clients remain. |
| Local runtime and model metadata | The default remote combined catalog was disconnected. The local-model runtime catalog retains the upstream distribution source, and legacy Nous recommendation and account metadata code remains. |
| MCP OAuth client identity | Some independent MCP providers rely on the published Client ID Metadata Document. Changing the URL requires an owned document and a decision on existing registrations and authorization. Generic MCP auth was preserved. |
| Legacy update and production tooling | Source release channels were disconnected from Nous, but legacy Git sync/repair, package manifests and inherited distribution infrastructure still carry upstream references. |

The Remote Config credential destination policy, redirect refusal, local configuration, independent credentials and consent handling were preserved. The old managed Remote Config endpoint is refused. Shared metrics have no default destination, and Telegram can still be set up with a manually supplied bot token. No analysis of live account data, credentials or outbound traffic was performed.
