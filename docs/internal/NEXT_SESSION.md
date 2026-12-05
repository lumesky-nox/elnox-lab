# Handoff for Alt 1 and Main

On `integration/rebrand-candidate`, start with [INTEGRATION_READINESS.md](INTEGRATION_READINESS.md).
That branch holds the combined review candidate. Keep it separate from
`elnox-development` pending explicit promotion authorization.

Main completed the [native Windows stock-Hermes coexistence milestone](TEST_RESULTS.md#accepted-coexistence-result)
from `68cf7b1566acd2fb0753c313332aaf9a17471db1`. The receipt workflow
verified the original Hermes v0.23.6 checkout on an independent pinned
runtime, both startup orders, concurrent streams, and both process-death
recoveries. The same job retained all eight elnox authority epochs and
maintenance cases and failed only on the strict direct WFP requirement.
Installed activation still requires the attributed WFP evidence,
independent review and owner approval.

The integration takeover verified the source tips and merge parents at
`2fb8154c`. The Windows writer now checks the actual SQLite database, WAL
and SHM handles and keeps their pins through shutdown. Reopening a leased
writer requires an existing WAL database, with automatic quarantine, schema
repair and reopen-after-close disabled on this path. The native job is
still blocked on attributable network enforcement. [Combined test ledger](TEST_RESULTS.md#combined-candidate-takeover) · [Windows blockers](BLOCKERS.md#windows-canonical-worker-review)

Continuation from `86a9fff0` verified interruptions at two real schema
boundaries and the native page write inside a reader-limited PASSIVE
checkpoint. Native Windows also verified the handle-checked snapshot after
owner death and refused stale and repeated publication. The same Windows
lane completed eight authority epochs and served real diagnostic WebSockets
in epochs one, two and four for reconnect and ordered replay, cancellation
and retained follow-up.
The offline maintenance continuation binds the enrolled database and WAL/SHM
pair to one durable plan under the retained-store lease. Scope is quarantine
preservation and transactional FTS repair. The retained pair stays available
to SQLite across checkpoints. Start with the native maintenance ledger and
review the unsupported repair classes before widening that scope. The
direct-network gate still requires a terminating event attributable to the
confined worker. [Maintenance ledger](TEST_RESULTS.md#native-windows-offline-sqlite-maintenance) · [Acceptance gates](BLOCKERS.md#windows-canonical-worker-review)

## Original Windows workstream handoff

This handoff is maintained on `engineering/windows-gateway-runtime` in `lumesky-nox/elnox-lab`. Main uses `elnox-development` for reviewed integration. The default branch `main` and `elnox-development` descend from the parentless import `6a375b5383e59ceaf7bd8a04f88aa921c61e61d5`, whose tree exactly matched the former development tip `d957b8e8241fcce12aa51696914d157bba6f2f75`. The owner authorized removal of the former development and baseline refs. The original Hermes v0.23.6 history and authorship are upstream at `a6d60eda2aa6d0bf59189a79647ca8e35600a141`. The clean migration and README attribution are at `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`. [Provenance](UPSTREAM.md)

Refresh the assigned tracking ref with `git fetch origin refs/heads/engineering/windows-gateway-runtime:refs/remotes/origin/engineering/windows-gateway-runtime`. Compare `git rev-parse HEAD origin/engineering/windows-gateway-runtime` and inspect `git status -sb`. Configure local Git identity as `nox perofu <363093772+lumesky-nox@users.noreply.github.com>` before committing. Verify author and committer before pushing.

Read COINSTALL_ARCHITECTURE.md, BOOTSTRAP_OWNERSHIP.md, REBRAND_PLAN.md, COEXISTENCE_EVIDENCE.md, TEST_RESULTS.md and [OWNER_ACTIONS.md](OWNER_ACTIONS.md). Follow the model and delegation policy in [CONTINUATION.md](CONTINUATION.md). The High architecture review and startup inventory are complete in the imported tree. Historical commit IDs in these records identify evidence and provenance. They need not be ancestors of the current branches.

## Current checkpoint — cross-platform desktop alpha

Alt 1 continues Windows gateway work on `engineering/windows-gateway-runtime`. The confined `GatewayRunner` uses private session pipes to reach the real `SessionAuthority` in the trusted storage process. Native Windows completed a broker-backed Fenko turn, then streamed a follow-up using actual retained history under a fresh authority. Canonical transcript rows, result and terminal receipt commit atomically. A fresh owner restores both transcript projections. Native cancellation and provider disconnect leave the preceding committed rows intact. [Current results](TEST_RESULTS.md#windows-canonical-provider-execution) · [Runtime boundary](WINDOWS_CANONICAL_WORKER_REVIEW.md#canonical-text-execution-and-review-boundary)

The focused sidecar milestone binds SQLite's actual Windows handles before its first WAL read and SHM mapping. It exclusively creates fresh files, pins their identities, and requires existing sidecars to match their already pinned IDs on reopen. Keep the direct-network assertion and installed Windows ticket and chat gates. SQLite lifecycle work after initial mapping and the diagnostic `/api/ws` remain separate. [Sidecar verification](TEST_RESULTS.md#windows-initial-sqlite-sidecar-identity) · [SQLite and artifact contract](WINDOWS_CANONICAL_WORKER_REVIEW.md#sqlite-artifact-and-file-lifecycle) · [Blockers](BLOCKERS.md#windows-canonical-worker-review)

### Alt 1 continuation task

Fetch and verify this branch, then read the sidecar ledger and review the initial VFS guard's startup and shutdown boundaries. Confirm both native Windows jobs reached epoch 8, restored the transcript and reported only the known `10060` failure. Keep any later engineering to the next scope authorized by the owner. Use a separate worktree for that work and keep installer, UI and activation gates intact. [Native evidence](TEST_RESULTS.md#windows-initial-sqlite-sidecar-identity)

Alt 3's preserved `engineering/windows-canonical-worker` branch descends from `elnox-development` at `1527b04536eaa252f440ee302a81bc7f6ce59211`. Fetch development again before any authorized integration. UI and branding work remains independent. [Alt 3 verification](TEST_RESULTS.md#windows-canonical-worker-engineering-branch)

The Windows gateway transport proof passed under a disposable standard user. It checked both ends of the SID-restricted native pipe, refused a different process running as the same SID, passed the original bound Winsock listener to the verified child and confirmed that the job withdrew the child and listener when its supervisor died. The retained SQLite proof checked database and lock identities, a WAL commit across reopen and refusal of unknown sidecars. The same implementation revision passed the native Linux chat and Intel macOS receipt jobs. Its Apple Silicon job was cancelled before running. [Gateway evidence](TEST_RESULTS.md#windows-gateway-transport) · [SQLite and platform results](TEST_RESULTS.md#windows-retained-sqlite-lease)

The Windows source-install probe launched pinned Electron under the enrolled NTFS desktop lease through a PID-checked local named pipe. The bundled main verified the launch and selected its own storage and singleton before opening a restricted local window. Windows run `47364397751` passed sandbox, contention, forced launcher death, restart and synthetic Hermes checks as a standard user. [Native verification](TEST_RESULTS.md#windows-native-window-handoff)

GPT-6.2 Astra High completed the Windows architecture review and withheld activation approval. A standard-user control reaches the live canary while the confined attempt times out. Keep the strict requirement and the missing filter attribution visible while advancing the broker, listener transfer and the trusted storage contract. [Architecture and negative acceptance](WINDOWS_CANONICAL_WORKER_REVIEW.md) · [Original native evidence](TEST_RESULTS.md#windows-network-and-runtime-admission-checkpoint)

Linux uses a build-bound launcher to supply admitted Ozone preferences before Electron starts. The mock provider is explicitly enrolled by source setup in the existing installation receipt. Keep production credential intake and authenticated network transport independent of the fixture. Darwin now shares the POSIX source transaction with exclusive native rename, conservative peer path checks and descriptor ACL verification. Its native fixture checks source installation and the desktop lease before any app startup. Consult the [Darwin ledger](TEST_RESULTS.md#macos-source-installation-and-lease) and [owner actions](OWNER_ACTIONS.md).

Darwin verifies peer identity and transferred-listener custody under the installed desktop lease, including exact worker exit and lease reacquisition after supervisor death. The next stage is to admit a pinned worker and provider configuration and qualify scratch, filesystem, process and network isolation. [Darwin runtime handoff](WINDOWS_CANONICAL_WORKER_REVIEW.md#darwin-runtime-handoff)

Alt 2 owns the runtime package and receipt inventory. Pin the exact agreed interpreter, SQLite DLL and native dependency bytes before any installed receipt transition. Main owns the Desktop interface. After runtime acceptance and owner approval, Electron main can redeem private native tickets bound to installation, profile, instance, epoch and worker generation. The current restricted preload keeps the existing session and event contracts. [SQLite handoff](WINDOWS_CANONICAL_WORKER_REVIEW.md#sqlite-artifact-and-file-lifecycle) · [Owner gates](OWNER_ACTIONS.md)

## Prior checkpoint — native Linux window and owned gateway

Alt 1 resumed from the pushed `303ca306e989fd6a677beb454cd9e2489a24398c`. Linux on this host rejects the UID map as read-only, and the standard offline nonroot container rejects the namespace syscall. No native repeat was attempted here. Checkpoint `65588102c4eb8afa7cd362d17e327d34adefbf1a` adds the last fixed gateway startup phase to failures and distinguishes an early broker exit from a deadline. The combined fixture labels the retained seed and each native launch while preserving the existing deadlines and sandbox. [Latest evidence](TEST_RESULTS.md#native-repeat-diagnostics-and-host-regression)

Started from `443ab760e15ae83d0f6fe6df2e7bc0004540196e`. The existing controlled window launched twice against one enrolled installation using genuine Electron 44.10.2 in the offline Debian guest. Both launches selected Fenko and the same private partition, confirmed renderer sandbox flags in the kernel and preserved the synthetic Hermes peer. The separate storage-only contention test refused a second launch, preserved crash evidence and refused stale recovery. The outer cloud host still refuses unprivileged UID mapping.

The build-bound `--elnox-native-window-backend-probe` now links the controlled native window with the existing broker. The child must inherit the live state lease and prove the Chromium singleton parent and private socket peer. Main pins the verified backend generation before rendering and uses the existing read-only status contract after rendering. The probe closes the broker before exit. The installed Electron-shim regression reached window construction with the real owned gateway active and verified its withdrawal and preserved session after exit. Check [TEST_RESULTS.md](TEST_RESULTS.md#native-window-and-gateway-verification) for the distinct native integrated acceptance status.

This historical checkpoint completed one real Electron-to-gateway launch. The emulated guest intermittently missed the gateway rendezvous deadline. The hosted native Linux run subsequently completed repeat and abrupt acceptance. The results checkpoint `0343b0df08dbf68fe795d925d6665ad10c55a81f` preserves the prior [guest evidence](TEST_RESULTS.md#native-window-and-gateway-verification).

The opt-in `--elnox-probe-launch-config` at `36d31dd8b8ef452808bb4ab00b2f03176d877f80` reads the admitted profile under the existing lease and returns only the Linux Ozone platform and hint. The installed bundle ignores conflicting Hermes selectors and keeps credential files and desktop storage outside the read. Applying these choices in a product-owned relaunch remains separate from the X11 visible fixture. [Startup trace](BOOTSTRAP_OWNERSHIP.md#isolated-early-launch-configuration) · [Private alpha](#private-desktop-alpha)

## Prior checkpoint — owned Desktop status

The build-bound Linux pre-main probe now reads `/api/health`, `GET /api/profiles/active` and `GET /api/status` against the same receipt-admitted gateway. The two private reads redeem independent one-use native HTTP tickets. Electron checks the resulting installation, selected profile, instance, version and readiness before returning diagnostics. The gateway closes before the probe exits. The inherited Electron main and renderer are outside this path. Read the [startup trace and next dependency](BOOTSTRAP_OWNERSHIP.md#desktop-main-adoption-boundary), [verification](TEST_RESULTS.md#owned-desktop-startup-status) and [blocker](BLOCKERS.md#native-desktop-startup-boundary).

The later native window uses a window-lifetime broker for the already verified child and its native grants. The production startup path still needs the admitted profile for the flag reader and must scope or defer legacy credential migration before importing inherited main. Any future renderer work must preserve the separate Alt 2 response contracts.

## Prior checkpoint — default agent identity

The owner fixed the roster at **Fenko → scout → echo → null**. Fenko is the protected permanent home and orchestrator. scout is research and retains Quick and Deep config slots. echo is coding and debugging. null is reasoning, architecture and planning, with `"null"` always a literal profile ID. The main implementation is `e45a395abdb42d1d635819a4fad1f6b6e68c5265` and live legacy resume coverage is at `d736a669a4c146d7dd8bd504975808fa02e29fd1`. Start from the pushed `elnox-development` tip. Read [BOOTSTRAP_OWNERSHIP.md](BOOTSTRAP_OWNERSHIP.md#offline-roster-migration) and the newest [TEST_RESULTS.md](TEST_RESULTS.md) entry before changing the roster.

Version 2 aliases the compatibility selector `default` to Fenko for interactive product launches, preserves the inherited data root internally, ignores the v1 sticky file and requires the verified Fenko inode. Supported mutations are in the installed `elnox agent` commands. Existing source installations use the explicit, resumable offline transaction. The retired names remain only in legacy adapters, optional compatibility distributions, and historical evidence. The prior optional audit distribution is now `review`.

The Desktop checkpoint above extends the read-only status path using the admitted profile. Any pre-migration Desktop bundle must be rebuilt against the current receipt. Keep Alt 2's `audit/chat-response-verification` at `0b6050b5c82e729690260901959fb89b4af83048` independent. Integrate the v2 roster metadata separately when the renderer needs it. Leave chat, session and request IDs and response payloads on their existing contracts. See the remaining desktop gates below.

## What was recovered

At takeover the branch was `73ef5d0b`. The preserved Hermes v0.23.6 source is `a6d60eda2aa6d0bf59189a79647ca8e35600a141`. Alt 1 recovered service-name aliases, the idle catalog request, and focused Python/JS evidence. Alt 2 recovered the two earlier Electron failures on a normally owned filesystem, completed lint/typecheck and catalog/release work, and verified a connected TUI. Main consolidated tool and replay coverage, the ACP handshake, icon/locale evidence and a terminal renderer result. The renderer had 14,810 passes and two failures in one file across 1,703 files; its isolated unchanged four-test retry passed. Keep both results. These scoped historical batches overlap. Do not rerun the renderer, re-audit the catalog or sum overlapping batch counts for this task.

## What the owner-authorized review decided

- Select product identity at build/bootstrap. Resolve installation, principal, root, profile and private runtime together, including early recovery, desktop, ACP and restarted services. The resolver must survive a scrubbed environment and reject a foreign or overlapping root. Preserve plugin and provider contracts.
- Independently provision each product's grant. Preserve supplying-store provenance through refresh, keep profile/root/shared reconciliation within one product and project validated selectors last when spawning trusted helpers. Keep the cross-product exclusion for exclusive messaging resources separate from private gateway host records, tokens and credentials.
- Apply positive ownership checks to registration, attach, stop, profile removal, update and uninstall. Distinct launcher argv matters even with clean directories. Tie updates to the owning steward, trusted channel and installed receipt; retain user data by default. Preserve licensing, authorship and provider infrastructure.
- Five committed fixture programs cover inherited process/SCM classifiers, concurrent synthetic OAuth rotation and reconciliation, 28 service lifecycle orderings on modeled OS stores, four two-process external lease scenarios, and signed mock manifests with interrupted pointer-switch recovery. They did not install an elnox binary or register native services.

## Completed first production stage

`product_ownership.py` now resolves a trusted product/install descriptor and independent launch principal with read-only directory observations. It returns canonical code, data, profile, runtime, desktop and shared-auth locations and available directory identities. `tests/test_product_ownership.py` passed 94 tests on Linux with one native Windows junction case skipped. Five inherited packaging metadata cases also passed. The code is standalone and ready for the next bootstrap integration slice.

## Completed read-only admission stage

`elnox_bootstrap.py` now checks a fixed, POSIX-owned installation receipt and its live code-directory identity, refuses interrupted updates and resolves startup ownership for CLI, ACP, gateway and desktop. It returns the context without starting inherited components. 28 bootstrap and 94 resolver cases passed on Linux, with one Windows-only test skipped. See BOOTSTRAP_OWNERSHIP.md for invocation and receipt format.

## Completed platform verifier and launcher prototype

Windows admission now validates SID, DACL, reparse-point status and native file IDs on checked handles. macOS admission refuses nonempty extended ACLs. The disposable packaged launcher provisions a receipt and runs admission before spawning a stub payload. Linux recorded 146 passes and three native-only skips. The final tests and negative cases are in TEST_RESULTS.md.

## Completed Linux launch integration

The disposable package now supports `--launch-probe` for CLI, ACP, gateway and desktop. Admission and a second pending-update check precede resolving any launch target. The three actual Python entry files run their verified first-statement exit guards before any inherited import. Desktop starts the checked Electron binary in RunAsNode mode and reports its Electron version. Linux verified Electron 44.10.2. The gate still rejects Windows and macOS packaged probes, and the ordinary admission-only command remains available for native fixture verification. The run passed 168 tests, with four native cases skipped. See BOOTSTRAP_OWNERSHIP.md and TEST_RESULTS.md for reproduction.

## Linux runtime verification

The disposable Bubblewrap verifier reaches CLI help, ACP version dispatch and gateway module initialization. The Linux Electron 44.10.2 fixture now also passes receipt admission, application readiness, local page load and renderer sandbox checks in the offline Debian 13 VM. Kernel status confirmed seccomp filtering and NoNewPrivs. The post-run inventory and synthetic Hermes peer checks passed. The prior failure on a read-only procfs and the emulation timeouts are recorded in TEST_RESULTS.md.

The verification harness uses a minimal Electron app. Production desktop startup, GPU/display behavior and native Windows and macOS launch remain separate gates. See BOOTSTRAP_OWNERSHIP.md for isolation and reproduction.

## Dashboard branding checkpoint

Commit 91d6940642 changes the tab title and the mobile and desktop navigation wordmarks to elnox. The build and all 636 dashboard tests passed. See REBRAND_PLAN.md for the scope and TEST_RESULTS.md for commands.

## Completed major rebrand checkpoint

The historical home branding checkpoint is `6df424d430`. The Linux product-command fixture at `7296d25c92` checks receipt-bound read-only launches of `elnox` and `elnox-acp`. TUI branding and isolated source startup are at `ace72e1a88`. Desktop/web presentation is at `80c4d92970`. MORPHY uses the stock SOUL and root fallback at `6df424d430`. The getting-started page documents supported commands and customization. See TEST_RESULTS.md for the scoped test groups, retries and platform skips. The previous Chromium result remains evidence for the minimal renderer fixture.

## Linux text-session and starter profile checkpoint

The initial disposable text-session implementation landed at `211ea2093c`. Commit `d141f897de` introduced the current owned canonical gateway and superseded the temporary session worker. `elnox_gateway.py` supervises a separately admitted Linux child and checks its private Unix socket's kernel peer, inode, generation, profile, origin, instance and epoch before issuing a native scoped attach ticket. The actual GatewayRunner and canonical WebSocket API serve Ink, one-shot CLI and ACP text in fresh scratch profiles. The TUI handoff first landed at `f205d9f532`. See BOOTSTRAP_OWNERSHIP.md for launch commands and TEST_RESULTS.md for the verification scope.

Two-turn Ink and ACP fixtures exercised provider history. The overlapping-turn test held a live stock Hermes turn open during elnox's independent turn. Concurrent elnox launchers used separate scratch authorities. The control fixtures covered interrupted startup, stale socket nodes, changed generation or inode, same-UID foreign peers and crash-time recovery refusal. The packaged TUI refused recovery after its real gateway was killed. The gateway exited after losing its launcher in a separate packaged test. The gateway fixture authorizes only the enrolled mock loopback provider and disposable text RPCs.

The lifecycle checkpoint `a3534174c3`, with a portable test-collection follow-up at `533739b95a`, adds an eight-second shutdown watchdog, canonical ACP admission cancellation and locked scratch ownership records. Eleven packaged cases passed, including launcher death during streaming and a stalled provider response, next-launch cleanup, a new prompt after ACP cancellation, simultaneous Hermes and elnox turns and refusal to recover a crashed gateway. Cleanup preserves unmarked and foreign generations. See TEST_RESULTS.md for scoped runs and skips.

Optional SCOUT, VECTOR, FORGE, AXIOM and ECHO distributions landed at `9168c5c42a` under `starter-profiles/`. At `2d26626400` the sources define quick research, deep research, coding, complex reasoning and audit/review roles. Use the local source installer explicitly for each role. Those historical manifests and configs left model choice to the user, supplied empty tool selections and preserved the then-current MORPHY home. The protected Linux session fixture copies a selected persona only.

## Historical v1 four-agent provisioning

The former roster was MORPHY (main), ECHO (high reasoning), SCOUT (Quick and Deep research configuration) and FORGE (coding). The v2 roster above supersedes it.

`elnox_provision.py` seeds the four named profiles in an owned, canonical Linux root. It verifies the product receipt, principal, code inode, peer and runtime boundaries, stages the data under a parent directory lock, publishes with no-replace rename and enrolls the data identity atomically in the install receipt. The marker records the one-time installation transaction, independent of later roster contents. An enrolled legacy root without the marker stays untouched. Recovery after publication accepts only the marker bound to that installation, path and inode. See [BOOTSTRAP_OWNERSHIP.md](BOOTSTRAP_OWNERSHIP.md#disposable-default-agent-provisioning).

Admitted interactive launches on the v1 fixture selected MORPHY initially. On that historical path, explicit or sticky selection took precedence and missing or disabled MORPHY could fall back to `default`. An explicit disabled profile or disabled service pin is refused. The seed initializes separate configs and blank .env files, enables no named gateway multiplexing, and copies only the existing MORPHY SOUL. SCOUT's mode keys are user-editable configuration slots with no execution policy assigned.

## Retained Linux integration checkpoint

- `8a34845b` installs into a private Linux prefix using the checked one-time provisioning transaction, then publishes `elnox`, `elnox-acp` and read-only `elnox-desktop`. `0ebed4c6` pins and copies the upstream LICENSE for new installations. Repeat setup verifies the installed payload and preserves edited, renamed and removed profiles. This source path starts no service and does not install engine runtime dependencies.
- `9286d7cd` adds installed agent management over the inherited profile layout. It verifies and serializes file changes, supports file-digest edits, preserves the reserved `default`, and retires removed profiles without purging data. Live profile leases and unverified gateway markers refuse mutations. Config edits can set the model, provider and tool settings independently. Agent personas remain owner-authored.
- `8582309c` verifies retained per-profile SQLite storage and exposes `sessions-status`. The tests reopen real inherited SessionDB transcripts and recover a writer-crash WAL. A database receipt confers no attach authority.
- `a04d3642` checks the installed desktop roots and resolver bytes on the read-only route. It verifies valid and refused receipts without initializing Electron. The inherited Electron main still resolves its own feature and service state.
- `b9d3d35ae9` binds the retained mock runtime to the admitted database exclusively in the supervised gateway child. The canonical authority and blocking readers use the same lease-backed SQLite path. The runtime keeps scratch for configuration, credentials and sockets and uses the enrolled runtime root as the durable conversation working directory. With a staged and enrolled runtime, `elnox sessions`, `elnox chat --resume ID`, `elnox tui --resume ID` and ACP `session/load` exercise retained sessions. Ordinary source installation remains runtime-less.
- `9b69c84e20` checks owned gateway readiness from the build-bound Desktop entry. `--elnox-probe-session-backend` checks loopback health and `GET /api/profiles/active` with a one-use native HTTP ticket. The test runs the bundled entry with an Electron app shim. It does not start inherited main. The commit also adds explicit ACP detach and the enrolled store's FTS lock to support verified clean exit. See TEST_RESULTS.md.

## Next milestone and remaining risks

1. Use the hosted Linux job for native regressions and the separate source-installed mock-provider chat fixture for visible flow and retained context. Keep Electron's sandbox and the original admission and broker deadlines enabled.
2. Implement installation-bound real-provider credential intake before a user-operated alpha. Keep inherited main gated while its persistent writers, credential migration and saved-route selection can run. Keep `audit/chat-response-verification` independent.
3. Bind the Windows Electron launcher to the verified lease and port the receipt-bound canonical gateway and SQLite storage checks. Start the Darwin prefix from the receipt matrix. Keep packaging, signing and release decisions in [OWNER_ACTIONS.md](OWNER_ACTIONS.md).

The integrated Linux run passed 328 tests in 13 files with eight skips. Five focused live checks passed for TUI, ACP and simultaneous Hermes/elnox scratch sessions after correcting the optional ACP fixture dependency. See [TEST_RESULTS.md](TEST_RESULTS.md) for the command, live runtime results and limitations. Work on `elnox-development` with the owner's chosen model and at most two subagents. Checkpoint conservatively when usage is unavailable. When visible, start handoff around 5% and finish before 2%.

## Private desktop alpha

- The installed sandboxed Linux restart, contention and crash fixture passed. A product-owned launch still needs to apply the admitted display choices without losing the receipt and profile proof.
- The native chat mode passed on hosted Linux with the restricted preload and an enrolled mock provider. Fenko streamed in a real Electron window, reopened the same conversation against a fresh gateway, and streamed a follow-up using the retained exchange. Startup binds the committed top-level file document and keeps raw tickets and secrets in Electron main. Preserve the **Fenko → scout → echo → null** roster. [Visible native results](TEST_RESULTS.md#visible-fenko-chat-in-native-electron)
- Reuse the receipt-bound userData, sessionData, singleton and partition. Defer inherited stale-lock removal, credential migration, remote routes, generic discovery and installer/update side effects. A user-operated alpha needs an approved installation-bound provider credential path and a disclosed runtime source.
- A first downloadable Windows alpha requires a separate native Windows build and installer lane for the selected architecture. Verify the installed receipt and package identity, startup and restart, crash refusal, Hermes coexistence, and ownership-preserving install and uninstall on a disposable Windows host. Confirm the private delivery path and its applicable package signature or publisher identity before producing a downloadable artifact. [Windows packaging](DISTRIBUTION.md) · [Owner checklist](OWNER_ACTIONS.md)

### Owned desktop chat bridge

At `3d64ca8e0ec4f007f3484cb726466e4ace6e2e2f`, the parent-checked window broker can issue a one-use chat grant only on its private control channel. The isolated main-process client restricts its socket to numeric loopback, validates the grant against the admitted runtime root, and checks profile scope, instance and authority epoch through `runtime.describe` before forwarding any event. Its narrow IPC contract serves one exact top-level frame and uses the existing canonical JSON-RPC client and event format. The renderer-facing factory exposes no socket or ticket.

At `600ed8ba202135215ed4698caf70fa9d39173f0f`, the opt-in build emits the restricted `electron-elnox-chat-preload.cjs` artifact. It exposes only owned chat in the top-level frame. Both sides validate the same request schema. The `ElnoxChatConnection` adapter now reads the attested profile, dispatches canonical events and uses the existing transcript projection. Main rejects a foreign document and retires the route on top-level navigation, renderer loss or socket closure. The installed Linux fixture runs the bundled artifact and renderer connection under IPC shims, with real broker and gateway processes. It verifies streaming, clean shutdown, stored listing and a follow-up with the same session ID in a new gateway.

The built renderer has an `elnoxChat` entry branch. It mounts Fenko's conversation list and the existing Desktop transcript, with standard text input and controls. The preload waits for the owning main handler before requesting its attested status. The workspace presents only the enrolled Fenko home and the canonical history returned by `session.resume`. The ordinary app's multi-profile routing and extended settings stay outside this alpha workspace.

The hosted workflow runs the [controlled native acceptance fixture](BOOTSTRAP_OWNERSHIP.md#native-window-and-gateway-handoff) before the [visible Fenko chat fixture](BOOTSTRAP_OWNERSHIP.md#visible-native-fenko-chat). Windows receipt verification runs independently as a disposable standard user. [Windows lane](DISTRIBUTION.md#private-windows-alpha-preparation) · [Owner checklist](OWNER_ACTIONS.md)
