# Handoff for Main

Work on `elnox-development` in `lumesky-nox/elnox-lab`. The default branch is `main`. Both descend from the parentless import `6a375b5383e59ceaf7bd8a04f88aa921c61e61d5`, whose tree exactly matched the former development tip `d957b8e8241fcce12aa51696914d157bba6f2f75`. The owner authorized removal of the former development and baseline refs. The original Hermes v0.23.6 history and authorship are available upstream at `a6d60eda2aa6d0bf59189a79647ca8e35600a141`. See UPSTREAM.md for provenance. The clean migration and README attribution are at `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`.

Verify the remote with `git fetch --prune origin`, `git log -3 origin/elnox-development`, and `git ls-remote --symref origin HEAD 'refs/heads/*' 'refs/tags/*'`. Configure local Git identity as `nox perofu <363093772+lumesky-nox@users.noreply.github.com>` before committing. Verify author and committer before pushing.

Read COINSTALL_ARCHITECTURE.md, BOOTSTRAP_OWNERSHIP.md, COEXISTENCE_EVIDENCE.md, TEST_RESULTS.md and OWNER_ACTIONS.md. The latest takeover requested GPT-6.2 Sol High with a limit of two concurrent subagents. The High architecture review and startup inventory are complete in the imported tree. Historical commit IDs in these records identify evidence and provenance. They need not be ancestors of the current branches.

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

## Next task and remaining risks

1. Scope the next display-only branding slice and its tests. Before exercising the inherited desktop main path, map and gate its recovery, gateway, registration and credential side effects under the ownership contract. The minimal sandboxed renderer smoke is already recorded.
2. Obtain native, non-elevated Windows and macOS runners and run their receipt, ACL, junction and packaged lockout cases. Keep packaged launch disabled until native checks pass. Include ancestor replacement, redirected paths, access-denied and packaged runtime dependencies.
3. Expand the disposable Python smoke beyond import and read-only CLI/ACP dispatch only after designing explicit mutation boundaries for session startup. The verifier leaves GatewayRunner, messaging adapters, recovery transactions and persistent state writers outside its scope. Retain eventual write-time receipt and filesystem identity checks, plus the distribution gates in COINSTALL_ARCHITECTURE.md.
