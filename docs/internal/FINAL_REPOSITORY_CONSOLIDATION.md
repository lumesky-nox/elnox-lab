# Repository consolidation handoff

The review candidate on `integration/final-complete-source` is `437c37402e3e0c6f85c50e294e7a0d6319a3cfc2` (tree `9a17653f64f73ee05373c83ba8f457d1105584af`). The archive branches from the candidate's complete source before the historical reports were removed. Both promotion targets remain at their original SHAs, and no branch was retired.

## Changes in this session

| Commit | Contents |
| --- | --- |
| `9d4a8cab8f0cc57a9a8d3439bea81f8b329df504` | Import 58 synthetic chat response fixtures and their schema, Python wire and replay checks, and Desktop event-intake and history tests from `0b6050b5c82e729690260901959fb89b4af83048`. The archive keeps the original check of fixture links into the historical inventory. |
| `5397038a96b4be8906ef6832ef05b1f1ca6d9e50` | Make JS autofix manual with the privileged job restricted to main. Add development to six diagnostic workflow routes. Route the existing CODEOWNERS paths to the repository owner. |
| `d11de7dedbf061d35e67e6f9c6a1cad979e9cda6` | Preserve three sections of Linux operating guidance in the active docs and remove 32 historical narrative documents from the candidate tree after archiving. Tests, fixtures, trace tooling, asset provenance and required notices remain in the candidate. |
| `0cffc61c6bea95def8522a5a4988fcfe2c84d252` | Align the TUI error event regression with the reviewed guidance to restart matching verified builds. |
| `a1fe3d0d82093068b542396b7c659f3628acb9c4` | Keep all new fixture checks while adapting their names and event assertions to the repository lint and code-health rules. |
| `437c37402e3e0c6f85c50e294e7a0d6319a3cfc2` | Match the actual elnox boot-failure title in the browser smoke tests and retain the TUI assertion within the existing line cap. |

The original Windows engineering tips, development and the integration candidate are all ancestors of consolidation. All 23 distribution commits and the finalization commit map to patch equivalents. The [ledger](BRANCH_INTEGRATION_LEDGER.md) records SHA pairs plus path-by-path object evidence for later revisions. The original chat, Desktop and branding audit branches and the five Dependabot branches contain the meaningful commits outside that source ancestry and patch equivalence. The only source-tree import from them was the chat compatibility fixture and tests. The archive keeps the audit material and all original branch tags. The five Dependabot PRs retain their separate dependency approval path.

The complete staged product code comes from reviewed consolidation. This session did not change the product runtime or its pins. The source inventory accounts for the Linux owned launchers and CLI/TUI/ACP, Windows canonical gateway and coexistence, SessionAuthority and SQLite, receipt and generation binding, pinned native engine distribution, limited Fenko Desktop chat, streaming/cancellation/restoration, custom profile and SOUL behavior, roster migration and plugin distribution. The current installation, signing, release, network and native admission restrictions remain in force. Static ancestry and file comparisons are separate from native behavior verification.

## Historical CI evidence

| Run | Verified result |
| --- | --- |
| [Windows x64 diagnostic engine](https://github.com/lumesky-nox/elnox-lab/actions/runs/47525614581) | Passed at its original pinned inputs. |
| [Windows receipt and stock coexistence](https://github.com/lumesky-nox/elnox-lab/actions/runs/47523677840) and [WFP diagnostic](https://github.com/lumesky-nox/elnox-lab/actions/runs/47514708498) | Receipt jobs failed the independent WFP proof. Existing evidence for coexistence does not qualify installed confinement. |
| [macOS ARM64 and Intel diagnostics](https://github.com/lumesky-nox/elnox-lab/actions/runs/47541524522) | Both diagnostic jobs passed. Intel evidence records the missing pinned cryptography wheel, so full Intel engine qualification remains blocked. |
| [Priority Fenko screenshots](https://github.com/lumesky-nox/elnox-lab/actions/runs/47368817424) | Linux Desktop and Intel receipt jobs passed, ARM64 receipt job was cancelled and the overall run failed. Both screenshots were verified against the downloaded ZIP. |
| [Newer native acceptance](https://github.com/lumesky-nox/elnox-lab/actions/runs/47514708924), [Runtime rehearsal](https://github.com/lumesky-nox/elnox-lab/actions/runs/47495935929), [Desktop packaging rehearsal](https://github.com/lumesky-nox/elnox-lab/actions/runs/47512718158), [Source rehearsal](https://github.com/lumesky-nox/elnox-lab/actions/runs/47511666613) | Each historical run reports success at its own head SHA. The selected diagnostic ZIPs are listed in the [recovery record](ARCHIVE_AND_RECOVERY.md). |

## Regression verification

The PM lock installed Python 3.14.9, Node 26.12.1 and pnpm 12.15.0. The repository Python runner initially failed before starting tests because the Cloud mount for `/var/tmp` is read-only. An external launcher redirected only that runner's scratch root to writable `/tmp`, preserving the runner, per-file isolation, test assertions and tracked source.

- The final Python chat fixture run passed 61 cases. The final Desktop fixture and browser startup smoke tests passed 38 cases. The corrected TUI version-skew and RPC behavior tests passed 135 cases. Four TUI cursor-drift cases passed on isolated retry after the broad run timed out under concurrent load.
- The inherited broad repository guard run reported Windows portability checks, literal fixture scratch paths and a storage-layer boundary finding in `elnox_windows_store.py` and native fixtures. Whole-tree Ruff also reported an inherited fixture style finding. The main-relative health ratchet flags other inherited integration delta items, including the Windows native fixture and existing large files. These predate this session's new fixture work and remain blockers for promotion review. The staging delta passes the code-health ratchet against consolidation, the blob-size and line-ending guards and whitespace checks.
- Two clean builds of the pinned application payload reproduced the original ZIP SHA-256 `7cac542de88efb6a03a4c15666d36c4dddc37470c9c24d8fdee90e2d9c808f32`. This verifies a pinned diagnostic input, with current application qualification tracked separately.
- Broad Dashboard tests recorded 638 passes and one timeout. The targeted page suite also failed when repeated on original consolidation. Several Electron full-suite failures reproduced on original consolidation, including private file-mode expectations, SSH temp-parent ownership and AppImage verification. Other Electron failures include download prerequisites and timeouts. These results keep promotion blocked pending independent review.

## Review and promotion boundary

Both original target tips are ancestors of the candidate. Main's full proposed delta and development's proposed delta are linked in [Main audit readiness](MAIN_AUDIT_READINESS.md). Neither target is synchronized to the candidate. Main retains its previous historical audit documents and its earlier product snapshot. Previous main and development trees are recoverable from their exact annotated tags and the restored local bundle. The archive is accessible separately.

Windows WFP attribution, native storage boundary review, Intel macOS dependency closure, installed ARM64 qualification, Desktop application admission and asset/license clearance, and approval of future release controls remain open. Alternate Codex local work and unpushed commits were inaccessible. The private external backup destination was unavailable. No deletion, force-push, promotion, production deployment or release was performed by this session.

## Staging CI

[Review-only CI run 47997320239](https://github.com/lumesky-nox/elnox-lab/actions/runs/47997320239) was dispatched with `release=false` on the exact staged commit. The first job was queued for `blacksmith-2vcpu-ubuntu-2404` when the archive reports were prepared.
