# Audit coverage

Initial import inspection. Examined root .gitattributes, release Git tree, repository metadata and push triggers under .github/workflows. Tree API returned 29,701 entries including directories with truncated=false and no gitlinks. No LFS filter in the release attributes. Subsequent subsystem reviews are indexed below. Record per-path inspection depth, traced behavior, evidence, tests and open questions here or in linked subsystem reports.

[Engine audit](ENGINE.md) traces the main turn, providers, compression, memory, skills and plugin discovery. Coverage is partial and source-based. Credential ownership and updater boundaries are summarized in BLOCKERS.md and ARCHITECTURE.md.

[Repository access](REPOSITORY_ACCESS.md) traces six paths and one mocked runtime reproduction. Original user-observed session attribution remains open.

[Interfaces](INTERFACES.md) documents selected call paths, source functions, failure behavior and verification targets across frontends, messaging, scheduling and tools. ARCHITECTURE.md also covers persistence assembly, profile-aware log routing, configuration and startup recovery. These are traced paths; exhaustive per-file and per-platform inspection remains open.

[DISTRIBUTION.md](DISTRIBUTION.md) traces acquisition, installers, native update trust and release boundaries. [REBRAND_PLAN.md](REBRAND_PLAN.md) maps actionable identity-sensitive entry points. [BASELINE_EXECUTION.md](BASELINE_EXECUTION.md) names each verified Python module; the represented behaviors include fixture-based GitHub source lookup, provider fallback, scheduler, config, tool registry and profile log routing.

## Alt 1 coverage checkpoint

- ENGINE.md, INTERFACES.md and ARCHITECTURE.md extend source coverage to layered provider routing, turn-lease recovery, ACP receipt and cancel handling, messaging plugin registration and scheduled delivery. Selected offline cases are in BASELINE_EXECUTION.md.
- BLOCKERS.md records observed resolver aliases across two roots and the credential source matrix. End-to-end service lifecycle and rotation ownership remain open.
- REPOSITORY_ACCESS.md adds an idle gateway trigger with a three-case fixture. DISTRIBUTION.md covers update stewardship and fork synchronization. REBRAND_PLAN.md adds a reproducible product-name inventory and traces install-link producers, cleanup and launcher selection.
- TEST_RESULTS.md distinguishes recorded runs, retries, skips and unfinished JS work. NEXT_SESSION.md gives the current resumption order.

[Owner checklist](OWNER_ACTIONS.md) reconciles repository ownership, optional services, licensing and release responsibilities. [Distribution](DISTRIBUTION.md#release-feed-ownership-fixture) records the offline channel URL and key-scope fixture.

Alt 2 added exact-revision tree and license checks for all 38 Nous plugin entries across 18 revisions, Linux artifact notice inspection, and 358 release/installer/registration plus 85 catalog fixture passes. See [owner checklist](OWNER_ACTIONS.md), [pinned sources](EXTERNAL_SOURCES.md) and [baseline ledger](BASELINE_EXECUTION.md).

Recovered partial TOOL_BOUNDARIES.md from Main. The focused source traces cover human approval, research/delegation, scoped tools and lease transitions. Consult the individual reports before repeating an investigation.

## Readiness by change boundary

| Change boundary | Inspected evidence | Verification and outstanding boundary |
|---|---|---|
| Model calls, SOUL, reasoning, replay, context and memory | ENGINE.md follows initialization, turn leases, prompt building, compression, provider routing, app-server alternate turns and persisted tool/response state | Linux fake-provider and replay fixtures. Real-model timing, token consumption and platform SDK parity remain unmeasured. Never rewrite persisted transcripts as branding. |
| Delegation, tools, research, skills and plugins | ENGINE.md, TOOL_BOUNDARIES.md and EXTERNAL_SOURCES.md trace registration, child budgets, approval/lease identity, external catalogs and reviewed pins | Scoped offline fixtures. Per-plugin runtime behavior and OS-native permissions remain separate checks. |
| Client surfaces and automation | INTERFACES.md, REPOSITORY_ACCESS.md and BASELINE_EXECUTION.md trace CLI, ACP, TUI, web, Electron, gateway, messaging and cron | Linux build/startup and synthetic transport evidence; ACP initialize now verified on stdio. Consult TEST_RESULTS.md for renderer disposition. Real messaging deliveries and multi-client upgrades remain unverified. |
| Persistence, credentials and service ownership | ARCHITECTURE.md, BLOCKERS.md and COEXISTENCE_EVIDENCE.md identify shared vs profile paths and platform selector behavior | Linux resolver and synthetic macOS/Windows path evidence. The High design and new fixture matrix are in COINSTALL_ARCHITECTURE.md. Native lifecycle integration remains open. |
| Installation, version reporting, distribution and CI | DISTRIBUTION.md, DEPENDENCIES.md, EXTERNAL_SOURCES.md and OWNER_ACTIONS.md distinguish source, package variants, feed and third-party assets | Pinned input, offline release and Linux unpacked checks. Final signed artifact, notices, macOS and Windows end-to-end work depend on the chosen product identities and release targets. |

Review source at the individual change site before each edit. These records and the [selected ownership architecture](COINSTALL_ARCHITECTURE.md) support scoping future implementation. They do not certify a complete cross-platform rebrand or legal clearance for redistribution.

The renderer-only suite now has a terminal baseline. The readiness table supports preparing the ownership design and scoped branding edits. The owner-authorized High review has since selected an architecture. Changes to real accounts, registrations or persistent data remain outside this audit. The audit remains scoped to the documented paths and evidence.

The Medium startup inventory in [BOOTSTRAP_OWNERSHIP.md](BOOTSTRAP_OWNERSHIP.md) traces recovery before launcher-home pinning, desktop early reads, child-side and parent-side path selection, and the first auth lock. It scopes a read-only resolver and its acceptance cases.

The first standalone implementation is `product_ownership.py`. BOOTSTRAP_OWNERSHIP.md documents its caller contract. TEST_RESULTS.md records the modeled cross-platform and native Linux checks. Bootstrap integration and native Windows/macOS verification remain open.

`elnox_bootstrap.py` validates the receipt and startup readiness before loading the resolver. The four launch surfaces have subprocess coverage on Linux. See BOOTSTRAP_OWNERSHIP.md and TEST_RESULTS.md for native and packaging gaps.

## Native Desktop state and singleton coverage

Reviewed `scripts/install_elnox.py:_enroll_desktop_state`, `elnox_bootstrap.py:_lease_desktop_state`, the checked Electron subprocess handoff and `elnox-native-window.ts`. Tests cover ownership before writes, published-state recovery, concurrent descriptor locks, state alias refusals and the app shim through window construction. The installed lifetime broker test covers repeated same-instance reads, pipe EOF, abrupt parent death, clean shutdown and retained history. The window handoff adds review of the checked interpreter/source descriptors, native singleton metadata, socket peer credentials and generation pinning in `elnox-window-backend.ts`. Inherited main writers and renderer routing remain separate coverage. [Test evidence](TEST_RESULTS.md#native-window-and-gateway-verification)

Windows coverage traces `elnox_bootstrap.py:_windows_desktop_lease`, the installed executable and package pins, job custody, the local named-pipe client check and the sandbox proof from the admitted main frame. The fixture checks real contention, forced launcher termination and reopen. Darwin coverage follows `_rename_exclusive`, source enrollment and the descriptor ACL policy through the native Intel fixture. Windows gateway and retained-chat integration and Darwin Electron startup still require implementation and native evidence. [Test ledger](TEST_RESULTS.md#windows-native-window-handoff)

## Owned Desktop startup status

Inspected `elnox-entry.ts`, `elnox-startup.ts`, `main.ts` pre-ready identity/singleton and ready hooks, `primary-backend-startup.ts`, `local-gateway.ts` discovery and native grants, and the inherited status/config/session route boundaries. The next smallest safe read is the existing `/api/status` path with an owned readiness projection. Installed execution and Electron shim tests cover authorization and response identity. GUI storage ownership and a persistent gateway broker remain prerequisites to inherited startup. See [trace](BOOTSTRAP_OWNERSHIP.md#desktop-main-adoption-boundary) and [test scope](TEST_RESULTS.md#owned-desktop-startup-status).

The repeat follow-up covers controlled broker timeout and EOF, fixed failure diagnostics, retained state and the namespace prerequisite for native Electron. The isolated flag adapter covers the admitted `config.yaml`, conflicting ambient paths and profile selection, linked files, bounded reads and display-only projection. The full inherited ready chain and renderer transport remain separate. [Repeat evidence](TEST_RESULTS.md#native-repeat-diagnostics-and-host-regression) · [Configuration tests](TEST_RESULTS.md#isolated-early-launch-configuration)

The isolated chat bridge audit follows the broker grant through canonical socket attestation, the main-process sender guard, the bundled restricted preload and the renderer connection adapter. The installed fixture covers launcher and gateway identity, streaming, retained transcript resume and connection retirement on Linux. The inherited startup review identifies which side effects the first alpha must defer. The Windows audit identifies the bootstrap, packaging and signing paths still tied to inherited identity. [Chat evidence](TEST_RESULTS.md#owned-renderer-connection-verification) · [Startup disposition](BOOTSTRAP_OWNERSHIP.md#inherited-startup-disposition-for-the-first-alpha) · [Windows packaging](DISTRIBUTION.md#private-windows-alpha-preparation)

## Default-agent identity coverage

| Boundary | Reviewed implementation and verification |
| --- | --- |
| Fresh seed and list | `elnox_bootstrap.py:AGENT_ROSTER`, `elnox_provision.py:_stage_agents`, `elnox_agents.py:Agents.list` and installed/provisioning fixtures check order, exact names, independent configuration and fixed home presentation. |
| Startup and manager | `elnox_bootstrap.py:_admit`, `_leased_profile` and `elnox_agents.py:run` separate home and selected profile for CLI, ACP, managed gateway and Desktop admission. Inherited source resolver behavior remains exercised with unseeded and v1 fixtures. |
| Migration and retained state | `elnox_roster_migration.py:migrate`, `_locate` and `_move_profiles` preserve namespace and storage identity. The migration integration tests install the pinned predecessor, inject hard exits at four publication points, cover name conflicts, and reopen inherited SQLite transcripts. |
| Persona and specialist behavior | `_session_soul`, `hermes_cli/default_soul.py`, `agent/system_prompt.py:_identity_parts`, nine prompt snapshots and the source distributions. The managed session projects the selected profile's persona, while cached prompts preserve session continuity. The research mode slots have no distinct dispatcher. |
| Frontend and transport | The checked Desktop entry uses the admitted profile ID with the existing native HTTP ticket. Ink and ACP retain their string profile fields. The inherited web and Desktop profile pages are outside the managed renderer startup path. They still require integration before production acceptance. No changes to the Alt 2 response audit branch. |

See [TEST_RESULTS.md](TEST_RESULTS.md) for the completed runs and [BLOCKERS.md](BLOCKERS.md#roster-collisions-and-production-surfaces) for excluded state.
