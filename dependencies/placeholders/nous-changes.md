# Nous change log

## Final removal pass

Application commit: [ce9d6d62c382b4db636e78a97170c9e8e352b1be](https://github.com/lumesky-nox/elnox-lab/commit/ce9d6d62c382b4db636e78a97170c9e8e352b1be).

The continuation changed 24 paths, deleted two additional Nous-exclusive source files and closed 16 integration surfaces, counted as distinct routes or services in the appended registry entries. It added no public placeholders. The two deletions were the hosted agent lifecycle facade and hosted transfer implementation. Every file, hunk and deleted declaration is included in the [change ledger](source-change-ledger.md).

- Portal guest creation and exchange, device authorization, refresh, inference credentials, account and billing transport, and new Webapp client registration now refuse before the relevant Nous request. Existing credential files were left in place.
- Cloud lifecycle transport and Desktop discovery/sign-in were disconnected. Desktop and Webapp settings no longer mount hosted machine panels. Generic remote and SSH transport remain. Saved Cloud entries and compatibility code can still be present.
- Hosted connector and managed bearer requests no longer resolve hosted credentials or dispatch through the MCP tool. Existing MCP enable/authorize and direct vendor credential paths remain.
- Nous recommendations, pricing and upstream local-catalog refresh were withdrawn. The packaged local-model catalog remains. Git sync now uses an explicitly configured non-Nous upstream only.

The [updated service map](services.md) identifies residual dependencies and Phase 4 checks. The [plugin report](plugins.md) records the Google plugin regression and other excluded entries. This pass used static inspection only.

## Original Phase 2 implementation record

Five Nous-exclusive source files were removed. These were `elnox_cli/portal_cli.py`, `elnox_cli/subcommands/cloud.py`, `elnox_cli/cloud_agents/cli.py`, `elnox_cli/web_routers/cloud.py` and `elnox_cli/diagnostics_upload.py`. The registry counts 20 removed or disabled integration surfaces, including separate onboarding, inference, upload and publishing-consumer paths. Some removals are entry-point changes while the shared implementation and stored state still exist.

| Area | Change in the application branch | User effect and remaining work |
|---|---|---|
| Guest and onboarding | Disabled guest eligibility in `elnox_cli/anon_auth.py`, removed the free trial choice in CLI setup and removed the desktop Nous featured sign-in fallback. Removed automatic welcome inference provider selection. | Configure an independent provider. Existing guest state and helper code remain. Some legacy Desktop trial copy and state consumers are still present. |
| Portal and billing | Removed the portal command, `setup --portal`, `auth add nous`, the Web OAuth device start and handoff handlers, the Portal status API and Nous billing/subscription RPCs. | Portal onboarding, top-up and subscription actions are unavailable through these entry points. Legacy credential storage, refresh and entitlement consumers remain. Existing credentials were left in place. |
| Main and auxiliary inference | Removed the normal Nous provider choices and filtered Nous alias resolution and auxiliary text/vision selection. | A profile configured for Nous needs another provider. Local models, other provider selectors and independent OAuth remain in source. Model recommendation and credential helpers still have legacy consumers. |
| Cloud | Removed dedicated CLI and Web API handlers, boot machine listing, post-login machine discovery and the Cloud choice in new Desktop connection setup. | New dedicated Cloud setup and control routes are gone. Saved connection compatibility, token exchange, Cloud transfer, discovery helpers and some Desktop UI are still coupled to remote gateways. Generic SSH and user-owned remote gateways were retained. |
| Tools and plugins | Disabled managed vendor gateway selection and the separate free Perplexity route. Removed live plugin catalog networking and excluded NousResearch GitHub entries from the built-in catalog. Removed the hosted Skills Hub index from source discovery. | Bring direct vendor credentials where needed. Cached removals and the shipped plugin denylist are still respected. Independent plugins, explicit Git install, bundled skills and MCP remain. Authenticated hosted connector dispatch requires separate cleanup. |
| Diagnostics and telemetry | Removed the private upload option, upload client and TUI RPC. Removed default Nous telemetry endpoint and refused Nous destinations in existing shared-metrics config. | Local diagnostics and the consent-gated public summary remain. Legacy Desktop upload controls can still display an unavailable action. Shared metrics require consent and an explicitly configured independent destination. |
| Remote Config and Telegram | Removed their default hosted origins. Remote Config refuses its old endpoint before acquiring a bearer. Telegram managed setup has no default service. | Local configuration and manual bot setup remain. Explicit independent compatible configuration still works through the existing integrations, subject to runtime verification. |
| Help | Removed upstream docs fetch instructions from the agent prompt and bundled help skill. Replaced public docs, marketplace and download links with a temporary address. | Bundled help remains. There is no automatic fetch of the placeholder. Some inherited public upstream references and instructions remain, particularly distribution, historical and external identity references. |
| Distribution | Removed hosted bootstrap script download in Electron and native installer. Removed implicit source-installer clone origin, upstream release polling in the two source scripts, Nous source channel polling and PM/installer mirror fallback. | Local scripts and digest verification remain. Fresh source installs require an explicit `ELNOX_REPO_URL`. Packaged update mechanisms, publishing destinations and some source repair/fallback paths need a separate decision. |

The two application commits are [integration disconnections](https://github.com/lumesky-nox/elnox-lab/commit/06414637bd0a2cd86ddf6e1f03cce16d874a8b02) and [billing routes and Remote Config default](https://github.com/lumesky-nox/elnox-lab/commit/e7c79fc2b6e1b2df876232a30f6830adf157f067).
