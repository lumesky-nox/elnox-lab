# elnox consolidation review

**Verdict.** Ready for independent engineering review on `integration/rebrand-consolidation`. Release promotion is blocked by the platform, application-admission, provenance and authorization gates below.

## Verified inputs and ancestry

| Ref | Verified SHA | Relationship to the integration baseline |
| --- | --- | --- |
| `integration/rebrand-candidate` | `0dfebbb01db03d039ae4b326a734b0e70c27d47f` | Exact starting commit for the isolated worktree |
| `engineering/rebrand-finalization` | `c2dd1677551bb81c8b3ae5bed4befb7aa9ea8549` | One descendant commit |
| `engineering/rebrand-distribution` | `9b72e31f1d5a49bfc871273a465f52ae1f8d756e` | 119 baseline-side and 23 distribution-side commits from `09b5b83ee9bf16a2a5ad838a21d0ab875906eed2` |
| `elnox-development` | `1527b04536eaa252f440ee302a81bc7f6ce59211` | Baseline has 135 additional commits |
| `main` | `ab23a91c94db9036ee23adf9c9d1e0f4b465730d` | Protected comparison ref |
| `integration/rebrand-consolidation` implementation | `7417abc9f88e508ce3929c1a3a04ee3d6d350e40` | Final implementation and regression fix before adding this review. The handoff tip is the commit that adds this file. |

The baseline already contains the runtime integration, its source and diagnostic package formats, product-owned bootstrap and receipts, Linux and Darwin ownership work, the Windows SQLite and SessionAuthority work, and the gated Desktop path. All four Windows engineering tips are ancestors of the baseline.

| Already integrated engineering ref | Verified SHA | Additional baseline commits |
| --- | --- | --- |
| `engineering/windows-canonical-integration` | `621c6a6ab03e39d1c34ad2d048123ef9782da9e5` | 92 |
| `engineering/windows-canonical-takeover` | `6c54ee6bb498712da4103e4d98d4eff66500ebbe` | 98 |
| `engineering/windows-canonical-worker` | `4f94618865c9642097986f63d5887f2d27968c80` | 108 |
| `engineering/windows-gateway-runtime` | `a54bd4a971c9c6d1f32a225601a6a1df7a0785d2` | 54 |

`git log --cherry-mark` identified two distribution equivalents. `0b440de7` corresponds to `fc64c8e9` for compiled Desktop inspection and `d0831334` corresponds to `647e6531` for first-release blockers. Both were skipped. Baseline follow-up `86a9fff0` remains in the history. A whole-branch `git merge-tree --write-tree` reported a content conflict in `docs/internal/REBRAND_DISTRIBUTION_HANDOFF.md` and add/add conflicts in `scripts/elnox_first_release_inspection.py` and `tests/scripts/test_elnox_first_release_inspection.py`. Replaying the remaining commits chronologically applied cleanly. Those three files match the distribution tip after replay. All 22 cherry-picks match their original stable patch IDs and preserve the original author and source commit reference.

| Source | Staging | Review scope |
| --- | --- | --- |
| `9857bb62` | `747dd1a6` | Desktop asset provenance and portable evidence |
| `3d3081d2` | `6461b91a` | Compiled icon provenance and packaging verification |
| `c000f5f7` | `f39cecb1` | Stylesheet attribution and map artwork clearance ledger |
| `86a99edc` | `a40924e5` | Distribution integration rehearsal and release gates |
| `b170b008` | `c07b0e7b` | Updated rehearsal against the candidate |
| `e81f6649` | `f6195117` | Plugin compatibility and catalog metadata behavior |
| `3752686b` | `18796612` | Complete pinned Python application payload and engine stamp |
| `aa01f9ed` | `17414d27` | Pinned Windows x64 runtime builder and verifier |
| `6630698d` | `8435400b` | Standard-user native qualification |
| `ff5c65ca` | `52caa49d` | Startup bound to staged Python standard library |
| `94be05a3` | `da0cd06b` | Installed wheel metadata identity |
| `777bda0c` | `290f1a19` | Signed Defender loader module identity |
| `bc5f4e8f` | `ecaa7dc7` | Reviewed plugin fixture import identity |
| `64d47440` | `edbf4aec` | Native module inventory validation |
| `99cd057a` | `9d10e631` | Qualification account access to staged inputs |
| `3993d8ed` | `9bbf5836` | Windows loader allowance bounded to system paths |
| `161ff6c2` | `0de416c2` | Windows qualification and integration contract |
| `9ddc8904` | `42772713` | Pinned native macOS inputs, ARM64 packaging and Intel preflight |
| `bbfdebfe` | `9d6e1d83` | macOS checkout binding and extra native file refusal |
| `34fcdd21` | `4580174c` | Native built-in SQLite initializer identity |
| `9b72e31f` | `1af765fd` | macOS evidence and locked Intel wheel blocker |
| `c2dd1677` | `2189df95` | User-facing copy, prompt and translation finalization |
| Staging fix | `7417abc9` | Match the streaming accessibility test to the reviewed English loading label |

## Coverage and compatibility

The implementation changes 146 files against the baseline. Distribution work is in `scripts/elnox_dist`, `scripts/elnox_winengine`, `scripts/elnox_macengine`, `scripts/elnox_desktop_dist`, their entry points, two diagnostic workflows, packaging tests and fixtures, and internal evidence and notice files. Branding updates prompt and CLI/ACP copy, TUI locale overlays, Desktop translations and Dashboard text. The staging fix updates two test assertions from “Hermes is loading a response” to “Loading a reply” after reproducing the mismatch. The baseline passed the original suite 20/20, and the consolidated branch reproduced one failure with the reviewed label correctly rendered. Electron main, preload, package and protocol identities, dependency locks, native Windows authority and persistence, and the public README are unchanged.

- Fenko remains the protected home identity. The packaged default agents remain Fenko → scout → echo → null. Custom names, profile-specific SOUL precedence and the stock Hermes prompt path retain their existing behavior.
- `hermes://`, inherited CLI entry points and package identifiers remain operative. Product-owned roots, exact platform/runtime/receipt checks, SessionAuthority and transcript restoration remain on their existing paths. The diagnostic builders do not become installed launchers or acquire an enrollment path.
- Bundled plugin IDs and the plugin SDK, Portable Agent Plugin format, external Git provenance, catalog compatibility and profile-local data remain intact. Historical source ZIPs bootstrap installation, the earlier runtime ZIPs serve diagnostics, and the new application payload carries the full Python engine and inherited plugin catalog.
- Source/update admission remains gated. The artifact checks continue to enforce independent manifest and ZIP pins, architecture, safe staging roots and native loader inventory. Stock Hermes accepts its existing inputs through its inherited tooling. New elnox qualification workflows upload diagnostic artifacts on the source engineering branch only.
- Attribution retains the existing upstream license and notices. The Desktop asset review maps compiled stylesheet and icon components to their notices. Separate clearance remains open for copied artwork, replacement icons and redistribution notices with incomplete upstream text.

The Desktop source handoff still applies to `apps/desktop/src/main.tsx` (HUD title), `apps/desktop/src/app/session/hooks/use-prompt-actions/browser-manage-refusal.ts` (host guidance), and `apps/desktop/src/app/gateway/hooks/use-gateway-boot.ts` (JSON-RPC refusal copy). Main owns selecting the displayed label from the admitted product identity. The proposed interface is product-appropriate display text with the existing HUD window selection, browser-action policy and JSON-RPC `METHOD_NOT_FOUND` behavior preserved. Main also owns the logo replacements and the renderer/preload approvals needed to supply the complete application inventory. [Asset clearance and Desktop owner handoff](FIRST_RELEASE_DESKTOP_ASSETS.md#targeted-desktop-source-handoff)

## Local regression evidence

The package install used the existing pnpm lock and an offline cache with lifecycle scripts disabled. No Python or JavaScript pins changed.

- Python initial pass used `scripts/run_tests.sh -j 6` and passed 631 tests across 37 files, with 23 platform or packaged-runtime prerequisites skipped. Each line below groups files in the directory of its first entry.

```text
tests/agent/test_system_prompt.py test_soul_md_profile_isolation.py test_i18n_tui_packs.py test_prompt_caching.py
tests/tui_gateway/test_hud_surface_note.py test_i18n_methods.py
tests/hermes_cli/test_elnox_help_copy.py test_unsupervised_pid1_warning.py test_elnox_update_admission.py test_plugins_catalog_requires_hermes.py test_plugins_cmd_catalog.py test_default_plugins.py
tests/test_elnox_agents.py test_elnox_provision.py test_elnox_product_commands.py test_elnox_linux_session.py test_elnox_session_store.py test_elnox_bootstrap.py test_elnox_bootstrap_platform.py test_elnox_runtime_verification.py test_elnox_retained_runtime.py test_elnox_owned_gateway.py test_elnox_windows_network_evidence.py test_elnox_desktop_admission.py
tests/acp_adapter/test_acp_commands.py
tests/ci/test_prompt_surface.py
tests/scripts/test_bundle_payload.py test_elnox_source_package.py test_elnox_runtime_distribution.py test_elnox_desktop_distribution.py test_elnox_desktop_asset_review.py test_elnox_first_release_inspection.py test_elnox_engine_payload.py test_elnox_engine_stamp.py test_elnox_windows_engine.py test_elnox_macos_engine.py test_elnox_sqlite_candidate.py
```

- Additional ACP entry and gateway replay coverage used `tests/acp_adapter/test_entry.py`, `tests/tui_gateway/test_tui_gateway_event_replay.py` and `tests/tui_gateway/test_legacy_events_since_replay_epoch.py`. The four-file run including `tests/test_elnox_linux_session.py` passed 34 tests, with nine cases waiting for a built TUI.
- After `pnpm --dir ui-tui run build`, `HERMES_E2E_REQUIRE_TUI=1 scripts/run_tests.sh -j 1 --file-timeout 900 --file-retries 0 tests/test_elnox_linux_session.py -v` passed all 11 cases. The first attempt reached the default 300-second file timer while provisioning packages. The rerun extended that outer timer and retained the case assertions and deadlines. Coverage includes owned terminal and ACP turns, gateway loss and cancellation, separate profiles, live stock Hermes overlap and modified-bundle refusal.
- The focused run of `tests/test_elnox_retained_runtime.py` passed all three selected cases with the TUI built. It covered `installed_cli_restart_and_profile_lifecycle`, `legacy_gateway_sessions_resume_after_owned_roster_migration` and `installed_tui_restores_exact_session`, using `HERMES_E2E_REQUIRE_TUI=1` and a 600-second file limit. Across the Python runs, 675 distinct tests passed. Five Windows/macOS cases and six remaining retained-runtime cases are outside the local passing count.
- TUI passed 48 tests in seven files (`userMessages`, `userMessagesUnavailableMethod`, `brandingCanonicalSnapshot`, `i18nRuntime`, `replayGapReattach`, `sessionActivationPrompts`, `sessionResumeView`), `build:ink`, `i18n:keys:check` (1,451 keys), and `typecheck`.
- Dashboard passed 30 tests in `DashboardMovingModal`, `SharedMetricsConsentBanner`, `ChannelsPage.catalog`, `presets`, `session-import` and `session-mutations`, plus `typecheck`. A Vite build rendered in Chromium from a loopback fixture server. The title, elnox navigation, Classic Teal and named Nous metrics consent were checked against the real built web assets. API calls outside the fixture returned HTTP 503.
- Desktop passed 549 tests in 83 files after the loading label fix. The `vitest run` filters were `catalog-completeness`, `overlay-completeness`, `i18n/runtime`, `product-identity`, `deep-link-protocol`, `plugin-catalog-install`, `canonical-reconnect-replay-owner`, `canonical-session-updated-revision`, `session-transcript-paging`, `use-message-stream` and `thread/streaming`. Locale keys and renderer, Electron, E2E and builder configuration TypeScript checks passed.
- Ruff 0.15.22 passed on all changed Python files, ESLint passed on changed TUI, Desktop and Dashboard TypeScript, and `scripts/check --only health,blob-size,shims,line-endings --base 0dfebbb0` passed with zero blocking or advisory findings. `git diff --check` passed.
- Packaging validation rebuilt and verified the pinned application ZIP against the exact Git inventory, confirmed byte identity with the prior ZIP, and verified the Windows startup ZIP independently using the two digests below. It also verified historical source and Linux runtime packages using external manifest pins. The historical Desktop inspection returned `missing-required-artifact` for the application and `unavailable` for admission, as expected.
- The checkout-independent Linux plugin acceptance reran `stage-engine` for the rebuilt ZIP and used pinned Python 3.14 from an empty working directory. Bundled and catalog discovery, install disabled, enable, independent profiles, repeated default setup, update and removal with preserved data passed. The stock profile and staged application fingerprints matched before and after. The offline fixture refused the wrong Git SHA, path escape, incompatible version, recalled plugin and missing dependency wheel.

## Native evidence and qualified inputs

The application source pin stays at `3e0db16ef73f236fb03ca2595e5f1f4dea0de0ca` (tree `31fe14fd27dce582b298f36628b9b539c2cc1b5c`). Its application manifest SHA-256 is `8ead47b94a871c892d09238afee60d4b6819317f51b4a0618f8b7c04b98a69cc` and its ZIP SHA-256 is `7cac542de88efb6a03a4c15666d36c4dddc37470c9c24d8fdee90e2d9c808f32`. The Windows and macOS builder, verifier, fixture and workflow code match the revisions used for the hosted jobs listed here. Their paired assets remain tied to the pinned application above. The final display copy was tested against the consolidated checkout. Packaging that newer application needs a separately reviewed repin and fresh application/runtime pairing evidence on Linux x64, Windows x64 and macOS ARM64, plus Intel macOS when its lock closure is resolved.

| Subsystem | Status and evidence |
| --- | --- |
| Python, CLI, ACP, agents and prompt precedence | **Verified** in the focused Linux source tests, including profile and stock Hermes isolation. |
| TUI and Dashboard | **Verified** for the tested source, language and renderer contracts. Linux packaged TUI evidence has its own lane above. |
| Desktop renderer and identity | **Partially verified** by source tests. Native Electron, installed rendering and complete application admission remain gated. |
| Source installer and historical runtime packages | **Verified** for local package formats, bootstrap and refusal contracts. Release enrollment remains gated. |
| Linux engine, owned sessions and plugin staging | **Verified** for packaged terminal and ACP fixtures, checkout-independent use of the pinned application and the disposable offline plugin lifecycle. |
| Windows x64 full engine | **Verified** for the isolated standard-user diagnostic runtime, wheel and loader identities, SQLite and the fixture plugin lifecycle at `3993d8ed4128b9937ca2583b74e15f41d101535c`. It used CPython 3.14.9, 85 wheels and SQLite 3.54.1. ZIP SHA-256 `1d00c099db769bc6bc83393fdb456d900ad1f491672c8616a54b74c0c20c516b`, manifest SHA-256 `57a820c5eba717d577d7e8af84519df82e829aeab2ab4e6ce76bd82436eaf7f7`. [Hosted Windows job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47525614581/job/145691388182) |
| Baseline Windows canonical gateway and coexistence | **Partially verified** by source contracts and the inherited native diagnostic using elnox CPython 3.13.17. All six live stock Hermes coexistence scenarios passed, including overlapping conversations, separate state and restart. The hosted job itself failed the independent WFP assertion. The zero-capability worker timed out on Winsock `10060` without a correlated terminating filter event. Installed authority and WFP attribution remain gated. [Native coexistence](https://github.com/lumesky-nox/elnox-lab/actions/runs/47523677840/job/145685310092) · [Opt-in WFP diagnostic](https://github.com/lumesky-nox/elnox-lab/actions/runs/47514708498/job/145657585029) |
| macOS ARM64 full engine | **Verified** for the pinned diagnostic package and non-root qualification at `34fcdd21c99944c94addc173cb2ded99d0140555`. ZIP SHA-256 `a4cccef08e251ae6f2791fccd33976e1e886deec1bb0c46a22d87fa83180d27c`, manifest SHA-256 `d635ec49af27738c61d6b27f54e0748e91d84a350f12ed812cfd4da03509c574`. The hosted job covers native loader identity, SQLite, wrong architecture, altered wheel, stale app, foreign roots and unexpected native images. The artifact download returned HTTP 403 in this workspace. [Hosted ARM64 job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47541524522/job/145740627670) |
| macOS Intel full engine | **Blocked**. The verified interpreter preflight succeeds, but the locked `cryptography==50.0.2` wheel set has no Intel match. The preflight manifest SHA-256 is `08770f9f7b0e15b0f608152cf8ebfd34d97bb224571ac6b1372d84179c7f8250`. The artifact download returned HTTP 403. [Hosted Intel job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47541524522/job/145740627443) |
| Installed Desktop, production signing, protocol registration and updates | **Blocked**. Current end-to-end installed Desktop acceptance and feed publication are outside the evidence above. |
| Live production catalog and optional tools | **Not tested**. The exercised catalog and plugin-manager sources are local pinned fixtures. |

The hosted native results were reused for identical qualified inputs. No new hosted native matrix was dispatched from consolidation. Existing builder or native runtime verification did not require schema, installer or release-policy changes. See [baseline integration evidence](INTEGRATION_READINESS.md), [Windows packaging](ELNOX_WINDOWS_ENGINE.md), [macOS packaging](ELNOX_MACOS_ENGINE.md), [plugin compatibility](ELNOX_PLUGIN_DISTRIBUTION.md) and [branding verification](ELNOX_REBRAND_FINALIZATION.md).

## Remaining branches and promotion order

| Reference | Disposition |
| --- | --- |
| `audit/chat-response-surface` at `6a0ed3332679f8bd5e53531ac6b0c847d6c3cbf2` | Reference inventory. The existing integration replay and transcript contracts cover the pertinent regression paths. |
| `audit/chat-response-verification` at `0b6050b5c82e729690260901959fb89b4af83048` | Reference schema and synthetic fixtures for owner review. Extends the earlier surface audit with inventory and replay evidence. |
| `audit/desktop-feature-visibility` at `a2e392cf5934186c780fc0a1fc556c3c498d2957` | Reference coverage inventory, screenshots and mock showcase. Keep application UI and capability decisions under Main ownership. |
| `branding/elnox-visual-system` at `f38cb0a6e661fd5702d7c708c0f0642fbfa09e12` | Proposed art and design assets require Main selection and usage approval plus the redistribution review. None entered the staged package inputs. |
| Dependency update branches | Outside this integration. The source and dependency locks stay pinned. |

1. Independently review the replay, compatibility evidence and gate preservation on this staging branch. Reviewers can evaluate eventual promotion to `elnox-development` through the normal integration process.
2. Runtime owners should review the Windows WFP attribution and production receipt/generation binding. Qualify the installed ARM64 launcher separately, and revisit Intel after a reviewed lock can close its dependency gap.
3. Have the Desktop owner provide a complete approved application and artwork inventory, and finish redistribution review for copied map/sprite assets, uv and wheels lacking separate notices. Qualify the exact candidate application and per-platform installer and loader evidence together.
4. Obtain release authorization for final bundle identity, signing, notarization, protocol registration, update feeds and publication. Complete admission and negative acceptance tests for the authorized installed candidate before enabling those paths.
