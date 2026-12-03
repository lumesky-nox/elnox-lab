# Handoff for Main

Work on `elnox-development` in `lumesky-nox/elnox-lab`. The default branch is `main`. Both descend from the parentless import `6a375b5383e59ceaf7bd8a04f88aa921c61e61d5`, whose tree exactly matched the former development tip `d957b8e8241fcce12aa51696914d157bba6f2f75`. The owner authorized removal of the former development and baseline refs. The original Hermes v0.23.6 history and authorship are available upstream at `a6d60eda2aa6d0bf59189a79647ca8e35600a141`. See UPSTREAM.md for provenance. The clean migration and README attribution are at `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`.

Verify the remote with `git fetch --prune origin`, `git log -3 origin/elnox-development`, and `git ls-remote --symref origin HEAD 'refs/heads/*' 'refs/tags/*'`. Configure local Git identity as `nox perofu <363093772+lumesky-nox@users.noreply.github.com>` before committing. Verify author and committer before pushing.

Read COINSTALL_ARCHITECTURE.md, BOOTSTRAP_OWNERSHIP.md, COEXISTENCE_EVIDENCE.md, TEST_RESULTS.md and OWNER_ACTIONS.md. The High architecture review and startup inventory are complete in the imported tree. Historical commit IDs in these records identify evidence and provenance. They need not be ancestors of the current branches.

## What was recovered

At takeover the branch was `73ef5d0b`. The preserved Hermes v0.23.6 source is `a6d60eda2aa6d0bf59189a79647ca8e35600a141`. Alt 1 recovered service-name aliases, the idle catalog request, and focused Python/JS evidence. Alt 2 recovered the two earlier Electron failures on a normally owned filesystem, completed lint/typecheck and catalog/release work, and verified a connected TUI. Main consolidated tool and replay coverage, the ACP handshake, icon/locale evidence and a terminal renderer result. The renderer had 14,810 passes and two failures in one file across 1,703 files; its isolated unchanged four-test retry passed. Keep both results. These scoped historical batches overlap. Do not rerun the renderer, re-audit the catalog or sum overlapping batch counts for this task.

## What the owner-authorized review decided

- Select product identity at build/bootstrap. Resolve installation, principal, root, profile and private runtime together, including early recovery, desktop, ACP and restarted services. The resolver must survive a scrubbed environment and reject a foreign or overlapping root. Preserve plugin and provider contracts.
- Independently provision each product's grant. Preserve supplying-store provenance through refresh, keep profile/root/shared reconciliation within one product and project validated selectors last when spawning trusted helpers. Keep the cross-product exclusion for exclusive messaging resources separate from private gateway host records, tokens and credentials.
- Apply positive ownership checks to registration, attach, stop, profile removal, update and uninstall. Distinct launcher argv matters even with clean directories. Tie updates to the owning steward, trusted channel and installed receipt; retain user data by default. Preserve licensing, authorship and provider infrastructure.
- Five committed fixture programs cover inherited process/SCM classifiers, concurrent synthetic OAuth rotation and reconciliation, 28 service lifecycle orderings on modeled OS stores, four two-process external lease scenarios, and signed mock manifests with interrupted pointer-switch recovery. They did not install an elnox binary or register native services.

## Completed first production stage

`product_ownership.py` now resolves a trusted product/install descriptor and independent launch principal with read-only directory observations. It returns canonical code, data, profile, runtime, desktop and shared-auth locations and available directory identities. `tests/test_product_ownership.py` passed 94 tests on Linux with one native Windows junction case skipped. Five inherited packaging metadata cases also passed. The code is standalone and ready for the next bootstrap integration slice.

## Next task and remaining risks

1. Wire a read-only bootstrap caller that supplies verified installation receipts, principal, native base directories and known foreign roots before inherited imports. Start with a disposable launcher test for explicit profile, sticky versus pinned launch, scrubbed environment and interrupted checkout. Add matching Electron policy tests. Keep the resolver's observed snapshot separate from any authority to mutate.
2. Run the native Windows junction case and the macOS filesystem tests. Verify ACL and junction behavior, hard-linked credential files before use, mount aliases, privileged scope changes, and replacement between observation and mutation. Prove receipt and lock publication under concurrent starts and crashes before wiring writers.
3. Follow the native acceptance matrix in COINSTALL_ARCHITECTURE.md for reverse compatibility with unmodified Hermes, service read-back, external account locks and signed updater/rollback. Provider grant loss during rotation, package identities, release feeds and artifact notices remain separate gates. Preserve existing installations and use only disposable state until broader work is authorized.
