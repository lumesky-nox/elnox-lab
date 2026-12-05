# elnox integration candidate

Review branch: `integration/rebrand-candidate`. This candidate combines verified
distribution tooling and gated runtime diagnostics. Promotion and installed
Windows activation require separate owner authorization.

## Pinned source and merge record

| Role | Ref | Commit |
| --- | --- | --- |
| Base | `elnox-development` | `1527b04536eaa252f440ee302a81bc7f6ce59211` |
| Distribution | `engineering/rebrand-distribution` | `09b5b83ee9bf16a2a5ad838a21d0ab875906eed2` |
| Windows runtime | `engineering/windows-gateway-runtime` | `a54bd4a971c9c6d1f32a225601a6a1df7a0785d2` |
| Distribution merge | Two-parent checkpoint | `56542a936b4f768ab81d565a822adfb67efe3c9a` |
| Combined source | Two-parent checkpoint | `86d253835f89d0a23ab4100fba2d1d03b5fc4fc0` |
| Takeover baseline | `integration/rebrand-candidate` | `2fb8154cb828a75e9bfdfe3125fc570ac00ef04c` |
| Later distribution inspection | `engineering/rebrand-distribution` | `d0831334e27bc1e62a82db960fc8587e9a7ff2ac` |

Both source branches descend from the pinned base. The Windows tip adds a
handoff commit after the supplied `0543823d` checkpoint. Both rehearsals
used separate worktrees and non-committing merges. No conflict, deletion,
rename or overlap between the two branch path inventories was detected.
The takeover fetched and matched all four remote tips, verified both merge
parents and confirmed that the originating distribution and Windows handoffs
matched the copies at the starting integration revision. The development
baseline differs from that revision in 138 files.

- Distribution added 50 files and modified 32. It covers source installation,
  immutable packages, native and Desktop inputs, inventories, SBOMs and
  offline planning. It also gates the inherited updater, installer
  selection, release workflows and packaging entry points. It did not edit
  the Desktop renderer, preload, gateway authority or persistence.
- Runtime added 20 files and modified 35. It covers admitted gateway
  construction, protected native control and provider pipes, epoch-bound
  session authority, trusted SQLite handling and native diagnostics. It
  did not change lockfiles, installer entry points, roster IDs or Desktop
  renderer and preload code. Exact inventories can be regenerated with
  `git diff --name-status --find-renames BASE PIN`.

The parentless import and upstream Hermes v0.23.6 attribution remain recorded
in [UPSTREAM.md](UPSTREAM.md). Review CI is branch-scoped and skips artifact
upload. The rehearsal channel is file-only. Publisher, signer, package
identity, production feed and activation remain unavailable.

## Local verification

- Distribution rehearsal: 308 Python passes and eight platform/dependency
  skips across 14 files. Desktop builder and admission passed 29 tests.
  Electron TypeScript, changed-file Ruff and Git whitespace passed.
- Combined source: 345 Python passes and 11 skips across 27 files. The
  suite exercised admitted builder and SessionAuthority paths, Windows
  protocol unit tests, protected roster and migration, retained storage,
  source/desktop packages and updater refusal. Changed Python compiled and
  passed Ruff. No merge conflicts required manual resolution.
- The initial local test setup reused an interpreter beneath another
  checkout and placed fixtures under a synthetic `/tmp` owned by UID
  65534. Ownership/retargeting checks refused. Rerunning with a separate
  interpreter environment and workspace-owned scratch yielded the results
  above, without changes to ownership or updater admission.
- The distribution-only and combined Linux x64 runtime archives rebuilt
  byte for byte. Native CPython 3.14.9 loaded the 18 locked wheels and
  SQLite 3.53.1. The verified 21-component SBOM and read-only feed selection
  retained `activation: unavailable`; a substituted digest was refused.
- Combined Linux x64 Desktop inputs verified Electron 44.10.2, Node
  24.22.2, module ABI 149, N-API 10 and a locally built node-pty binding.
  The 24-component input SBOM and offline selection were verified. The
  independent verifier refused substituted feed and manifest pins and
  refused complete assembly without the approved main, preload and
  renderer. The result remains `missing-required-artifact`. The staged
  executable ran in Node mode for binding checks only.
- Combined source manifest SHA-256:
  `5452e115ceef6d4470b6548e71d67e09521628a22b0a89ff1845c308410078b0`.
  Runtime candidate manifest:
  `676f38a04d7469e84fad3f21b380b01486791681b139a36307c4151ebca1fe9d`.
  Partial Desktop candidate manifest:
  `6ca741196f0bc01ef2eef614735d65331e8c3b40b099e1ad0f61952869597332`.

## Compatibility and scope

| Boundary | Combined result and remaining requirement |
| --- | --- |
| Interpreter and dependency graph | Alt 2 qualifies packaging CPython 3.14.9 with a limited locked HTTP wheel set. Alt 1 confines diagnostic CPython 3.13.17 with its own pinned code and import inventory. Installed use needs the exact qualified transitive graph and generation-specific admission. |
| SQLite and loader | Alt 2's x64 SQLite 3.54.1 DLL candidate has a separate ABI result. Alt 1's alternate diagnostic checks that DLL under 3.13.17 as well as actual Windows WAL and SHM handles. Pin interpreter, `_sqlite3.pyd`, loaded SQLite path/digest and store lifecycle together before enrollment. The ordinary 3.13.17 diagnostic SQLite 3.50.4 has a documented WAL warning. |
| Source package and receipt | Offline source ZIPs carry a curated bootstrap/source-install subset with notices. The new runtime diagnostics are intentionally outside that subset. The installed receipt remains unchanged. Future enrollment must bind product, installation, platform, source/runtime/build manifests, interpreter/native bytes and receipt generation. |
| Identity and profiles | Fenko → scout → echo → null. Fenko stays protected, `"null"` is a string, and Scout retains Quick and Deep configuration slots. Tests covered migration, profile selection, preserved edits, collisions and retained session ownership. Existing provider and plugin identifiers are retained. |
| Gateway admission | Installed canonical gateway launch still requires an admitted Linux fixture profile. Windows diagnostics use the trusted private-pipe path and separate mock provider. The installed Windows route, production tickets and `/api/ws` remain gated. Direct networking still requires an attributable decision; Winsock `10060` is only a timeout. |
| Desktop | Existing owned window, restricted preload and Fenko renderer are the sources for a future approved application build. The inherited production builder refuses elnox until identity and feed approval. UI Studio assets are outside the build inputs. |

## Native evidence and next review

Prior distribution CI verified native inputs on all five targets
([Desktop](https://github.com/lumesky-nox/elnox-lab/actions/runs/47496421823),
[Python runtime](https://github.com/lumesky-nox/elnox-lab/actions/runs/47495935929)).
The earlier runtime branch passed [Linux and both macOS lanes](https://github.com/lumesky-nox/elnox-lab/actions/runs/47497516430).
The latest pre-integration [Windows standard-user run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47497740073)
failed the direct-network check after the focused SQLite and session
diagnostics. The combined starting revision passed hosted Linux, Intel
macOS and Apple Silicon. Its Windows standard-user job ran CPython 3.13.17
with SQLite 3.54.1 and reached canonical settlement, retained contextual
follow-up, cancellation, provider loss and owner recovery across eight
epochs. The sole reported failure was Winsock `10060` in the strict direct
network assertion. Both ordinary references reached the live listener and
the AppContainer worker did not. The observer found no attributable WFP
decision. [Combined native acceptance](https://github.com/lumesky-nox/elnox-lab/actions/runs/47499187717) · [Combined Windows log](https://github.com/lumesky-nox/elnox-lab/actions/runs/47499187673/job/145609106512)

The takeover code revision `95291efaab7c4aa9e2392b8959e75e7d60a03d29`
passed 382 Linux tests with 0 failures and 16 skips. The same revision
passed all three hosted native Linux and macOS jobs, and the four-platform
hosted source installation rehearsal. Windows receipt acceptance passed
the new storage checks and failed the strict network subcheck in both
standard and opt-in WFP runs. [Native matrix](https://github.com/lumesky-nox/elnox-lab/actions/runs/47511361520) · [Source installers](https://github.com/lumesky-nox/elnox-lab/actions/runs/47511666613) · [Windows receipt](https://github.com/lumesky-nox/elnox-lab/actions/runs/47511344358) · [WFP capture](https://github.com/lumesky-nox/elnox-lab/actions/runs/47511446934)

### Initial takeover verification and release gates

| Status | Evidence and remaining scope |
| --- | --- |
| Verified on native Windows | The canonical writer holds the database and sidecar pins through orderly close. A PASSIVE checkpoint stopped at an active reader's snapshot and completed after the reader closed. A subsequent process restored the exact transcript and observed the same WAL and SHM identities. The VFS validated the actual main-file handle and refused rollback-journal creation without altering the original bytes. [Checkpoint and cleanup](https://github.com/lumesky-nox/elnox-lab/actions/runs/47510507519/job/145644446895) · [Guarded main-file open and rollback refusal](https://github.com/lumesky-nox/elnox-lab/actions/runs/47510955123/job/145645863422) |
| Verified in Linux persistence tests | The dedicated leased writer reconciled a legacy WAL schema in place and refused missing, empty and rollback-mode stores without changing their files. Separate owner processes died at claim, after provider completion, and after commit before publication. Exact retry replayed a committed receipt, unknown work blocked its FIFO follower, and the deterministic provider received retained context on the successor's follow-up. [Test ledger](TEST_RESULTS.md#combined-candidate-takeover) |
| Diagnostic-only | Native AppContainer worker admission, transferred listener, Fenko SessionAuthority, the authenticated provider helper and the eight-epoch fixture run with disposable inputs. The native listener serves profile readiness. Ticket binding has isolated test coverage. The interactive WebSocket upgrade, viewer replay and disconnect behavior on that route, and live Windows coexistence with pinned stock Hermes are open. [Windows review](WINDOWS_CANONICAL_WORKER_REVIEW.md) |
| Blocked | The hosted Windows runner has yet to supply an attributable network drop. Interrupted schema migration and checkpoint, backup staging/publication, repair and quarantine, and authorized sidecar deletion still require native filesystem evidence. New Windows activation remains gated. [Remaining requirements](BLOCKERS.md#windows-canonical-worker-review) |
| Requires independent review | Qualify the final trust boundary for the worker, listener, broker, SQLite lifecycle and owner recovery alongside the exact runtime artifacts and eventual ticket path. Enrollment needs independent source and runtime pins plus verified loader paths and a reviewed receipt transition. [Windows review](WINDOWS_CANONICAL_WORKER_REVIEW.md) · [Enrollment interface](REBRAND_DISTRIBUTION_HANDOFF.md#integration-boundaries) |
| Requires owner approval | Installed runtime enrollment or receipt mutation, production Windows chat and ticket issuance, real provider access, promotion, application identity, signing and distribution channel selection. [Owner actions](OWNER_ACTIONS.md) |

The distribution branch advanced during the takeover. The candidate applied
the two new commits covering the read-only Desktop inspector and its build
evidence. Alt 2 compiled genuine inherited renderer and main outputs and
the receipt-bound restricted main and preload at the starting integration
revision. The inspection archive records the two component sets separately.
The integrated Desktop inspection and packaging suite passed 34 tests with
0 failures and 0 skips. The application result is `missing-required-artifact`.
[Compiled components and release scope](REBRAND_DISTRIBUTION_HANDOFF.md#first-release-source-build-and-packaging-readiness) · [Test ledger](TEST_RESULTS.md#combined-candidate-takeover)

The approved Desktop build requires `app.asar` and
`app.asar.unpacked/`, compiled main, restricted preload and renderer,
platform icon, loader and asset inventories, source/license notices, and
`desktop-build.json` bound to the selected commit, tree, lock and hashes.
[Packaging requirements](REBRAND_DISTRIBUTION_HANDOFF.md#integration-and-remaining-release-work)
· [Runtime review](WINDOWS_CANONICAL_WORKER_REVIEW.md)

### Native runtime continuation from `86a9fff0`

The standard-user Windows fixture terminated the leased owner before the
first legacy `ALTER`, between two `ALTER`s, and after the native database
page write inside a reader-limited PASSIVE checkpoint. Successors preserved
the database, WAL and SHM identities, exact model and display histories and
terminal receipt. The unknown head kept its follower queued across a second
restart. [Native recovery](https://github.com/lumesky-nox/elnox-lab/actions/runs/47514116636/job/145655706487)

| Status | Continuation scope |
| --- | --- |
| Verified on Windows | Guarded backup staging survived owner death during a page write. The successor refused stale and repeated publication, a substituted stage and an occupied destination. The exact canonical snapshot and original database and sidecar identities were preserved. [Windows snapshot](https://github.com/lumesky-nox/elnox-lab/actions/runs/47515533977/job/145660122577) |
| Diagnostic-only | Real Windows WebSocket clients verified streaming, viewer loss, replay, exact-generation cancellation and contextual follow-up across authority epochs. The restricted `hermes-gateway-v1` endpoint uses the transferred native socket and typed pipes to the trusted SQLite owner from the zero-capability AppContainer. [Native Windows](https://github.com/lumesky-nox/elnox-lab/actions/runs/47515762399/job/145660828330) |
| Blocked | The scoped WFP net-event query now succeeds. The terminating event attributed to the recorded worker and socket tuple is still missing. [Network and storage blockers](BLOCKERS.md#windows-canonical-worker-review) |
| Unverified | The full inherited Desktop boot under the owned runtime, live overlap with stock Hermes on Windows and the complete installed native dependency graph still need acceptance. [Review boundary](WINDOWS_CANONICAL_WORKER_REVIEW.md) |
| Independent review and owner approval required | Review must cover the precise installed runtime inputs, process and network confinement, storage, listener and tickets. The owner controls receipt transitions, production chat and credential activation, signing, distribution and promotion. [Owner actions](OWNER_ACTIONS.md) |

The full inherited Desktop navigation still uses legacy startup and IPC. The
first release requires the existing renderer under a receipt-bound Electron
entry with purpose-scoped bridges for the supported surfaces. The controlled
Windows window and diagnostic Fenko renderer provide evidence for individual
parts. [Desktop startup contract](WINDOWS_CANONICAL_WORKER_REVIEW.md#first-release-desktop-startup-contract)

### Offline Windows SQLite maintenance from `3e0db16e`

The trusted diagnostic owner seals a lease-bound plan, preserves the
database and its WAL/SHM as one checked recovery set, and publishes the
set by a native no-replace rename. Quarantine blocks ordinary startup.
Supported repair rebuilds derived search indexes with the existing
primitive in one checked transaction. SQLite keeps and resets the retained
store's sidecars under its guarded lifecycle. Read the native evidence
and unsupported repair classes before considering installed use.
[Final Windows evidence](https://github.com/lumesky-nox/elnox-lab/actions/runs/47519121061/job/145671260184) · [Maintenance ledger](TEST_RESULTS.md#native-windows-offline-sqlite-maintenance) · [Review contract](WINDOWS_CANONICAL_WORKER_REVIEW.md#offline-windows-maintenance)

### Native Windows live coexistence

The candidate receipt lane has a stock Hermes v0.23.6 fixture under the
same disposable standard user, with a separate interpreter, source,
profile, provider, and state. The eight elnox diagnostic epochs and
maintenance fixture passed in the same job. All six live overlap scenarios
passed independently of the direct WFP requirement. The latter failed on
Winsock `10060` with no attributable terminating event. Production
activation and Desktop startup retain their separate review gates.
[Native acceptance ledger](TEST_RESULTS.md#accepted-coexistence-result)
