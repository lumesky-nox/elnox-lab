# Phase 2 source change ledger

The [full CSV](source-change-ledger.csv) covers every diff hunk in the three Phase 2 application commits, including public documentation and small import changes. It preserves the exact removed and added lines and their parent/result positions. Deleted declarations have supplemental rows. The detailed continuation below is pinned to its application commit. Runtime impact is based on static consumer tracing.

- Disconnect Nous-hosted elnox integrations. [06414637bd0a2cd86ddf6e1f03cce16d874a8b02](https://github.com/lumesky-nox/elnox-lab/commit/06414637bd0a2cd86ddf6e1f03cce16d874a8b02)
- Remove Nous billing routes and remote config default. [e7c79fc2b6e1b2df876232a30f6830adf157f067](https://github.com/lumesky-nox/elnox-lab/commit/e7c79fc2b6e1b2df876232a30f6830adf157f067)
- Retire remaining Nous service paths. [ce9d6d62c382b4db636e78a97170c9e8e352b1be](https://github.com/lumesky-nox/elnox-lab/commit/ce9d6d62c382b4db636e78a97170c9e8e352b1be)

## apps/desktop/electron/elnox-cloud-runtime.ts

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| discoverCloudAgentsWithBearer import | Converted to type-only. | Retain discovery's return contract without importing its live network implementation. | Existing callers retain the same return type. | [Result L24](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/apps/desktop/electron/elnox-cloud-runtime.ts#L24) |
| createElnoxCloudRuntime → postJson and openExternal | Both callbacks throw an unavailable error. | Stop Cloud login, refresh and machine grant exchange before HTTP or browser authorization. | Saved Cloud credentials remain. Generic remote auth uses separate callbacks. | [Result L65](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/apps/desktop/electron/elnox-cloud-runtime.ts#L65) |
| createElnoxCloudRuntime → discoverRaw | Deleted bearer-based discovery closure. | Remove the Desktop GET to the hosted machines list. | Saved rows no longer get a Desktop discovery refresh. | [Parent L86](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/apps/desktop/electron/elnox-cloud-runtime.ts#L86) |
| createCloudAgentAuth → discoverAgents | Disconnected the rediscovery callback. | Block implicit discovery while recovering machine bindings. | Old Cloud bindings cannot recover through Portal discovery. | [Result L99](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/apps/desktop/electron/elnox-cloud-runtime.ts#L99) |
| createElnoxCloudRuntime.discover | Removed listing reconciliation and made explicit discovery report unavailability. | Stop the legacy discover IPC from fetching or writing a hosted machine list. | The IPC reports unavailable while retaining its type contract. | [Result L105](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/apps/desktop/electron/elnox-cloud-runtime.ts#L105) |

## apps/desktop/src/app/settings/gateway-settings.tsx

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| isGatewayReauthRequired import | Removed the predicate import. | Cloud recovery handler was deleted. | The shared predicate remains available elsewhere. | [Parent L1](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/apps/desktop/src/app/settings/gateway-settings.tsx#L1) |
| reestablishCloudAgentSession import | Removed the recovery helper import. | Settings no longer starts Cloud sign-in. | Other consumers of the helper remain. | [Parent L13](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/apps/desktop/src/app/settings/gateway-settings.tsx#L13) |
| connections store imports | Dropped active-row and selection imports. | Only the removed Cloud panel needed them here. | Registry refresh, saved connections and SSH lookup remain. | [Result L16](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/apps/desktop/src/app/settings/gateway-settings.tsx#L16) |
| CloudModePanel and CloudSignInPendingRow imports | Removed hosted rendering imports. | Their render sites were withdrawn. | Other surfaces can still import those modules. | [Parent L29](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/apps/desktop/src/app/settings/gateway-settings.tsx#L29) |
| GatewayConnectionSettings → registry and activeConnectionId | Removed two Cloud panel subscriptions. | Queries no longer feed a hosted panel. | The separate saved-connections view keeps its own subscriptions. | [Parent L301](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/apps/desktop/src/app/settings/gateway-settings.tsx#L301) |
| GatewayConnectionSettings → cloudBrowserPending and cloudConnectingId | Deleted authorization and machine-switch state. | The settings surface has no Cloud connect action. | Generic test and save state remains. | [Parent L330](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/apps/desktop/src/app/settings/gateway-settings.tsx#L330) |
| selectSavedCloudWithReauth and activateSavedCloud | Deleted machine switch, browser sign-in retry, progress and hosted error handling. | Stop hosted reauthorization from settings. | An old Cloud row cannot be recovered here. Generic connection handlers remain. | [Parent L374](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/apps/desktop/src/app/settings/gateway-settings.tsx#L374) |
| GatewayConnectionSettings → Cloud mode render | Removed hosted panel and pending row. | Stop offering unavailable hosted operations. | Local, SSH and remote UI remain. Persisted Cloud mode may require choosing another connection. | [Parent L745](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/apps/desktop/src/app/settings/gateway-settings.tsx#L745) |

## apps/desktop/src/app/settings/webapp-gateway-settings.tsx

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| selectConnection import | Removed now-unused selection import. | The hosted switch handler was deleted. | The shared selection API remains. | [Result L8](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/apps/desktop/src/app/settings/webapp-gateway-settings.tsx#L8) |
| CloudModePanel import | Removed hosted machine panel import. | Webapp settings no longer mount it. | Saved connections remain accessible. | [Parent L13](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/apps/desktop/src/app/settings/webapp-gateway-settings.tsx#L13) |
| servedMode | Keeps SSH and Remote modes and otherwise displays Local. | Keep persisted Cloud mode from opening an empty hosted pane. | The default view shows the serving host. No saved row is rewritten. | [Result L28](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/apps/desktop/src/app/settings/webapp-gateway-settings.tsx#L28) |
| WebappGatewaySettings → connectingId | Removed old machine-switch state. | No retained action reads it. | Generic mode selection and sign-out retain their state. | [Parent L50](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/apps/desktop/src/app/settings/webapp-gateway-settings.tsx#L50) |
| switchToMachine | Deleted Cloud selection and its error handling. | Remove the removed panel's active Cloud switch. | Generic saved connection selection remains elsewhere. | [Parent L124](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/apps/desktop/src/app/settings/webapp-gateway-settings.tsx#L124) |
| WebappGatewaySettings → modePanels.cloud | Replaced hosted render branch with an empty branch. | Withdraw hosted settings while preserving the shared mode type. | Persisted Cloud mode no longer renders hosted controls. | [Result L125](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/apps/desktop/src/app/settings/webapp-gateway-settings.tsx#L125) |

## elnox_cli/anon_auth.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| mint_guest and guest-exchange comment | Removed anonymous create POST, token-response checks and obsolete comment. Raises a typed error. | Prevent direct or retained callers from creating guest accounts. | Guest provisioning stops before minting. Stored state inspection remains. | [Result L375](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/anon_auth.py#L375) |
| exchange_anon_jwt and nested challenge, signin and proof_of_work | Removed anonymous token POST and its response callbacks. Raises a typed error. | Disable redemption of retained guest tokens. | Guests cannot renew inference or connector grants. Legacy UI may still show old instructions. | [Result L405](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/anon_auth.py#L405) |

## elnox_cli/auth.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| resolve_nous_access_token | Removed challenge wrapper and delegated credential acquisition. Raises a provider-scoped AuthError. | Stop shared callers from obtaining Nous bearers from retained state. | Legacy Portal consumers receive unavailable. Other providers have separate auth. | [Result L1760](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/auth.py#L1760) |

## elnox_cli/auth_device_flow.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| _request_device_code | Removed Nous-only device POST and validation. Raises provider-scoped unavailable. | Block new Nous device grants while retaining shared callback and polling code. | Independent Codex and xAI device flows use separate entry points. | [Result L311](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/auth_device_flow.py#L311) |

## elnox_cli/auth_nous.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| _refresh_access_token | Deleted token POST, scope retry, edge handling and status mapping. Raises a Nous-specific error. | Prevent redemption or rotation of retained refresh tokens. | Legacy Nous refresh refuses locally and preserves other providers' grants. | [Result L846](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/auth_nous.py#L846) |
| resolve_nous_runtime_credentials | Removed challenge-driven inference resolution and expired-guest cleanup at this entry point. | Stop direct and auxiliary callers obtaining Nous inference credentials. | An independent configured model is needed. Profile files are unchanged. | [Result L1277](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/auth_nous.py#L1277) |

## elnox_cli/cloud_agents/__init__.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| Cloud package docstring | Removed descriptions of retired agents, transfer and CLI modules. | Keep module documentation aligned with source. | Documentation only. | [Parent L16](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/__init__.py#L16) |
| TYPE_CHECKING imports | Removed four imports from the deleted agents module. | Avoid references to the removed module. | Remaining compatibility type imports stay. | [Parent L26](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/__init__.py#L26) |
| _SURFACE | Removed lazy registrations for connect_agent, discover, mint_agent_token and start_agent. | Stop resolving deleted hosted wrappers at runtime. | Legacy imports of those names fail. | [Parent L32](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/__init__.py#L32) |
| __all__ | Removed the same four names from exports. | Stop advertising deleted operations. | Cloud error and ID validation exports remain. | [Parent L48](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/__init__.py#L48) |

## elnox_cli/cloud_agents/agents.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| module and imports | Deleted the hosted lifecycle wrapper module and its dependencies on Portal accounts, machines, passes and self identity. | The dedicated hosted routes had already been retired. | Generic SSH and remote transport do not use this module. | [Parent L1](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/agents.py#L1) |
| discover | Deleted wrapper that selected a hosted account session and listed machines. | Remove Portal-backed discovery. | Independent saved connections remain. | [Parent L17](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/agents.py#L17) |
| start_agent | Deleted hosted start, refusal recording and re-list. | Remove Cloud lifecycle orchestration. | Existing Cloud machines cannot start through this wrapper. | [Parent L21](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/agents.py#L21) |
| connect_agent | Deleted hosted reconnect and saved-row suppression clearing. | Remove Cloud reconnection behavior. | Old Cloud rows are not migrated or deleted. | [Parent L35](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/agents.py#L35) |
| mint_agent_token | Deleted wrapper that selected the hosted session and minted or reused machine passes. | Withdraw the legacy hosted token path. | Generic remote authentication is separate. | [Parent L42](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/agents.py#L42) |

## elnox_cli/cloud_agents/portal.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| _send | Replaced bearer HTTP dispatch with typed 410 cloud_disabled. | Block discovery, lifecycle and machine pass exchange from compatibility callers. | Stored Cloud consumers can receive unavailable. User-owned transport is separate. | [Result L76](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/cloud_agents/portal.py#L76) |

## elnox_cli/cloud_agents/transfer.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| module and imports | Deleted hosted transfer implementation and its transfer tuning constants, imports and Progress alias. | The old Cloud transfer CLI and hosted routes were already removed. | Generic backups, import and restore implementations remain. | [Parent L1](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L1) |
| TransferError | Deleted base hosted transfer error type. | Nothing in generic transfer transport depended on the hosted error. | Old Cloud transfer callers and fixtures may need review. | [Parent L59](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L59) |
| TransferRestoreError | Deleted hosted restore error type. | The matching remote restore flow was removed. | Generic local restore errors remain. | [Parent L63](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L63) |
| TransferRestoreError.__init__ | Deleted retention of the remote undo archive marker in restore errors. | Only the hosted rollback flow consumed it. | Existing archive files are untouched. | [Parent L67](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L67) |
| TransferResult | Deleted the remote completion result type. | Remove the result contract of the retired hosted transfer wrapper. | Generic import/restore can still report independent results. | [Parent L73](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L73) |
| _HttpError | Deleted private Cloud dashboard transport error class. | Cloud bearer requests were retired. | Generic HTTP error handling is elsewhere. | [Parent L80](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L80) |
| _HttpError.__init__ | Deleted hosted HTTP status and detail capture. | The hosted retry pipeline no longer classifies errors. | Independent HTTP error paths remain. | [Parent L81](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L81) |
| _detail_text | Deleted normalization of dashboard error text. | Hosted transfer no longer converts remote errors. | Generic diagnostics are unaffected. | [Parent L86](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L86) |
| _final | Deleted terminal-error selection for hosted transfer retries. | The hosted retry path is gone. | No generic retry selection changed. | [Parent L92](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L92) |
| AgentDashboard | Deleted the hosted machine dashboard client type. | Retire the Cloud-specific transport wrapper. | Independent dashboard clients still exist. | [Parent L97](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L97) |
| AgentDashboard.__init__ | Deleted stored hosted agent ID, URL and bearer state. | No hosted dashboard client is constructed. | User-owned remotes keep their existing configuration. | [Parent L100](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L100) |
| AgentDashboard._pass | Deleted machine-pass acquisition for archive requests. | Avoid issuing Cloud credentials. | Generic remote auth remains. | [Parent L104](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L104) |
| AgentDashboard._send | Deleted bearer HTTP requests to the hosted dashboard. | No uploads or restores can be started by this retired client. | Generic HTTP operations are separate. | [Parent L108](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L108) |
| AgentDashboard.call | Deleted remote JSON dispatch and bearer refresh on refusal. | Remove hosted request recovery. | Generic dashboard routes are untouched. | [Parent L116](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L116) |
| _retry | Deleted retry logic for hosted requests. | There is no Cloud transfer request to retry. | Other retry helpers remain. | [Parent L126](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L126) |
| dashboard_for | Deleted conversion of machine listing data to hosted dashboard client. | Disconnect discovery and Cloud transfer. | It has no effect on independent URL handling. | [Parent L141](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L141) |
| wait_ready | Deleted hosted lifecycle status polling. | Remove Cloud provisioning waits. | Generic connection readiness remains. | [Parent L151](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L151) |
| wake | Deleted hosted machine wake wrapper. | Remove Cloud lifecycle action. | Independent SSH startup is separate. | [Parent L174](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L174) |
| create_and_wait | Deleted hosted provisioning retries and readiness wait. | Remove hosted machine creation as a side effect of transfer. | Generic gateway setup remains. | [Parent L183](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L183) |
| wait_reachable | Deleted Cloud dashboard readiness polling. | The target transport was removed. | Independent connection tests remain. | [Parent L201](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L201) |
| check_receivable | Deleted destination compatibility checks for hosted archive transfer. | This transfer flow no longer exists. | Generic import validation remains. | [Parent L215](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L215) |
| back_up | Deleted Cloud-specific local archive assembly and routines-paused output parsing. | The hosted transfer adapter no longer needs a staged archive. | Core local backup code remains. | [Parent L225](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L225) |
| _offset_gap | Deleted partial hosted-upload offset decoding. | Resumable Cloud upload was removed. | Generic upload handling is separate. | [Parent L249](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L249) |
| copy_archive | Deleted chunked Cloud archive upload and offset resync. | Prevent transfer of local backup bytes to hosted machines. | Local archive creation and import are retained. | [Parent L258](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L258) |
| failure_text | Deleted hosted transfer warning and failure extraction. | The retired Cloud UI no longer consumes these messages from this module. | Generic diagnostics are retained. | [Parent L288](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L288) |
| wait_for_action | Deleted hosted remote action progress polling. | Remove dependency on hosted status endpoints. | Generic action APIs remain. | [Parent L300](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L300) |
| restore | Deleted upload-to-Cloud restore wrapper and completion wait. | Remove hosted restoration side effects. | Independent local restore remains. | [Parent L328](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L328) |
| transfer | Deleted orchestration across backup, upload and hosted restore. | Remove the remaining complete Cloud migration operation. | Existing archives and persisted settings are left in place. | [Parent L345](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L345) |
| undo | Deleted hosted import of a retained undo archive. | Remove the retired Cloud rollback operation. | Local restore and undo mechanisms are not modified. | [Parent L364](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/cloud_agents/transfer.py#L364) |

## elnox_cli/dashboard_register.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| json import | Removed unused serializer. | Portal registration no longer builds or parses JSON. | Import cleanup only. | [Parent L11](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/dashboard_register.py#L11) |
| urllib.error and urllib.request imports | Removed unused registration HTTP imports. | No registration request remains. | Local dashboard config remains. | [Parent L15](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/dashboard_register.py#L15) |
| _register_self_hosted_client | Removed the client creation/update POST and error parsing. Raises explicit unavailable. | Stop sending stored tokens and callback metadata to Nous. | New Portal-based registrations are unavailable. The existing Webapp security boundary remains. | [Result L58](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/dashboard_register.py#L58) |

## elnox_cli/gateway_connections_reach.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| Cloud passes import | Dropped the saved-machine pass module import. | This relay path no longer consumes hosted credentials. | Generic remote and SSH imports remain. | [Parent L33](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/gateway_connections_reach.py#L33) |
| _remote_target entry-kind check | Rejects stored Cloud rows before resolving credentials. | Avoid passing a retired machine to generic auth. | Old rows are retained in storage and cannot dial here. | [Result L46](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/gateway_connections_reach.py#L46) |
| _remote_target OAuth branch | Deleted Cloud pass precedence. | A user-owned remote still authenticates with its existing origin-bound grant. | Generic OAuth uses the same URL, headers and token snapshot. | [Parent L48](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/gateway_connections_reach.py#L48) |
| _remote_target session-token branch | Removed Cloud dialability check before snapshot. | Stop hosted discovery and wake attempts on this path. | Normal remote session-token resolution remains. | [Parent L56](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/gateway_connections_reach.py#L56) |
| _remote_target snapshot validation | Requires Remote kind after re-reading the row. | Fail closed if the stored row switches to Cloud during resolve. | Concurrent row type changes abort before bearer use. | [Result L54](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/gateway_connections_reach.py#L54) |

## elnox_cli/local_runtime/catalog.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| logging, threading, time and urllib.request imports | Removed imports used by live catalog refresh. | Packaged data no longer needs a network request or background fetch. | Local JSON loading remains. | [Parent L12](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/local_runtime/catalog.py#L12) |
| catalog logger | Removed unused remote-refresh logger. | The fetch messages were removed with the fetch. | No changes to local hardware logging. | [Parent L26](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/local_runtime/catalog.py#L26) |
| catalog metadata refresh constants and state | Removed upstream URL, TTL, lock and timestamp. | Eliminate the upstream live metadata dependency. | Packaged schema version remains. Metadata advances with app releases. | [Result L323](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/local_runtime/catalog.py#L323) |
| refresh_catalog and refresh_catalog_soon | Deleted GitHub download, in-memory swap and launch of TTL refresh thread. | Use existing packaged metadata offline. | Day-zero upstream updates no longer arrive live. Configured model artifact origins remain. | [Parent L400](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/local_runtime/catalog.py#L400) |

## elnox_cli/models.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| is_loopback_host import | Removed the mirror-selection helper import. | No Nous mirror URL is chosen. | Shared helper remains available elsewhere. | [Parent L30](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/models.py#L30) |
| NOUS_RECOMMENDED_MODELS_MIRROR, _NOUS_MIRROR_TIMEOUT, _NOUS_RECOMMENDED_CACHE_TTL | Removed mirror origin and online refresh settings. | No recommendation requests should go to Nous. | Legacy cache readers still exist. | [Parent L351](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/models.py#L351) |
| _write_nous_recommended_disk | Removed updates to the old remote recommendation cache. | No new remote recommendations are downloaded. | Existing disk cache is left intact for old read-only consumers. | [Parent L377](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/models.py#L377) |
| fetch_nous_recommended_models | Removed mirror and Portal HTTP reads, retries and cache writes. Returns missing recommendations. | Disable the exclusively Nous recommendation service. | Compatibility callers see no fresh suggestions. Other provider catalogs remain. | [Result L376](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/models.py#L376) |

## elnox_cli/models_pricing.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| _fetch_nous_pricing | Removed invocation of the shared fetcher from the Nous adapter. | Prevent live Nous prices and policy rows from being fetched even anonymously. | Other providers retain the generic pricing path. | [Result L417](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/models_pricing.py#L417) |

## elnox_cli/nous_account.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| json import | Removed unused account response decoder import. | Live account JSON parsing was removed. | Typed local account data remains. | [Parent L6](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/nous_account.py#L6) |
| urllib.request import | Removed account transport import. | This module no longer performs its old Portal request. | Independent URL quoting remains. | [Parent L10](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/nous_account.py#L10) |
| get_nous_portal_account_info | Removed local bearer, credential pool and live refresh path. Uses existing signed-out result. | Disable entitlement and account state resolution from saved Nous grants. | Callers follow their signed-out branch. Cached readers are separate. | [Result L358](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/nous_account.py#L358) |
| _fetch_nous_account_info | Replaced HTTP GET and decode with explicit refusal. | Legacy internal callers must not reach the retired account endpoint. | Secondary account lookups fail locally. | [Result L581](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/nous_account.py#L581) |

## elnox_cli/nous_billing.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| json import | Removed unused request and response serializer. | The billing dispatcher no longer handles HTTP payloads. | Local typed helpers remain. | [Parent L11](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/nous_billing.py#L11) |
| urllib.request import | Removed unused billing transport. | Billing no longer sends a request. | URL parsing and legacy typed error classification remain. | [Parent L16](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/nous_billing.py#L16) |
| _request | Removed token resolution, HTTP, auth retry and parsing. Raises endpoint_unavailable. | Prevent billing and subscription actions through legacy callers. | Old billing UI may report unavailable. Independent provider metering is separate. | [Result L277](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/nous_billing.py#L277) |

## elnox_cli/update_cmd_git.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| OFFICIAL_REPO_URLS | Added standard SSH URL form to recognition. | Block that variant of the official Hermes origin too. | Explicit non-Nous upstreams remain supported. | [Result L279](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/update_cmd_git.py#L279) |
| _is_fork._norm | Normalized GitHub remote URL casing. | Prevent case variations from appearing independent. | Generic remote classification still excludes only known official URLs. | [Result L297](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/update_cmd_git.py#L297) |
| _sync_with_upstream_if_needed local imports | Removed upstream presence and prompt helpers from lazy imports. | Automatic prompting to add the official remote was retired on this path. | Generic Git helpers remain. | [Result L393](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/update_cmd_git.py#L393) |
| _sync_with_upstream_if_needed | Returns early for missing or official upstream instead of offering or fetching it. | Avoid automatic synchronization with Nous. | Explicit independent upstreams still use existing fetch. Verify update-status messaging in Phase 4. | [Result L396](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/update_cmd_git.py#L396) |

## elnox_cli/web_routers/local_models.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| local_models_catalog | Removed background refresh trigger and updated the comment. | Catalog listing must stop initiating Nous GitHub requests. | The route still serves packaged entries and hardware recommendations. | [Result L682](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/elnox_cli/web_routers/local_models.py#L682) |

## tools/connectors/gateway/client.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| _default_endpoint_resolver | Removed hosted origin auto-resolution. Returns no configured endpoint. | Prevent default clients reaching the retired hosted connector endpoint. | Client uses its existing no-origin error. MCP has separate transport. | [Result L97](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/tools/connectors/gateway/client.py#L97) |

## tools/connectors/gateway/config.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| managed_tools_rolled_out | Removed Portal entitlement lookup. Returns unavailable. | Hosted connector availability must not resolve Nous accounts. | Direct independent MCP actions do not use this gate. | [Result L71](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/tools/connectors/gateway/config.py#L71) |
| connectors_available | Removed special availability for a saved or possible guest. | Prevent stale guest state from exposing a hosted integration. | The optional entitlement hook remains, with automatic hosted eligibility disabled. | [Parent L99](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/tools/connectors/gateway/config.py#L99) |

## tools/connectors/tool.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| module description | Describes existing configured MCP setup. | The hosted account description was obsolete. | Documentation only. | [Result L2](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/tools/connectors/tool.py#L2) |
| typing imports and module guidance | Removed Dict import and obsolete Portal ownership guidance. | Only independent MCP setup remains in this tool. | Existing MCP arguments are kept. | [Result L4](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/tools/connectors/tool.py#L4) |
| gateway_config and run_managed_action imports | Removed the hosted gate and dispatcher imports. | The tool cannot run hosted actions. | MCP dispatcher is still imported. | [Parent L10](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/tools/connectors/tool.py#L10) |
| targets imports | Dropped hosted alias and action constants from this module. | The advertised schema now describes MCP only. | Shared validation remains. | [Result L8](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/tools/connectors/tool.py#L8) |
| manage_connections early action check | Rejects non-MCP actions with unavailable error. | Block old schema invocations and direct hosted dispatch. | Enable and authorize still enter normal validation. | [Result L28](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/tools/connectors/tool.py#L28) |
| manage_connections dispatch | Removed hosted branch and retained existing run_mcp_operation call. | Preserve MCP execution and approvals while withdrawing hosted actions. | MCP still receives configured backend, session, tool call and approval callback. | [Result L34](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/tools/connectors/tool.py#L34) |
| MANAGE_CONNECTIONS_SCHEMA.description | Replaced hosted account instructions with MCP approval and configured-target guidance. | Agents should see only executable actions. | No new capability is added. | [Result L43](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/tools/connectors/tool.py#L43) |
| MANAGE_CONNECTIONS_SCHEMA.parameters.action | Advertises enable and authorize only. | Remove hosted operations from the model-visible interface. | Existing independent MCP actions remain. | [Result L50](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/tools/connectors/tool.py#L50) |
| MANAGE_CONNECTIONS_SCHEMA.parameters.connectors | Requires explicit MCP target objects and removes hosted alias and rename fields. | Identify configured MCP targets and remove retired account schema. | Existing validator still decides whether the target is valid. | [Result L54](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/tools/connectors/tool.py#L54) |
| MANAGE_CONNECTIONS_SCHEMA.parameters.force | Removed hosted force reconnect option. | It belonged to retired hosted account actions. | MCP permission handling is independent of this field. | [Parent L133](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/tools/connectors/tool.py#L133) |
| MANAGE_CONNECTIONS_SCHEMA.parameters.required | Requires action and connector target array. | Both retained operations need an explicit configured server. | Stale incomplete calls still flow through existing validation. | [Result L64](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/tools/connectors/tool.py#L64) |
| manage_connections registry comment | Removed commentary about Portal schema gating and hosted test seam. | The hosted availability dependency was removed from registration. | Comment only. | [Parent L153](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/tools/connectors/tool.py#L153) |
| manage_connections registry handler | Removed forwarding of the hosted entitlement callback. | The handler runs only existing MCP operations. | Session and tool call IDs are forwarded. | [Parent L160](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/tools/connectors/tool.py#L160) |
| manage_connections registry check_fn | Removed Portal account requirement for tool discovery. | Independent MCP enable/authorize must not require a Nous grant. | Toolset visibility rules remain. MCP setup may now be visible without a Portal account. | [Parent L162](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/tools/connectors/tool.py#L162) |

## tools/managed_tool_gateway.py

| Component | What changed | Why | Potential impact | Source |
|---|---|---|---|---|
| logging import | Removed logger import used by hosted token refresh. | Legacy bearer read no longer logs refresh failures. | Direct vendor imports remain unchanged. | [Parent L6](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/tools/managed_tool_gateway.py#L6) |
| module logger | Removed obsolete gateway refresh logger. | No hosted re-mint or refresh is attempted here. | Direct vendor logging stays elsewhere. | [Parent L14](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/tools/managed_tool_gateway.py#L14) |
| _NOUS_ACCESS_TOKEN_REFRESH_SKEW_SECONDS | Removed hosted bearer age threshold. | No cached Nous token is refreshed. | Other provider refresh deadlines remain independent. | [Parent L18](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/tools/managed_tool_gateway.py#L18) |
| _read_user_token_override | Removed hosted override secret reader. | An injected token must not reactivate hosted tools. | Direct vendor API credentials remain separate. | [Parent L63](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/tools/managed_tool_gateway.py#L63) |
| peek_nous_access_token | Removed cached token and override lookup. Returns absence. | Availability must not recognize a hosted bearer. | Consumers receive their existing missing-token shape. | [Result L60](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/tools/managed_tool_gateway.py#L60) |
| read_nous_access_token and _replace_dead_guest_token | Removed refresh, override and guest retirement or replacement flows. Returns absence. | Stored or injected Nous credentials must not reactivate managed tools. | Direct vendor routes keep their credential logic. Legacy hosted calls follow missing-token behavior. | [Result L65](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/tools/managed_tool_gateway.py#L65) |
