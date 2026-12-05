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

Both source branches descend from the pinned base. The Windows tip adds a
handoff commit after the supplied `0543823d` checkpoint. Both rehearsals
used separate worktrees and non-committing merges. No conflict, deletion,
rename or overlap between the two branch path inventories was detected.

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
diagnostics. These runs are evidence for their original revisions. A
combined hosted rerun is scoped to the candidate branch and uses the
SQLite candidate on Windows. It preserves the strict direct-network
assertion and keeps Linux screenshot files inside the runner.

Alt 1 must finish direct-network attribution, mapping and full SQLite
lifecycle review, diagnostic WebSocket authority, and Windows coexistence
against a live stock peer. Alt 2 needs an approved exact application bundle,
the selected runtime/native enrollment inputs and approved distribution
identity. The Desktop handoff calls for `app.asar` and
`app.asar.unpacked/`, compiled main, restricted preload and renderer,
platform icon, loader and asset inventories, source/license notices, and
`desktop-build.json` bound to the selected commit, tree, lock and hashes.
[Packaging requirements](REBRAND_DISTRIBUTION_HANDOFF.md#integration-and-remaining-release-work)
· [Runtime review](WINDOWS_CANONICAL_WORKER_REVIEW.md)

Review the candidate's local and hosted checks first, then seek explicit
authorization for any development merge. Independently qualify and approve
installed runtime enrollment before assembling or approving production
Desktop artifacts.
