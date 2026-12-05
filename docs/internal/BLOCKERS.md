# Blockers

Repository creation and visibility questions were resolved by the owner. GitHub reports public, fork=false. The baseline push succeeded. Record new blockers with impact, evidence, owner action and independent work.

## Co-installation and credential ownership

The platform root and OS-account service root have separate resolvers in `hermes_constants.py:71–111`. Auth may fall back from a profile to a global store and carries the supplying path into refresh handling (`hermes_cli/auth.py:481–506,815–827`). Selecting a new CLI home alone does not establish which credentials or gateway a second installation owns. The design must isolate both products on Windows and POSIX while preserving Nous OAuth contracts and correct refresh writeback. Later Linux fixtures reproduced a service-name collision at resolver level; interference between live installations remains unverified. At this historical checkpoint the owner deferred the decision. The subsequent authorized review selected the contract in [COINSTALL_ARCHITECTURE.md](COINSTALL_ARCHITECTURE.md). Use synthetic stores and service fixtures to assess both directions of isolation. Continue independent audit and baseline testing on Medium.

### Design candidates for High review

1. A product-root resolver shared by all entry points could carry the product data root, profile root, runtime directory and account-bound service identity together. Trace packaged, shell, GUI and background launches before choosing the interface. Existing Hermes and elnox accounts should have independently provisioned stores.
2. An elnox launcher could supply explicit roots to the inherited engine. This has a smaller diff, but child processes, independently launched services, global fallback and OS-account lookup must all respect those roots. Environment overrides alone are insufficient evidence.
3. If migration becomes a requirement, consider a separately authorized, explicit import of non-secret settings. Sharing or copying a rotating OAuth token between products would create ambiguous writeback ownership.

For each candidate test both launch orders, default and named profiles, missing profile credentials, OAuth rotation using synthetic values, service start/stop targeting and unregister/uninstall with two disposable installs. Check paths and contents before and after each run on Windows and POSIX. These are review candidates. No migration, registration change or credential operation has been implemented.

High-review evidence also includes a third path beyond profile and global auth.json. hermes_cli/auth_nous.py:424–477 resolves and locks a cross-profile Nous store from an explicit override or the default root's shared directory. At :513–550 reconciliation can adopt newer state or write the newer profile state back. The High-review fixture matrix must include this shared path, override inheritance and lock ordering in addition to profile fallback. Evidence is from source inspection only.

### Service identity evidence for the deferred review

At v0.23.6, `hermes_cli/gateway.py:_profile_suffix` (2179–2204) first grants a bare name to the account's native home, sudo invoker's native home, or home pinned by an existing bare Linux unit. A named profile under the resolved root gets its profile name as suffix. Other homes get the first eight hex digits of a SHA-256 hash of their resolved path. `hermes_constants.py:_hermes_root_of` (113) recognizes custom roots whose child is `profiles/<name>`. Consequently two different custom roots with the same profile name can derive the same suffix. Controls designed for anonymous custom roots do not cover that case.

| OS | Registration selector in the inherited source | Additional ownership evidence to include in High review |
|---|---|---|
| Linux | `hermes_cli/gateway.py:get_service_name` (2227) joins `hermes-gateway` and the suffix. | `_bare_unit_pinned_home` (2143) selects the system or user unit by effective UID. The user-unit directory follows XDG configuration or account home. Include existing installations with the legacy bare-unit pin. |
| macOS | `hermes_cli/gateway_launchd.py:get_launchd_label` (31) joins `ai.hermes.gateway` and the suffix. | Domain resolution checks the requested label in the GUI and user domains. Capture both the label and domain in a fixture. |
| Windows | `hermes_cli/gateway_windows.py:get_task_name` (308) joins `Hermes_Gateway` and the suffix with an underscore. | Task scripts live in the profile's gateway-service directory. SCM service recognition at line 152 separately accepts a normalized Hermes-prefixed name or a binary under one of the roots returned by `hermes_service_roots`. Check both selectors when testing updater/service interactions. |

Credential writeback has an explicit ordering contract. `hermes_cli/auth.py:_provider_state_transaction` (836) locks the active store, selects the source, then locks and rereads a distinct fallback source. `_save_provider_state_to_source` (883) writes back to that source while preserving active-provider selection. `hermes_cli/auth_nous.py:_nous_shared_store_lock` (460) orders the shared lock after the auth lock. A future fixture should vary the two product roots, duplicate profile names, shared-dir override, account identity and token generation independently and assert which files were touched. The owner has deferred selection of the product-root contract.

**Linux resolver probe.** In four separate processes on the unmodified release, `HOME`, `XDG_CONFIG_HOME` and `HERMES_RUNTIME_DIR` pointed into a private temporary directory. The environment was rebuilt with `env -i`. Each process set `HERMES_HOME` to one of the four directories below and called `hermes_constants.get_default_hermes_root()` and `hermes_cli.gateway.get_service_name()`. No service manager, registration APIs, credential store or OAuth flow was invoked.

| Relative HERMES_HOME under /tmp/elnox-audit-arch | Resolved root basename | Returned systemd name |
|---|---|---|
| one | one | hermes-gateway-0143432f |
| two | two | hermes-gateway-d8559a88 |
| one/profiles/research | one | hermes-gateway-research |
| two/profiles/research | two | hermes-gateway-research |

The identical name is reproduced in the resolver. Live co-installation effects remain unknown. Runtime attachment has additional checks. In `hermes_cli/gateway_runtime_service.py:45,111–169` the start path computes a suffix for the requested home independently from the CLI selector. On discovering an installed unit it verifies manager properties and ignores a verified foreign root. It refuses an unverifiable or conflicting identity. The start path initially looks under `Path.home()/.config/systemd/user` and system unit paths, whereas `gateway.py:user_systemd_unit_dir` honors XDG_CONFIG_HOME. Include a nondefault XDG_CONFIG_HOME and a legacy bare unit in the separate registration, discovery and uninstall fixtures. Verifying a foreign-root guard in one path cannot establish what all lifecycle commands will do.

**Read-only credential-selection probe.** Two further fresh processes used the named-profile fixture above. Root `one` had a profile and root `auth.json`, each with a different inert marker under `providers.nous`. Root `two` carried a marker only in the root file. Calling `_load_provider_state_with_source(_load_auth_store(), "nous")` selected the profile file for one and the fallback root file for two. `_nous_shared_store_path()` resolved to each root's own `shared/nous_auth.json`. Setting the same absolute `HERMES_SHARED_AUTH_DIR` in each process yielded the same `explicit-shared/nous_auth.json` path. All assertions passed, fixture file digests stayed identical across reads, and neither shared file was created. No token or request was needed. OAuth refresh, concurrent reconciliation and writeback still require a separate fixture.

**Gateway registration paths.** With the same OS home and an absolute private XDG_STATE_HOME, two fresh resolver processes returned distinct `<root>/profiles/research/gateway.lock` paths and the same `$XDG_STATE_HOME/hermes/gateway-locks/host-gateway.lock` and `host-gateway.json` paths. Neither shared path existed afterward. `gateway/status.py:307–335` derives these directories separately. `gateway/runtime_ownership.py:175` reserves homes, while `gateway/host_rendezvous.py:163,217–227` derives host role files, including a role token path. `gateway/run.py:4586` claims the host role during boot and can publish a provisional record. Evaluate role discovery, per-home ownership and external messaging token locks as separate identities. Changing a shared lock namespace could also remove intentional mutual exclusion when two profiles use the same external bot account. These probes only computed paths.

See [additional selector evidence](COEXISTENCE_EVIDENCE.md) for simulated Windows task/login and macOS label/plist resolution. Individual gateway operations and whole-product uninstall have different ownership checks. This changes the High review's required fixtures; native effects remain unverified.

## High review disposition

Architecture selection is resolved in [COINSTALL_ARCHITECTURE.md](COINSTALL_ARCHITECTURE.md). The implementation and release gates are native read-back and ownership verification in both lifecycle directions, uncertain token rotation after a crash, mixed-version external reservation compatibility, signed receiver tests, and authorization for production changes. Existing scoped evidence and historical design candidates above remain available for comparison. See OWNER_ACTIONS.md for independent publishing and notice obligations.

Read-only receipt loading and Linux fixture launch are verified. Full application admission still requires a checked handoff before inherited recovery and activation, file-level alias checks, and ownership checks for native services and persistent writers. Native Windows and macOS workers are required before enabling packaged launch on those platforms. Continue with a disposable Linux TUI handoff and retain existing service and credential gates. See NEXT_SESSION.md.

## Roster collisions and production surfaces

The Linux offline migration refuses a missing or renamed historical home, a conflicting Fenko or null path, changed identity metadata on legacy candidates, unknown gateway state and enrolled standalone gateway pins. The v1 record enrolls the root but cannot independently prove the origin of a manually recreated named directory. If identity is ambiguous, the owner must identify the intended profile and resolve the collision with an explicitly reviewed plan. Run the same checkout again after an interrupted transaction. Do not remove its gate to force a launch.

Desktop bundles pin the installation receipt and must be rebuilt and verified against the migrated receipt. The inherited Desktop and web profile management, production runtime, credential and service writers and native Windows/macOS packaged launch are still gated. No owner action is required to continue the isolated Desktop bridge. Existing settings that embed old absolute paths may need owner edits. The migration preserves their exact bytes.

## Native Desktop startup boundary

The inherited main applies user data and obtains a singleton at module initialization. Its ready chain can use legacy safeStorage and persistent partitions. Backend startup can read saved remote routes, invoke the ordinary gateway resolver or run installer and restart paths. The admitted early-config read is verified in an isolated probe. The new owned window runs through the admitted startup and broker. Keep inherited main gated until its persistent writers, credentials and backend selection meet the ownership contract. A leftover singleton after abnormal native exit remains quarantined pending an ownership-aware recovery design. [Ordered dependencies](BOOTSTRAP_OWNERSHIP.md#desktop-main-adoption-boundary)

## Native desktop repeat acceptance

**Resolved on the hosted Linux runner.** GitHub's Ubuntu 22.04 VM passed the unelevated namespace prerequisite and the complete `--dependencies --abrupt` run. The current cloud workspace remains unsuitable for native verification. Use the checked-in hosted workflow for this lane. [Hosted lifecycle run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47351126050)

Historical cloud and emulated results remain relevant to reproducing a startup timeout. The outer host reported a read-only `/proc/self/uid_map` and the standard offline container returned `Operation not permitted`. The earlier QEMU guest passed one combined launch and separate storage-only repeat and crash verification. [Earlier evidence](TEST_RESULTS.md#native-window-and-gateway-verification)

The Linux launcher reads display choices from the admitted profile, and Linux source setup enrolls the local disposable mock provider. Real-provider enrollment needs an owned supplying store, credential intake and transport policy. Recovery of unexplained native state remains gated. Windows passed the installed sandboxed window lifecycle and qualified the native transport and retained SQLite lease separately. Native `GatewayRunner` construction now serves the authenticated profile route with a trusted epoch. Fenko session RPCs are pending. Intel macOS and Apple Silicon passed source installation and lease verification. Both Windows and macOS need package identity approval, installed chat, removal and coexistence with live Hermes before distribution. [Alpha scope](NEXT_SESSION.md#private-desktop-alpha) · [Native recovery](TEST_RESULTS.md#cross-platform-runtime-recovery)

## Windows canonical worker review

The confined `GatewayRunner` reaches the real `SessionAuthority` in the trusted storage process over an epoch-fenced pipe pair. Live binding recovery, explicit discard, queued cancellation, idle closure and retained reads passed the native diagnostic. Recovered viewer-close and unattended settlement, real provider execution and terminal transcript settlement, full SQLite native file lifecycle protection, an interactive WebSocket diagnostic and live Windows Hermes coexistence remain open. Installed canonical startup requires independent review and owner approval. [Current Windows evidence](TEST_RESULTS.md#windows-live-session-authority) · [Runtime boundary](WINDOWS_CANONICAL_WORKER_REVIEW.md#trusted-epoch-and-admitted-gatewayrunner-construction)

Direct IPv4 loopback still ends in Winsock `10060` for the zero-capability AppContainer worker. Ordinary references reach the same listener, and all references report network compartment `1` on Windows build `26100`. The opt-in WFP capture produced XML but no attributable terminating event. The direct negative assertion still fails. [Native network evidence](https://github.com/lumesky-nox/elnox-lab/actions/runs/47396733647)

The hosted Python 3.13.17 storage diagnostic links SQLite 3.50.4 and reports the upstream WAL-reset corruption warning. The x64 SQLite 3.54.1 candidate has verified upstream digests. Its CPython ABI, compiled features, native file lifecycle and recovery still need acceptance through Alt 2's runtime package. [Artifact handoff](WINDOWS_CANONICAL_WORKER_REVIEW.md#sqlite-artifact-and-file-lifecycle) · [Observed warning](https://github.com/lumesky-nox/elnox-lab/actions/runs/47410246727/job/145311512960)

Installed canonical startup still uses Linux ownership primitives in `elnox_session.run_gateway_child` and `elnox_gateway.serve`, including `/proc` and Unix peer credentials. The separate Windows diagnostic exercises the real runner and native process-tree lifetime. The installed Windows entry needs receipt enrollment and a finished native runtime boundary.

GPT-6.2 Astra High reviewed `1527b04536eaa252f440ee302a81bc7f6ce59211` and withheld activation approval. The review identified ambient filesystem, process and network rights on the ordinary principal. Since then, the disposable AppContainer fixture has verified restricted imports, transferred listener custody and trusted SQLite access over private pipes. The installed receipt still needs runtime and provider enrollment. The next diagnostic can proceed with existing infrastructure. [Review and acceptance gates](WINDOWS_CANONICAL_WORKER_REVIEW.md)

The trusted Windows store pins a complete crash-left WAL and SHM pair before SQLite reopens and retains those identities through service. The fixture refuses a partial pair before initialization. Verify fresh-file creation and mapping, checkpoint, repair, backup and cleanup on the patched engine before installed canonical startup. [Current native evidence](TEST_RESULTS.md#windows-live-session-authority)
