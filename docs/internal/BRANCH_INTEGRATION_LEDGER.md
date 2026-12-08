# Branch integration ledger

All 19 original branches are covered. A branch's Git creation event has no portable history record. Merge bases below are the observable ancestry points. Exclusive commits are relative to the original consolidation tip. The branch-local path inventories use that fork for branches outside consolidation, main for development, and the development merge base for ancestors of consolidation. Paths are classified by role. A preserved or later blob does not on its own establish behavioral equivalence.

Archive tags are annotated snapshot references. The table below identifies their exact targets and the per-branch details identify the tag object IDs. Five synthetic pull-request merge refs were captured in the bundle together with the five PR head refs.

The continuation refreshed the remote refs and confirmed the 19 annotated
snapshots. Main and development are still ancestors of the candidate. The only
post-handoff source changes are verification and Desktop test fixture adjustments
recorded in the [consolidation handoff](FINAL_REPOSITORY_CONSOLIDATION.md). They
add no branch imports and leave the replay and preservation records below intact.

| Original branch | Original tip | Commits outside consolidation | Status | Disposition |
| --- | --- | ---: | --- | --- |
| `audit/chat-response-surface` | `6a0ed3332679f8bd5e53531ac6b0c847d6c3cbf2` | 1 (0 equivalent) | Preserved | Archive the evidence. Retain the original tag. |
| `audit/chat-response-verification` | `0b6050b5c82e729690260901959fb89b4af83048` | 2 (0 equivalent) | Partial | Staging has regression fixtures and assertions. Archive has the complete audit and exact original tests by tag. |
| `audit/desktop-feature-visibility` | `a2e392cf5934186c780fc0a1fc556c3c498d2957` | 2 (0 equivalent) | Preserved | Archive the evidence. Retain the original tag. |
| `branding/elnox-visual-system` | `f38cb0a6e661fd5702d7c708c0f0642fbfa09e12` | 1 (0 equivalent) | Preserved | Proposed visuals, fonts, tokens, and assets stay on the tagged revision pending approval. |
| `dependabot/github_actions/actions-minor-patch-538ee4b2b4` | `1417eb3ab6df6985ec2a779026f6126de221cf1b` | 1 (0 equivalent) | Separate review | Keep the open PR and branch. CI dependency changes require separate compatibility and supply-chain review. |
| `dependabot/github_actions/actions/upload-artifact-7.0.2` | `8c956db67e724df9a4d086c76b7a0019fd491109` | 1 (0 equivalent) | Separate review | Keep the open PR and branch. CI dependency changes require separate compatibility and supply-chain review. |
| `dependabot/github_actions/astral-sh/setup-uv-10.4.0` | `ca510bd47dd84056a3820bfa0d966c3b688a2258` | 1 (0 equivalent) | Separate review | Keep the open PR and branch. CI dependency changes require separate compatibility and supply-chain review. |
| `dependabot/github_actions/cachix/install-nix-action-32.1.0` | `6f9639ef70e431336b3b751ad5e824647dbcc4d4` | 1 (0 equivalent) | Separate review | Keep the open PR and branch. CI dependency changes require separate compatibility and supply-chain review. |
| `dependabot/github_actions/docker/setup-buildx-action-4.4.1` | `9412c920733448ede3ec3d0c658818c20b094e57` | 1 (0 equivalent) | Separate review | Keep the open PR and branch. CI dependency changes require separate compatibility and supply-chain review. |
| `elnox-development` | `1527b04536eaa252f440ee302a81bc7f6ce59211` | 0 (0 equivalent) | Verified ancestry | Keep original tag. Review later file changes listed below. |
| `engineering/rebrand-distribution` | `9b72e31f1d5a49bfc871273a465f52ae1f8d756e` | 23 (23 equivalent) | Verified patches | Original commits retained by tag. Review descendants and staging workflow scope changes below. |
| `engineering/rebrand-finalization` | `c2dd1677551bb81c8b3ae5bed4befb7aa9ea8549` | 1 (1 equivalent) | Verified patches | Original commits retained by tag. Review descendants and staging workflow scope changes below. |
| `engineering/windows-canonical-integration` | `621c6a6ab03e39d1c34ad2d048123ef9782da9e5` | 0 (0 equivalent) | Verified ancestry | Keep original tag. Review later file changes listed below. |
| `engineering/windows-canonical-takeover` | `6c54ee6bb498712da4103e4d98d4eff66500ebbe` | 0 (0 equivalent) | Verified ancestry | Keep original tag. Review later file changes listed below. |
| `engineering/windows-canonical-worker` | `4f94618865c9642097986f63d5887f2d27968c80` | 0 (0 equivalent) | Verified ancestry | Keep original tag. Review later file changes listed below. |
| `engineering/windows-gateway-runtime` | `a54bd4a971c9c6d1f32a225601a6a1df7a0785d2` | 0 (0 equivalent) | Verified ancestry | Keep original tag. Review later file changes listed below. |
| `integration/rebrand-candidate` | `0dfebbb01db03d039ae4b326a734b0e70c27d47f` | 0 (0 equivalent) | Verified ancestry | Keep original tag. Review later file changes listed below. |
| `integration/rebrand-consolidation` | `588e8df14fef9122bb0ac6b976a2ada3e3c951b7` | 0 (0 equivalent) | Verified ancestry | Keep original tag. Review later file changes listed below. |
| `main` | `ab23a91c94db9036ee23adf9c9d1e0f4b465730d` | 0 (0 equivalent) | Verified ancestry | Keep original tag. Review later file changes listed below. |

## Per-branch evidence

### `audit/chat-response-surface`

- Annotated tag `archive/2026-12-08/audit/chat-response-surface` at tag object `06918dcdae1c2b35d3031ae8bd9573dfee448ef6` targets `6a0ed3332679f8bd5e53531ac6b0c847d6c3cbf2`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `650ced15994d8afe345c0a428183676cf35239ca` and `650ced15994d8afe345c0a428183676cf35239ca`.
- Branch-local path inventory starts at `650ced15994d8afe345c0a428183676cf35239ca`. It contains 2 changed paths.
- Archive the evidence. Retain the original tag.

| Original exclusive commit | Consolidation replay | Subject |
| --- | --- | --- |
| `6a0ed3332679f8bd5e53531ac6b0c847d6c3cbf2` | Outside consolidation | Document chat response and event surfaces |

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| A | `docs/internal/CHAT_RESPONSE_SURFACE_AUDIT.md` | document/evidence | `42a852e99e19fad7e5f404286de05c09bf9307a2` → absent | Outside staging. Original preserved by tag. |
| A | `docs/internal/CHAT_RESPONSE_SURFACE_INVENTORY.json` | document/evidence | `0e16029f7afde22c5f4fd8c6c797c62b7dabb2c7` → absent | Compressed archive copy verified byte-for-byte |

</details>

### `audit/chat-response-verification`

- Annotated tag `archive/2026-12-08/audit/chat-response-verification` at tag object `6ca9a22db65bc3332697acea72b1e2e04dcd47e5` targets `0b6050b5c82e729690260901959fb89b4af83048`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `650ced15994d8afe345c0a428183676cf35239ca` and `650ced15994d8afe345c0a428183676cf35239ca`.
- Branch-local path inventory starts at `650ced15994d8afe345c0a428183676cf35239ca`. It contains 19 changed paths.
- Staging has regression fixtures and assertions. Archive has the complete audit and exact original tests by tag.

| Original exclusive commit | Consolidation replay | Subject |
| --- | --- | --- |
| `6a0ed3332679f8bd5e53531ac6b0c847d6c3cbf2` | Outside consolidation | Document chat response and event surfaces |
| `0b6050b5c82e729690260901959fb89b4af83048` | Outside consolidation | Verify chat response audit and add compatibility fixtures |

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| A | `apps/desktop/src/app/session/hooks/use-message-stream/chat-response-fixtures.test.tsx` | test/fixture | `29b207e0801999c9bb810c8073924a161c2348da` → `29b207e0801999c9bb810c8073924a161c2348da` | Identical bytes and mode in staging |
| A | `docs/internal/CHAT_RESPONSE_AUDIT_VERIFICATION.md` | document/evidence | `471149264fede1c4bd11fe101a239b2377734a1f` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/CHAT_RESPONSE_SURFACE_AUDIT.md` | document/evidence | `6a356805939d840a06df20b6de2a50654f367a47` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/CHAT_RESPONSE_SURFACE_INVENTORY.json` | document/evidence | `35cba6a9349e0b3f7ba1fb4cb31696b8b8c4441a` → absent | Compressed archive copy verified byte-for-byte |
| A | `docs/internal/CHAT_UI_COMPATIBILITY_REQUIREMENTS.md` | document/evidence | `f8d613e50056aa3e02876af679005d091e878d46` → absent | Identical bytes and mode in engineering archive |
| A | `tests/fixtures/chat_response_surface/README.md` | test/fixture | `f7d69dcb4a2a36bf81ca64d6c1f408a9aa07c2ea` → `f94424d105126904fde658dc26dc2d3bf1f31d3a` | Staging adaptation. Exact original available by tag. |
| A | `tests/fixtures/chat_response_surface/approval.json` | test/fixture | `3cb160e5d408e514b5120a1c286bce24ba0488f5` → `3cb160e5d408e514b5120a1c286bce24ba0488f5` | Identical bytes and mode in staging |
| A | `tests/fixtures/chat_response_surface/ask.json` | test/fixture | `8bf2f470284eda8c7c3a823ed20ae044cc3f8061` → `8bf2f470284eda8c7c3a823ed20ae044cc3f8061` | Identical bytes and mode in staging |
| A | `tests/fixtures/chat_response_surface/background.json` | test/fixture | `fd8afc151f788898d6c938cc57067a0e709a3970` → `fd8afc151f788898d6c938cc57067a0e709a3970` | Identical bytes and mode in staging |
| A | `tests/fixtures/chat_response_surface/child.json` | test/fixture | `aeb10317890ea715a35ce89214b19c5902bfe574` → `aeb10317890ea715a35ce89214b19c5902bfe574` | Identical bytes and mode in staging |
| A | `tests/fixtures/chat_response_surface/connection.json` | test/fixture | `58310ae3ddc57663dae851c48b461530d6bad349` → `58310ae3ddc57663dae851c48b461530d6bad349` | Identical bytes and mode in staging |
| A | `tests/fixtures/chat_response_surface/history.json` | test/fixture | `bb25ad49b0572f624b663ea8a141ff8309d6c02c` → `bb25ad49b0572f624b663ea8a141ff8309d6c02c` | Identical bytes and mode in staging |
| A | `tests/fixtures/chat_response_surface/reasoning.json` | test/fixture | `0a3286f08ed8e23a263dfdf15c1cdf29f71508b8` → `0a3286f08ed8e23a263dfdf15c1cdf29f71508b8` | Identical bytes and mode in staging |
| A | `tests/fixtures/chat_response_surface/replay.json` | test/fixture | `1b34800c153f3c8a41c0d0bb3de961146a053317` → `1b34800c153f3c8a41c0d0bb3de961146a053317` | Identical bytes and mode in staging |
| A | `tests/fixtures/chat_response_surface/rich.json` | test/fixture | `8a805deac13271f4487c4014d0cf78d9dad8aace` → `8a805deac13271f4487c4014d0cf78d9dad8aace` | Identical bytes and mode in staging |
| A | `tests/fixtures/chat_response_surface/schema.json` | test/fixture | `3dc3688fb569b1c672f6e632e19b048e5f551a34` → `3dc3688fb569b1c672f6e632e19b048e5f551a34` | Identical bytes and mode in staging |
| A | `tests/fixtures/chat_response_surface/tool.json` | test/fixture | `a65823a39a8d9fbd156b0dd3ecb15d63cd9ca20a` → `a65823a39a8d9fbd156b0dd3ecb15d63cd9ca20a` | Identical bytes and mode in staging |
| A | `tests/fixtures/chat_response_surface/turn.json` | test/fixture | `4d4d898c9719761a4b5ab76d47a1ec8ad99cf3be` → `4d4d898c9719761a4b5ab76d47a1ec8ad99cf3be` | Identical bytes and mode in staging |
| A | `tests/tui_gateway/test_chat_response_surface_fixtures.py` | test/fixture | `48504268d88246708b8f75d0395106c5783cfbf8` → `bd6a8968feb51dfb0c245c8e1ef087a863baa71e` | Staging adaptation. Exact original available by tag. |

</details>

### `audit/desktop-feature-visibility`

- Annotated tag `archive/2026-12-08/audit/desktop-feature-visibility` at tag object `af26680686d503ef14d40bf96ba05447555a1de8` targets `a2e392cf5934186c780fc0a1fc556c3c498d2957`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `1527b04536eaa252f440ee302a81bc7f6ce59211` and `1527b04536eaa252f440ee302a81bc7f6ce59211`.
- Branch-local path inventory starts at `1527b04536eaa252f440ee302a81bc7f6ce59211`. It contains 12 changed paths.
- Archive the evidence. Retain the original tag.

| Original exclusive commit | Consolidation replay | Subject |
| --- | --- | --- |
| `a922bd0b841e6a3374c5bd75ca79e4a61a56c638` | Outside consolidation | Inventory the existing elnox Desktop entry points and feature gates |
| `a2e392cf5934186c780fc0a1fc556c3c498d2957` | Outside consolidation | Add Desktop visual coverage, Windows showcase and upstream comparison |

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| A | `docs/internal/desktop-ui-audit/DESKTOP_UI_AUDIT.md` | document/evidence | `7816d6f9376cf87124b8c58a679ba9eeb4179f31` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/desktop-ui-audit/ELNOX_UI_ADAPTATION_PLAN.md` | document/evidence | `c157fea2339919f8e654af20a99d5740d63e0513` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/desktop-ui-audit/FEATURE_VISIBILITY_MATRIX.md` | document/evidence | `f06c7ce07552ee5a57764f44a773b599ec2238ef` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/desktop-ui-audit/NEXT_SESSION.md` | document/evidence | `01a27622503a8e590beb27a3d5261128708a23d8` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/desktop-ui-audit/SETTINGS_REFERENCE.md` | document/evidence | `d1a6e2d65ed8cc33b7b70101d64375641b232464` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/desktop-ui-audit/TEST_RESULTS.md` | document/evidence | `cec382486c3edb45e7ba4be5b8c7328a8572aab8` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/desktop-ui-audit/UI_STATE_COVERAGE.md` | document/evidence | `f8f2c49c669969b01273fb6bd2a9cbe0b1d650bd` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/desktop-ui-audit/UPSTREAM_DESKTOP_COMPARISON.md` | document/evidence | `8258809ef42aa925ac242d61b32b07b9b3245bd5` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/desktop-ui-audit/WINDOWS_UI_SHOWCASE_GUIDE.md` | document/evidence | `5d369c6d24f10256157cb6846a7a5953309a4651` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/desktop-ui-audit/fixtures/showcase-provider.mjs` | test/fixture | `ce923fa4de917313ce9b5d41d7433092fe97446f` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/desktop-ui-audit/screenshots/fenko-first.png` | document/evidence | `a4694732e6a8f451a08608167fd333f2f42924e6` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/desktop-ui-audit/screenshots/fenko-resume.png` | document/evidence | `4f55c763ea9c879a8d7833e909f38e1ed2b3fbe2` → absent | Identical bytes and mode in engineering archive |

</details>

### `branding/elnox-visual-system`

- Annotated tag `archive/2026-12-08/branding/elnox-visual-system` at tag object `adcafabe47f17d05abd2555e19c20cdc956a11e6` targets `f38cb0a6e661fd5702d7c708c0f0642fbfa09e12`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `bd0022c764956f1e8a2f9e489154bb75c24a144e` and `bd0022c764956f1e8a2f9e489154bb75c24a144e`.
- Branch-local path inventory starts at `bd0022c764956f1e8a2f9e489154bb75c24a144e`. It contains 114 changed paths.
- Proposed visuals, fonts, tokens, and assets stay on the tagged revision pending approval.

| Original exclusive commit | Consolidation replay | Subject |
| --- | --- | --- |
| `f38cb0a6e661fd5702d7c708c0f0642fbfa09e12` | Outside consolidation | Prepare elnox branding and desktop design review |

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| A | `branding/README.md` | document/evidence | `2e6605d2dfa7e9981460a264ec0286fa5a859dd0` → absent | Outside staging. Original preserved by tag. |
| A | `branding/assets/documentation/elnox-small.png` | asset | `4c50211bcc83826d02dde139818221d8738eeeeb` → absent | Outside staging. Original preserved by tag. |
| A | `branding/assets/documentation/header.png` | asset | `75fe345ef2a2a814058fa051323fd2b9366c86f8` → absent | Outside staging. Original preserved by tag. |
| A | `branding/assets/github/readme-banner.png` | asset | `bcb3979dd3017618b33d3b6a3d13344e664067c1` → absent | Outside staging. Original preserved by tag. |
| A | `branding/assets/github/social-preview.png` | asset | `1cb36d57f4268263d2962879227c9f8c668f9502` → absent | Outside staging. Original preserved by tag. |
| A | `branding/assets/lockups/compact-black.svg` | asset | `5abfecf4c68f030e83650e7372666777e7edc37e` → absent | Outside staging. Original preserved by tag. |
| A | `branding/assets/lockups/compact-dark.svg` | asset | `734d9ef5bb8b5f27f880cbc6b354bed874a72655` → absent | Outside staging. Original preserved by tag. |
| A | `branding/assets/lockups/compact-light.svg` | asset | `33f790db9df739c93eba76d65c3fb844d90f8f78` → absent | Outside staging. Original preserved by tag. |
| A | `branding/assets/lockups/compact-white.svg` | asset | `2946dc6d2832cea461ad8bdf035e42c39d3e862d` → absent | Outside staging. Original preserved by tag. |
| A | `branding/assets/lockups/horizontal-black.svg` | asset | `079bd65fc50cae27e942fbcefb486fc368ac42bf` → absent | Outside staging. Original preserved by tag. |
| A | `branding/assets/lockups/horizontal-dark.svg` | asset | `01d6d0251c817c04ffa8a3c322286ba593b74422` → absent | Outside staging. Original preserved by tag. |
| A | `branding/assets/lockups/horizontal-light.svg` | asset | `36f146f50c73dc2276ca99b9d8d184ae62ea9a85` → absent | Outside staging. Original preserved by tag. |
| A | `branding/assets/lockups/horizontal-white.svg` | asset | `7ff0eb4cef588080f6ff4dcc515ccf27087a9f01` → absent | Outside staging. Original preserved by tag. |
| A | `branding/assets/web/open-graph.png` | asset | `6ecf2eb6a914b4e85c2475834bf623efafffbd73` → absent | Outside staging. Original preserved by tag. |
| A | `branding/design-system/fonts/Geist-Variable.woff2` | asset | `b2f01210625c8cc9939508fb1f7214d21eb41357` → absent | Outside staging. Original preserved by tag. |
| A | `branding/design-system/fonts/GeistMono-Variable.woff2` | asset | `dbdb8c2dfb0f9186c5564684e833a8b27ea52239` → absent | Outside staging. Original preserved by tag. |
| A | `branding/design-system/fonts/OFL.txt` | document/evidence | `8d003fec6b8a0f9f866ab1038579b6ea20926ac4` → absent | Outside staging. Original preserved by tag. |
| A | `branding/design-system/icons/LICENSE.txt` | document/evidence | `322e0d86e5b36cb0adb6f41132c7764b875a6d0a` → absent | Outside staging. Original preserved by tag. |
| A | `branding/design-system/icons/lucide.svg` | asset | `05c9f38572fb1dc6da885128e0cafea47cb57129` → absent | Outside staging. Original preserved by tag. |
| A | `branding/design-system/tokens/elnox.tokens.css` | asset | `652b858ee041c0ae49a1877400740b3c07452409` → absent | Outside staging. Original preserved by tag. |
| A | `branding/design-system/tokens/elnox.tokens.json` | asset | `8638dc285832b3064dbf35bd5e6c3e7b8478de6c` → absent | Outside staging. Original preserved by tag. |
| A | `branding/elnox-branding-review.zip` | asset | `bf8d8aa10010262b34b23009280f568cd9f0a9e3` → absent | Outside staging. Original preserved by tag. |
| A | `branding/handoff/asset-inventory.md` | document/evidence | `36ab2156f1caf9e75fd3a2da7aec6f9c4261e332` → absent | Outside staging. Original preserved by tag. |
| A | `branding/handoff/integration-guide.md` | document/evidence | `b28bb8ee9582ef6dc6121428e4e1c3b86410f2cf` → absent | Outside staging. Original preserved by tag. |
| A | `branding/handoff/ui-guidelines.md` | document/evidence | `14d30c27864bada63bb4ee19c6133d1d21d7db70` → absent | Outside staging. Original preserved by tag. |
| A | `branding/handoff/verification.md` | document/evidence | `3ece4e1333ba850bccebdd751a07e28d9035eee3` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/candidate.json` | asset | `f545b8ce9c662ddc5fd126f6f0915fa009b4982c` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/linux/elnox-128.png` | asset | `73a2e2199ebe4b7940d1ed87edd5ad78bdfaa06f` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/linux/elnox-16.png` | asset | `534b4ebf70a506c5f791899bbc87b6711b8e6f74` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/linux/elnox-24.png` | asset | `6d4cd610f0ca2cea6ebe72439f0972082f297a4f` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/linux/elnox-256.png` | asset | `eecc49af54aeccd70eceeee657f477fa0ee8cbbe` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/linux/elnox-32.png` | asset | `36f72f269657c63d1ca3dca02e3a1aa04a1fc65d` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/linux/elnox-48.png` | asset | `bb53f04ee433bdf86853255eef11aa49efc947f5` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/linux/elnox-512.png` | asset | `0b17e46acbffcb03a27d4256b50e2163532a6b4d` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/linux/elnox-64.png` | asset | `4cd569f8485a90d0329f44419cb0e180a3494bfc` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/macos/elnox-candidate-1024.png` | asset | `fd722c39e13b1fff659fb310f09de6c48fd7463c` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/macos/elnox-candidate.icns` | asset | `b1f239bad328732add867cfd95e3067b165de9fe` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/png/1024.png` | asset | `e39a1b0af18c44ffadb69e0c3e05550e39105de0` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/png/128.png` | asset | `73a2e2199ebe4b7940d1ed87edd5ad78bdfaa06f` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/png/16.png` | asset | `534b4ebf70a506c5f791899bbc87b6711b8e6f74` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/png/180.png` | asset | `c81cc485b2a38cf755f7ae08a3a06797c3e7c54e` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/png/192.png` | asset | `61f54ecd03b8ec6a2e8ac55045fcc04e075b3617` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/png/24.png` | asset | `6d4cd610f0ca2cea6ebe72439f0972082f297a4f` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/png/256.png` | asset | `eecc49af54aeccd70eceeee657f477fa0ee8cbbe` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/png/32.png` | asset | `36f72f269657c63d1ca3dca02e3a1aa04a1fc65d` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/png/48.png` | asset | `bb53f04ee433bdf86853255eef11aa49efc947f5` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/png/512.png` | asset | `0b17e46acbffcb03a27d4256b50e2163532a6b4d` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/png/64.png` | asset | `4cd569f8485a90d0329f44419cb0e180a3494bfc` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/web/elnox-192.png` | asset | `61f54ecd03b8ec6a2e8ac55045fcc04e075b3617` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/web/elnox-512.png` | asset | `0b17e46acbffcb03a27d4256b50e2163532a6b4d` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/web/favicon-16.png` | asset | `534b4ebf70a506c5f791899bbc87b6711b8e6f74` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/web/favicon-180.png` | asset | `c81cc485b2a38cf755f7ae08a3a06797c3e7c54e` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/web/favicon-32.png` | asset | `36f72f269657c63d1ca3dca02e3a1aa04a1fc65d` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/web/favicon-48.png` | asset | `bb53f04ee433bdf86853255eef11aa49efc947f5` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/web/favicon.ico` | asset | `c18d37094fac119afbd041a7789666c210a27e12` → absent | Outside staging. Original preserved by tag. |
| A | `branding/icons/candidate/windows/elnox-candidate.ico` | asset | `66d5b293b73c0ec85ae4e7a78a5f0b606ddc5f8e` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/app.css` | asset | `35e2faf35ca48c7483bc4d0534242720e499da0d` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/contact.png` | asset | `c1a266e99611bf76cb1a5b57b915dff86e2891a7` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/dark/agents.png` | asset | `4b148108d556ef6395fa9cb3a43c02e8084d814d` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/dark/chat.png` | asset | `d314edeb6bf072c59b0cf91549d728fab4b8ed92` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/dark/settings.png` | asset | `82fc3a273fa28404f8153e4bc4d05cbb9c0849e8` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/dark/setup.png` | asset | `9e280082cf09da46680b384ae8a143725ff517a6` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/desktop.html` | asset | `6c827bfd5f45a79d790b96f2b80342a694746e6d` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/desktop.js` | asset | `743d633e7ce5faa59cb10ce8c49cd7d5f61ac99f` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/icon-samples/01-meridian-16.png` | asset | `534b4ebf70a506c5f791899bbc87b6711b8e6f74` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/icon-samples/01-meridian-24.png` | asset | `6d4cd610f0ca2cea6ebe72439f0972082f297a4f` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/icon-samples/01-meridian-32.png` | asset | `36f72f269657c63d1ca3dca02e3a1aa04a1fc65d` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/icon-samples/02-circuit-16.png` | asset | `c5296fbffd9c13ac82baa6ee5250d6df7a689254` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/icon-samples/02-circuit-24.png` | asset | `89efa342a7acbf8014099e6118e5e74a08983b2d` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/icon-samples/02-circuit-32.png` | asset | `41b4a4bb48539bf32de5daa3e4eab0ac440ef050` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/icon-samples/03-rake-16.png` | asset | `0113898f6db041b7afe29fee407fb3623787c76d` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/icon-samples/03-rake-24.png` | asset | `cd774be2dbe2ceca455c5436d45c592632d42e89` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/icon-samples/03-rake-32.png` | asset | `3c5683cc921dc7b545c41593541cb5a46eb9372b` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/icon-samples/04-press-16.png` | asset | `408fca77258b963bcc6fa79ab32e8533868eac76` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/icon-samples/04-press-24.png` | asset | `c422591f3a531e402eaa6879c8ed3029565ead12` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/icon-samples/04-press-32.png` | asset | `356fba426b89be8a0f1147a797bcc133c34d5fdc` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/icon-samples/05-facet-16.png` | asset | `afd73f659b34ac60b74cc0ef0ae8736b153f0f7d` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/icon-samples/05-facet-24.png` | asset | `dde76b1360c597d5c43a8fc5f44db7bdf911ae3a` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/icon-samples/05-facet-32.png` | asset | `1f2e0c796209d5bee01b91060c6c35324489d094` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/index.html` | asset | `e7e2dc5da5994f084705504e6e5d5fa5c7ed6f66` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/light/agents.png` | asset | `3075945a54cafa8947e4ee260e8596e37d142b96` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/light/chat.png` | asset | `529bd74cd1e33c5a550eaddf8298887c040f2af8` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/light/settings.png` | asset | `7fe43dc7437f9df359ca1a3f530438f97bae0358` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/light/setup.png` | asset | `a11325c30869b503e1504e620fff72d0f5a246ff` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/logos.png` | asset | `eb6d39a73a9cd8c83740132cc03ae0d13c570ae1` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/palettes.png` | asset | `3a485d243bcf29511b3be871af5cc5ee5e903ebc` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/review.css` | asset | `fca6633f8425be97787bc360771d67ae5e2a6b06` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/review.js` | asset | `ddab020f121799aa50d14400051da735687467a9` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/states/chat-empty.png` | asset | `88b384876294022fd6ed4abf0263bab89f8a30eb` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/states/chat-error.png` | asset | `03e65e2200eb7db0deefaf4b5ec3d1fdc4bb8ca4` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/states/chat-streaming.png` | asset | `7baffc5a3a3dceda05a92f9a5be22f8ab1706ea8` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/states/compact-window.png` | asset | `bc7acf775e46c73abd8a6e8591d1813005989147` → absent | Outside staging. Original preserved by tag. |
| A | `branding/previews/states/provider-error.png` | asset | `7ff07539226c9b595842e8c5806952b1692522ff` → absent | Outside staging. Original preserved by tag. |
| A | `branding/source/candidates/01-meridian-1024.png` | asset | `e39a1b0af18c44ffadb69e0c3e05550e39105de0` → absent | Outside staging. Original preserved by tag. |
| A | `branding/source/candidates/01-meridian.svg` | asset | `3b40ad2bb89ba9d9db9c5b216e5bffdafb6246ab` → absent | Outside staging. Original preserved by tag. |
| A | `branding/source/candidates/02-circuit-1024.png` | asset | `ba5aa0751a3103e08b8e834f34c2a5e5dc2ba70d` → absent | Outside staging. Original preserved by tag. |
| A | `branding/source/candidates/02-circuit.svg` | asset | `fb9fdd818b8a2178f26fc453d1b7c9275cc2aeb6` → absent | Outside staging. Original preserved by tag. |
| A | `branding/source/candidates/03-rake-1024.png` | asset | `ace114e6152f346d83033d8fe7fa6c309953d5f4` → absent | Outside staging. Original preserved by tag. |
| A | `branding/source/candidates/03-rake.svg` | asset | `95feded5e2ddd4c64e358e8ababe240932ebbc37` → absent | Outside staging. Original preserved by tag. |
| A | `branding/source/candidates/04-press-1024.png` | asset | `48a35363d9ffb565128ed2e89bdb60ed166f7086` → absent | Outside staging. Original preserved by tag. |
| A | `branding/source/candidates/04-press.svg` | asset | `71b98f971176ffb753854cce09af2301207c2f6c` → absent | Outside staging. Original preserved by tag. |
| A | `branding/source/candidates/05-facet-1024.png` | asset | `ab56f4e4bb7e32f5e79a64d27bd18fc9d8aedbfe` → absent | Outside staging. Original preserved by tag. |
| A | `branding/source/candidates/05-facet.svg` | asset | `964e4477fdeabdd4e7e9df732c1565cfeccfa3f6` → absent | Outside staging. Original preserved by tag. |
| A | `branding/source/wordmark/elnox-black.svg` | asset | `fbc76d9dfcad8674202f07b05690de9806d79572` → absent | Outside staging. Original preserved by tag. |
| A | `branding/source/wordmark/elnox-dark.svg` | asset | `18ccecf1d726cf4e9382b5b54e91838e0dc1b726` → absent | Outside staging. Original preserved by tag. |
| A | `branding/source/wordmark/elnox-light.svg` | asset | `dc74acc352a1751568289002612e75013944f3aa` → absent | Outside staging. Original preserved by tag. |
| A | `branding/source/wordmark/elnox-white.svg` | asset | `cc1d1408cebbd0e1fff055516a0f4d78fe815d61` → absent | Outside staging. Original preserved by tag. |
| A | `branding/tools/make-icons.mjs` | asset | `9538423e76f67994f045f2f96aed893e60cd067a` → absent | Outside staging. Original preserved by tag. |
| A | `branding/tools/make-marks.py` | asset | `cb8885ff01dcceaf8bae14a1beb4fb3284fb60ca` → absent | Outside staging. Original preserved by tag. |
| A | `branding/tools/make-tokens.py` | asset | `b1147f3171b38ae63e5083728fdef2fe82dead60` → absent | Outside staging. Original preserved by tag. |
| A | `branding/tools/package-lock.json` | asset | `160627d984a01f748511f946099e1558d1d8796d` → absent | Outside staging. Original preserved by tag. |
| A | `branding/tools/package.json` | asset | `79169751e3c419008be4b3813c6b5724aaf93bec` → absent | Outside staging. Original preserved by tag. |
| A | `branding/tools/render.mjs` | asset | `66aa56a7b72d1bc9d94503cc509692b0addbebb0` → absent | Outside staging. Original preserved by tag. |
| A | `branding/tools/verify.py` | asset | `4c223300af49b214cfb73e94280435be2962ac5f` → absent | Outside staging. Original preserved by tag. |

</details>

### `dependabot/github_actions/actions-minor-patch-538ee4b2b4`

- Annotated tag `archive/2026-12-08/dependabot/github_actions/actions-minor-patch-538ee4b2b4` at tag object `e897ef2124cac08c73b869eb114b611ef63f759c` targets `1417eb3ab6df6985ec2a779026f6126de221cf1b`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `ab23a91c94db9036ee23adf9c9d1e0f4b465730d` and `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`.
- Branch-local path inventory starts at `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`. It contains 45 changed paths.
- Keep the open PR and branch. CI dependency changes require separate compatibility and supply-chain review.

| Original exclusive commit | Consolidation replay | Subject |
| --- | --- | --- |
| `1417eb3ab6df6985ec2a779026f6126de221cf1b` | Outside consolidation | chore(actions)(deps): bump the actions-minor-patch group with 8 updates |

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| M | `.github/workflows/archive-inputs.yml` | CI/ownership | `16be26ba9cd6ccbfbc22e202e746a3018a103c2d` → `693c3ff9197ae5efa622efe84cd7d896bb6148f7` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/bootstrap-installer-build.yml` | CI/ownership | `c7efb976e63cb5026a18ed1f1b15fb9d347af674` → `b11c5fc864f0695b88d7e8f0e7847537b0678dd0` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/bootstrap-installer.yml` | CI/ownership | `b1b376e91fe64edbc36fbb0161e7a27e80cfd07e` → `f74e41ee34f525b9d3b05158778c28e51e739129` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/canary-release.yml` | CI/ownership | `11e48c7a01f0e1c8062f381ff3a3093341b1775d` → `dd7227cfbd8d99f3475bc477f490ff0df78f4902` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/catalog-core-imports.yml` | CI/ownership | `ffef3bdc52f6d165414482fd21d9d9fdda8a35ee` → `009148ebf1062fc8afd838328bda4043fbfaa304` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/catalog-dead-repos.yml` | CI/ownership | `ba7c5e873a7d23b35ec387de01d61abbd18a2147` → `fba3eed53df14674ce2a3d957922eaf0dcd0fbf3` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/catalog-tests.yml` | CI/ownership | `eea3a8d6c641bc131fc5eb7528c78ab482b70c89` → `ae3e0b0026cfdf8d0175f2076c90d5204e573d5f` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/ci-review-comment.yml` | CI/ownership | `eabc3a47f6d17a4b8d88791159a6111bd9158018` → `798ec73e12bbb094d1f8161d58cc34208e5a4bbe` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/ci.yaml` | CI/ownership | `98732230f97378e28be27c28f1306eff566aa3f5` → `55288c4b1a6a0ad9d1419f092e2546b63bafb7b2` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/deploy-site.yml` | CI/ownership | `3af1e500d6f6b32b43be47732be9834f9edfe378` → `51090d9438ae76553b52d3e3b552e858a97f8675` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/desktop-bundle-smoke.yml` | CI/ownership | `b77e335e996f7933ff9b34f32be2aaf577377ae5` → `9c30bcfb0fc279db85e1ff10e2087ae21ac1dec2` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/desktop-bundled-release.yml` | CI/ownership | `aa9f7020dda9ccdab26adb4e58f93afdb39d5d64` → `df94f99aa0b1362dcd213407106ec2c401113ab9` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/docker.yml` | CI/ownership | `a19e0837a2d1bbd578cafcfbf9de0971e521d5f1` → `e05af15f965d387d0c9417578f8bd1836cf435d8` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/docs-search-monitor.yml` | CI/ownership | `84644a8170292750582f419c3d0d0232a3a11381` → `a810818a6432dd0a43d1a202f6f0ddfee77d9bb8` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/docs-site-checks.yml` | CI/ownership | `9d4a6dfd15382d4d8f82801e77ed0fa080a61368` → `be1a74d50aa1e82cfcebaf1d4a4988c172c69ff1` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/e2e-desktop-core.yml` | CI/ownership | `c514344c3104b1e5262d573a10c756c90fb06f12` → `c3252ed1f0d519437b9629e957d24a377b372fe5` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/e2e-desktop-update.yml` | CI/ownership | `96df6742d66564642d3dcf13695655ab4f641212` → `68f5a415fcc551d7c1e4d8f81316169fb97ddfbd` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/e2e-desktop.yml` | CI/ownership | `a193a7feeeede1a7d05175656f1474f837d8666d` → `d0ea8a16baf691353df9b0b3976ee7cf809aa95f` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/install-e2e-macos-run.yml` | CI/ownership | `06447e31805c2ea6d8a781ecd99e648627ce5ab4` → `54d7617a145d753c5de18277c21d20478978c6fd` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/install-e2e-red.yml` | CI/ownership | `793b354b6cbca3e5a1863a5dbfec25a5f281c693` → `655a7f069b2fdda4bc01ca7e44150b10037d8e88` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/install-e2e-run.yml` | CI/ownership | `a1cd78dae4ddbbdf380e243ad08475ba393bfbc7` → `de9ef23d6e9e36e8eb9676ae556623ae09baca66` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/install-e2e.yml` | CI/ownership | `0e940cdb18e17d260ec5fbc9685661c12eab4acd` → `75ab0bebfb20b450a9a6ee80e7fecf399c236dcf` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/js-autofix.yml` | CI/ownership | `3a272d32b42102c6a7900c5e12a0a473bbc07acd` → `710d8596aa29277ae645035befb869bcd3c77ae2` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/js-tests.yml` | CI/ownership | `26806850cde0766d29bd89a660955f66501ff3e6` → `a8b224b5035a5c3dbb06f1892114ee24e9addef5` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/lint.yml` | CI/ownership | `4b68950c6ae6d648b0493d84e26c7ae0c29b985b` → `0c7e86caf206a5b17aef7f6ed066f4c0e1dc83f4` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/live-providers.yml` | CI/ownership | `a7ab64eb27f65f11d30b324381ba079cb284e667` → `07d1dbce1c08dce1d6adcda64913d60520842fe8` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/nix.yml` | CI/ownership | `c675a4bd381364b741ed9184afa891d1f3e69c74` → `f99c75ce5d77434197496574c6acb21f6c80c4ca` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/osv-scanner.yml` | CI/ownership | `9fd9331bbec5d1d34ec7e3bddee2d904d4374275` → `1bd270ccd7a36a5b0ee342f8d7693c5d461398fe` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/plugin-catalog-ci.yml` | CI/ownership | `99938e4a9e111858ddde251940e7c37273aa1511` → `1cebc291ffe6cc28e3415330f198636a3e805e2f` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/pm-bundle.yml` | CI/ownership | `e21f43183a3263b96d5b163241625794db8db02b` → `ef29671e455b027ba31d0e515c9709558e26fe34` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/remote-backends.yml` | CI/ownership | `1e9838d32da5834b52566a41e71cc270be3bb399` → `27834e3e7c30231cf3bbeb50ee003563f576d8dd` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/repo-guards.yml` | CI/ownership | `ad8de792be701b96caed18db6be4ebfb96355e76` → `05b0c163ab8567eb3e16713c74486de63d83c161` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/rust-tests.yml` | CI/ownership | `04eacd96f4f57515b169275babeb4f77f9d9c0b3` → `1a66d561d1d57c63dd55e75c91c70858116fd076` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/sandbox-image.yml` | CI/ownership | `44e75f81f816faa663abeb7228c1dbdf0c93ddc4` → `0a37bf3fd76cc0fc3e646270f4e496fd89f6f646` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/skills-index-freshness.yml` | CI/ownership | `61b0e5a08d593f0fc429f2c51d952b193a078b3d` → `23932a29c2444f573cce2b63dacc4746a98b9978` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/skills-index.yml` | CI/ownership | `47fbb6067f2d3ba0093813b03156e5e0ce751a98` → `85987e8277fe3fb2dc01fe5751ed628892acc008` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/stable-release-publication.yml` | CI/ownership | `484edab4f299ca852e36633ec3dbd1a06b0da425` → `5cd9cf8c17eb018da8d06b7712f8150e83a696a8` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/stable-release.yml` | CI/ownership | `61c869099f63bfd3616343bb67119b785cb95133` → `eadead405857a94a58624dbb86ad79cd0f6c334f` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/termux-verify.yml` | CI/ownership | `0028fb881ac8ee0af4734b2472ec1d907dadb6e4` → `a305f50fc8a4ba513d84fa5e25f841773431e797` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/tests-os.yml` | CI/ownership | `8938c23b7865b7c197de5deb401446ab3b53a123` → `c806a02f1641409d08b051b5fee6eb92e7bcf1f6` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/tests.yml` | CI/ownership | `e81ec716a85d333b1f0eac5d4409192ad5bfefd1` → `fbdc4b9944a5f60c5af65fce7c3d800196d2f33b` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/windows-bundle-sdk.yml` | CI/ownership | `2f71e0e8e0b678f44befbfc9b7346b921881fa62` → `91cf116405c8aae10550b8fa9413bb181deb0d84` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/windows-desktop-attach-e2e.yml` | CI/ownership | `5baa52ff360ede29e87a4a38f4404fb0a1d558c2` → `4b3ae20e672ab847f9b35dfc2c8bd6fb1ff4c45a` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/windows-install-update-e2e.yml` | CI/ownership | `ca3c083afa4f4284e14e05dbfb7f91f8c23d91a1` → `7d2e4b46bd113eb22fe522436076517a538dc4e2` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/windows-venv-e2e.yml` | CI/ownership | `7fb5d2d98d46f8b0bd51f2e0a050ec2cbe57a551` → `bd537608eee78b4b9c79d78e04a59edff43abe5a` | Later staging revision. Original preserved by tag. |

</details>

### `dependabot/github_actions/actions/upload-artifact-7.0.2`

- Annotated tag `archive/2026-12-08/dependabot/github_actions/actions/upload-artifact-7.0.2` at tag object `128421eab5f6c619037ccd5c4049846bf4938dfe` targets `8c956db67e724df9a4d086c76b7a0019fd491109`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `ab23a91c94db9036ee23adf9c9d1e0f4b465730d` and `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`.
- Branch-local path inventory starts at `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`. It contains 19 changed paths.
- Keep the open PR and branch. CI dependency changes require separate compatibility and supply-chain review.

| Original exclusive commit | Consolidation replay | Subject |
| --- | --- | --- |
| `8c956db67e724df9a4d086c76b7a0019fd491109` | Outside consolidation | chore(actions)(deps): bump actions/upload-artifact from 4.6.2 to 7.0.2 |

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| M | `.github/workflows/bootstrap-installer-build.yml` | CI/ownership | `bc4033368d67ffd1e6ec9fe5fa758b3bf1ed2175` → `b11c5fc864f0695b88d7e8f0e7847537b0678dd0` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/ci.yaml` | CI/ownership | `465cc534cb942a58b2316cf214d83ead35d6c1db` → `55288c4b1a6a0ad9d1419f092e2546b63bafb7b2` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/desktop-bundle-smoke.yml` | CI/ownership | `77719c914fb14fa347f73bd3cf141fd79a4d1304` → `9c30bcfb0fc279db85e1ff10e2087ae21ac1dec2` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/desktop-bundled-release.yml` | CI/ownership | `0bc6011e152bae7b3703d38b92f0bc8b77d5b25c` → `df94f99aa0b1362dcd213407106ec2c401113ab9` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/docker.yml` | CI/ownership | `0d3265999fcc1ecc3130ec0a376a57c0dc64b66f` → `e05af15f965d387d0c9417578f8bd1836cf435d8` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/e2e-desktop-core.yml` | CI/ownership | `eda130b06039d98f3840c0532629a464233ce3cc` → `c3252ed1f0d519437b9629e957d24a377b372fe5` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/e2e-desktop-update.yml` | CI/ownership | `78d55069242d1ac9758e8ab372af07ba1e0cd15c` → `68f5a415fcc551d7c1e4d8f81316169fb97ddfbd` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/e2e-desktop.yml` | CI/ownership | `74558fad8cded1c0c90bbd471f6fd2ebde4be331` → `d0ea8a16baf691353df9b0b3976ee7cf809aa95f` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/install-e2e-macos-run.yml` | CI/ownership | `a8dd8ea9c95134bef9a92a63e10b3a895625ca0f` → `54d7617a145d753c5de18277c21d20478978c6fd` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/install-e2e-run.yml` | CI/ownership | `dd673c6b605092033e31cdb77788ab78170f9f43` → `de9ef23d6e9e36e8eb9676ae556623ae09baca66` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/install-e2e-windows-run.yml` | CI/ownership | `859c6ffad327438f8cef6858494548074a844db2` → `10551ec4c2d37cd66fad7b249e6cf42e22c5027a` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/install-e2e.yml` | CI/ownership | `07f14562290ba2ef8458541344912bd69177b427` → `75ab0bebfb20b450a9a6ee80e7fecf399c236dcf` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/js-autofix.yml` | CI/ownership | `31b8c0410d68291404e58db8c2e185205e2c679f` → `710d8596aa29277ae645035befb869bcd3c77ae2` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/live-providers.yml` | CI/ownership | `daba708550afcccfd73180e908ec30482f6813da` → `07d1dbce1c08dce1d6adcda64913d60520842fe8` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/repo-guards.yml` | CI/ownership | `695e06fbeddd47bbbc827547c0d29997bb992397` → `05b0c163ab8567eb3e16713c74486de63d83c161` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/sandbox-image.yml` | CI/ownership | `8aedc7d7a4d4ce8d26b8708aadd703ae0f039c53` → `0a37bf3fd76cc0fc3e646270f4e496fd89f6f646` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/skills-index.yml` | CI/ownership | `69ca0f1de5a1b0d31f707b3e4937ce563ed9ad3c` → `85987e8277fe3fb2dc01fe5751ed628892acc008` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/windows-desktop-attach-e2e.yml` | CI/ownership | `ba444262cfb92218c21565b5160267a755d13ff5` → `4b3ae20e672ab847f9b35dfc2c8bd6fb1ff4c45a` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/windows-install-update-e2e.yml` | CI/ownership | `1e2f733a2e0a39114c8507b7718bc9aa9fbd8919` → `7d2e4b46bd113eb22fe522436076517a538dc4e2` | Later staging revision. Original preserved by tag. |

</details>

### `dependabot/github_actions/astral-sh/setup-uv-10.4.0`

- Annotated tag `archive/2026-12-08/dependabot/github_actions/astral-sh/setup-uv-10.4.0` at tag object `edec87398df44be32ffa2b886dfd208702d9c81c` targets `ca510bd47dd84056a3820bfa0d966c3b688a2258`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `ab23a91c94db9036ee23adf9c9d1e0f4b465730d` and `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`.
- Branch-local path inventory starts at `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`. It contains 2 changed paths.
- Keep the open PR and branch. CI dependency changes require separate compatibility and supply-chain review.

| Original exclusive commit | Consolidation replay | Subject |
| --- | --- | --- |
| `ca510bd47dd84056a3820bfa0d966c3b688a2258` | Outside consolidation | chore(actions)(deps): bump astral-sh/setup-uv from 8.2.0 to 10.4.0 |

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| M | `.github/workflows/live-providers.yml` | CI/ownership | `daf292594e0dc8a4b6c3401f3cd3aa5e58731865` → `07d1dbce1c08dce1d6adcda64913d60520842fe8` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/tests.yml` | CI/ownership | `07787d978adb3c2d3971b3bf1c4289ac59ac09ad` → `fbdc4b9944a5f60c5af65fce7c3d800196d2f33b` | Later staging revision. Original preserved by tag. |

</details>

### `dependabot/github_actions/cachix/install-nix-action-32.1.0`

- Annotated tag `archive/2026-12-08/dependabot/github_actions/cachix/install-nix-action-32.1.0` at tag object `fb59476d66fccf9cc0a34673bbe06d95531a3d95` targets `6f9639ef70e431336b3b751ad5e824647dbcc4d4`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `ab23a91c94db9036ee23adf9c9d1e0f4b465730d` and `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`.
- Branch-local path inventory starts at `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`. It contains 1 changed paths.
- Keep the open PR and branch. CI dependency changes require separate compatibility and supply-chain review.

| Original exclusive commit | Consolidation replay | Subject |
| --- | --- | --- |
| `6f9639ef70e431336b3b751ad5e824647dbcc4d4` | Outside consolidation | chore(actions)(deps): bump cachix/install-nix-action |

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| M | `.github/workflows/nix.yml` | CI/ownership | `b16c946d9791ab358f1ef404fc7f1414bb531ff9` → `f99c75ce5d77434197496574c6acb21f6c80c4ca` | Later staging revision. Original preserved by tag. |

</details>

### `dependabot/github_actions/docker/setup-buildx-action-4.4.1`

- Annotated tag `archive/2026-12-08/dependabot/github_actions/docker/setup-buildx-action-4.4.1` at tag object `fae5789de843b702d681c78d70f0274ccf1f700b` targets `9412c920733448ede3ec3d0c658818c20b094e57`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `ab23a91c94db9036ee23adf9c9d1e0f4b465730d` and `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`.
- Branch-local path inventory starts at `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`. It contains 4 changed paths.
- Keep the open PR and branch. CI dependency changes require separate compatibility and supply-chain review.

| Original exclusive commit | Consolidation replay | Subject |
| --- | --- | --- |
| `9412c920733448ede3ec3d0c658818c20b094e57` | Outside consolidation | chore(actions)(deps): bump docker/setup-buildx-action |

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| M | `.github/workflows/docker.yml` | CI/ownership | `a8c4cb395099e4f55d1285850d43635b70f6b90f` → `e05af15f965d387d0c9417578f8bd1836cf435d8` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/sandbox-image.yml` | CI/ownership | `866bb22fc6f332a697d780aa363807b68993345c` → `0a37bf3fd76cc0fc3e646270f4e496fd89f6f646` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/stable-release-publication.yml` | CI/ownership | `9e7d3764c3bca6747d7e47994c4164a2f083a02a` → `5cd9cf8c17eb018da8d06b7712f8150e83a696a8` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/stable-release.yml` | CI/ownership | `658aef5f1da930f9549381b0890f33d64774adf5` → `eadead405857a94a58624dbb86ad79cd0f6c334f` | Later staging revision. Original preserved by tag. |

</details>

### `elnox-development`

- Annotated tag `archive/2026-12-08/elnox-development` at tag object `9931960deeac894ced21c0a30acfccf566d0966f` targets `1527b04536eaa252f440ee302a81bc7f6ce59211`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `1527b04536eaa252f440ee302a81bc7f6ce59211` and `1527b04536eaa252f440ee302a81bc7f6ce59211`.
- Branch-local path inventory starts at `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`. It contains 294 changed paths.
- Keep original tag. Review later file changes listed below.

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| A | `.github/workflows/elnox-native-acceptance.yml` | CI/ownership | `1b626cc4bd6220672f9151b9c73e2c5331b75452` → `18d73e0818fc973ecb6164f7b025fed1fc08231f` | Later staging revision. Original preserved by tag. |
| A | `.github/workflows/elnox-windows-receipt.yml` | CI/ownership | `2a14f00b32dc0671ef53da79f1f743cec6d07e4d` → `dfebf0fa1719f8e56bc89ac5b4531aaeb05a712c` | Later staging revision. Original preserved by tag. |
| M | `README.md` | document/evidence | `869fa48c4fad83fb68e26acc8b1c240f1c2e1134` → `869fa48c4fad83fb68e26acc8b1c240f1c2e1134` | Identical bytes and mode in staging |
| M | `SOUL.md` | document/evidence | `191317bc5457fda759a5b37b0a32ba958e627d7d` → `191317bc5457fda759a5b37b0a32ba958e627d7d` | Identical bytes and mode in staging |
| M | `acp_adapter/commands.py` | source/config | `3b709cf451a43db478148d3bcd20b8b7e1028022` → `3b709cf451a43db478148d3bcd20b8b7e1028022` | Identical bytes and mode in staging |
| M | `acp_adapter/entry.py` | source/config | `8e72ac6455ae7b0b3d8ae763d837ccb6f9b1537b` → `3d6fe1cdacd77a6c1d0f92b85c0331c938b54241` | Later staging revision. Original preserved by tag. |
| M | `agent/onboarding_session.py` | source/config | `1f6fe5151275c8722b0e1176b05b324817b3c9e3` → `1f6fe5151275c8722b0e1176b05b324817b3c9e3` | Identical bytes and mode in staging |
| M | `agent/onboarding_text.py` | source/config | `bf40e24c5775045af4a39a73616efa54a7ededc5` → `bf40e24c5775045af4a39a73616efa54a7ededc5` | Identical bytes and mode in staging |
| M | `agent/prompt_builder.py` | source/config | `69f330c6512fe326067c18c3da2de3e71ec512f2` → `bb45668882d619180c4589ed29bdf8789d25cd1e` | Later staging revision. Original preserved by tag. |
| M | `agent/system_prompt.py` | source/config | `6b48ea88b45cfccaed223a14f739c7970355b7e5` → `6b48ea88b45cfccaed223a14f739c7970355b7e5` | Identical bytes and mode in staging |
| A | `apps/desktop/electron/elnox-chat-bridge.test.ts` | test/fixture | `c76d82abd0024f4f4594a45c67dcf9dc2e7727b8` → `c76d82abd0024f4f4594a45c67dcf9dc2e7727b8` | Identical bytes and mode in staging |
| A | `apps/desktop/electron/elnox-chat-bridge.ts` | source/config | `3c08d0a20e93af0afca1f16c8f66b0013d4b0619` → `3c08d0a20e93af0afca1f16c8f66b0013d4b0619` | Identical bytes and mode in staging |
| A | `apps/desktop/electron/elnox-chat-preload.ts` | source/config | `158ff9ce508d1efc5919cbb332d230d3e7a356ee` → `158ff9ce508d1efc5919cbb332d230d3e7a356ee` | Identical bytes and mode in staging |
| A | `apps/desktop/electron/elnox-entry.ts` | source/config | `31686380247f5e07d75feb3b40fb7626effadf96` → `31686380247f5e07d75feb3b40fb7626effadf96` | Identical bytes and mode in staging |
| A | `apps/desktop/electron/elnox-linux-launch.ts` | source/config | `3f5446eafba101da51f4673afe636c476c9c102f` → `3f5446eafba101da51f4673afe636c476c9c102f` | Identical bytes and mode in staging |
| A | `apps/desktop/electron/elnox-native-chat.ts` | source/config | `0bc677cb8ee2207bec62f39cdaac9fc5b565a5b6` → `0bc677cb8ee2207bec62f39cdaac9fc5b565a5b6` | Identical bytes and mode in staging |
| A | `apps/desktop/electron/elnox-native-window.ts` | source/config | `8b81c469c4a8b2d0352a29af590c7f80cd74c88d` → `8b81c469c4a8b2d0352a29af590c7f80cd74c88d` | Identical bytes and mode in staging |
| A | `apps/desktop/electron/elnox-owned-chat.ts` | source/config | `369dfd84cbed9337872e6b17aef98dd07ed50c73` → `369dfd84cbed9337872e6b17aef98dd07ed50c73` | Identical bytes and mode in staging |
| A | `apps/desktop/electron/elnox-startup.ts` | source/config | `7b1083042ca6254a474a738a1246cad3bde6ef68` → `7b1083042ca6254a474a738a1246cad3bde6ef68` | Identical bytes and mode in staging |
| A | `apps/desktop/electron/elnox-window-backend.test.ts` | test/fixture | `2de6da8631e0f94e152111fe5b058115625dcfef` → `2de6da8631e0f94e152111fe5b058115625dcfef` | Identical bytes and mode in staging |
| A | `apps/desktop/electron/elnox-window-backend.ts` | source/config | `4e4885a7d0c3cbc5c8308f8d4435dc103d8a28f6` → `4e4885a7d0c3cbc5c8308f8d4435dc103d8a28f6` | Identical bytes and mode in staging |
| A | `apps/desktop/electron/elnox-windows-window-preload.ts` | source/config | `dca9915d74d6c84c4921ad47e4959563e5bbbdae` → `dca9915d74d6c84c4921ad47e4959563e5bbbdae` | Identical bytes and mode in staging |
| A | `apps/desktop/electron/elnox-windows-window.ts` | source/config | `7d69dc506b4b57682d06f275fa68352920f926f1` → `7d69dc506b4b57682d06f275fa68352920f926f1` | Identical bytes and mode in staging |
| M | `apps/desktop/electron/local-runtime-version.test.ts` | test/fixture | `c450b9d0652160b5c0411ca851d727239cce365c` → `c450b9d0652160b5c0411ca851d727239cce365c` | Identical bytes and mode in staging |
| M | `apps/desktop/electron/local-runtime-version.ts` | source/config | `83acf1639d36c90aaf05fdb53972db7a786a6036` → `83acf1639d36c90aaf05fdb53972db7a786a6036` | Identical bytes and mode in staging |
| M | `apps/desktop/electron/main.ts` | source/config | `1bacd016e52896b20df21f99cb4973bc4023726b` → `1bacd016e52896b20df21f99cb4973bc4023726b` | Identical bytes and mode in staging |
| M | `apps/desktop/electron/product-identity.test.ts` | test/fixture | `9e1bee006a912604069cfec1f9784ee1f29f4cf6` → `9e1bee006a912604069cfec1f9784ee1f29f4cf6` | Identical bytes and mode in staging |
| M | `apps/desktop/electron/product-identity.ts` | source/config | `4dc6954d80fd72c7ae53b7d54f0cf510918fd2f6` → `4dc6954d80fd72c7ae53b7d54f0cf510918fd2f6` | Identical bytes and mode in staging |
| M | `apps/desktop/electron/wslg-launch.ts` | source/config | `0ad0e76421d9f655edfdca8b030fb8ae540221c5` → `0ad0e76421d9f655edfdca8b030fb8ae540221c5` | Identical bytes and mode in staging |
| M | `apps/desktop/index.html` | source/config | `a73302b19cdbdc2f1c162f5b466de5eb14df1b6e` → `a73302b19cdbdc2f1c162f5b466de5eb14df1b6e` | Identical bytes and mode in staging |
| M | `apps/desktop/scripts/bundle-electron-main.mjs` | source/config | `f3d8bd42c197d84edda5b62f4fb2c83e27aee91c` → `f3d8bd42c197d84edda5b62f4fb2c83e27aee91c` | Identical bytes and mode in staging |
| A | `apps/desktop/scripts/elnox-desktop-admission.test.mjs` | test/fixture | `587a6bfae178c3c8da9e4bc3dc06321411267fd9` → `587a6bfae178c3c8da9e4bc3dc06321411267fd9` | Identical bytes and mode in staging |
| A | `apps/desktop/src/api/elnox-chat-connection.test.ts` | test/fixture | `9b04528c2f797e57f63219c0cd2c707100a1494b` → `9b04528c2f797e57f63219c0cd2c707100a1494b` | Identical bytes and mode in staging |
| A | `apps/desktop/src/api/elnox-chat-connection.ts` | source/config | `ec88b5d3d11b748d4af5fd9efbd0c2360ce6c8da` → `ec88b5d3d11b748d4af5fd9efbd0c2360ce6c8da` | Identical bytes and mode in staging |
| A | `apps/desktop/src/api/elnox-conversation.ts` | source/config | `ec4833501ef7b988fcf222facfc5a789b2b2c682` → `ec4833501ef7b988fcf222facfc5a789b2b2c682` | Identical bytes and mode in staging |
| A | `apps/desktop/src/app/chat/elnox-chat-root.tsx` | source/config | `c39492e1e4c32080b44729e59958ab6313b8432c` → `c39492e1e4c32080b44729e59958ab6313b8432c` | Identical bytes and mode in staging |
| A | `apps/desktop/src/app/chat/elnox-chat-workspace.tsx` | source/config | `a06bbf21a4061e0be37f0228c893cc0f87821552` → `a06bbf21a4061e0be37f0228c893cc0f87821552` | Identical bytes and mode in staging |
| M | `apps/desktop/src/components/assistant-ui/thread/message-reactions.tsx` | source/config | `a8a999fe3f014246241d69884f91e01dbfdfaae9` → `a8a999fe3f014246241d69884f91e01dbfdfaae9` | Identical bytes and mode in staging |
| M | `apps/desktop/src/components/boot-failure-overlay.test.tsx` | test/fixture | `d44943bc8373409b116d8d01e84809da3ae12993` → `d44943bc8373409b116d8d01e84809da3ae12993` | Identical bytes and mode in staging |
| M | `apps/desktop/src/components/chat/wing.tsx` | source/config | `cf211042918cd72ca870a0f8da9d10d89dd5d85b` → `cf211042918cd72ca870a0f8da9d10d89dd5d85b` | Identical bytes and mode in staging |
| M | `apps/desktop/src/components/onboarding/first-run/intro-copy.tsx` | source/config | `dfdba2cbf51499abd661e25d40de7c0ced9a2fa1` → `dfdba2cbf51499abd661e25d40de7c0ced9a2fa1` | Identical bytes and mode in staging |
| A | `apps/desktop/src/elnox-entry.test.tsx` | test/fixture | `79128b6257d97f89329b5ae69370a1e0daa1ea00` → `79128b6257d97f89329b5ae69370a1e0daa1ea00` | Identical bytes and mode in staging |
| M | `apps/desktop/src/entry.test.ts` | test/fixture | `edcde98fa80ca2d575e761f3a2e4018082b3274d` → `edcde98fa80ca2d575e761f3a2e4018082b3274d` | Identical bytes and mode in staging |
| M | `apps/desktop/src/entry.ts` | source/config | `ef746edef8e82a356e84e8b0e0674a6b9e5e009c` → `ef746edef8e82a356e84e8b0e0674a6b9e5e009c` | Identical bytes and mode in staging |
| M | `apps/desktop/src/global.d.ts` | source/config | `5c394ecaf8f0c6015984d72afc49ee68bc3f6c00` → `5c394ecaf8f0c6015984d72afc49ee68bc3f6c00` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ar_boot.ts` | source/config | `40702242aef250cd4e6c4652d59d0022f204cdc5` → `5f761d30afa34da3164c5a4e2e31398299f3e492` | Later staging revision. Original preserved by tag. |
| M | `apps/desktop/src/i18n/ar_chat.ts` | source/config | `881626c5f62fd992535a7c686b9477852a2fc918` → `881626c5f62fd992535a7c686b9477852a2fc918` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ar_command_center.ts` | source/config | `9dd3c0a7c476853780798ce23fd180dd13841197` → `9dd3c0a7c476853780798ce23fd180dd13841197` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ar_diagnostics.ts` | source/config | `f7e4e89a4fb1f52877cb9061af9a6de4e81956f6` → `f7e4e89a4fb1f52877cb9061af9a6de4e81956f6` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ar_first_run.ts` | source/config | `4803dea977650cbd0d6d61dc533ed9c641348e9e` → `4803dea977650cbd0d6d61dc533ed9c641348e9e` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ar_settings.ts` | source/config | `a6885d66f3da3da890ee9f9f876779fb6740b823` → `a6885d66f3da3da890ee9f9f876779fb6740b823` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/de.ts` | source/config | `4e683f251c7be21bfdc73fca4e7c95d6b955dde9` → `9236dc44100478aa1b5ce0871daaa222d61d383e` | Later staging revision. Original preserved by tag. |
| M | `apps/desktop/src/i18n/de_boot.ts` | source/config | `5d46fd7cf1ae6f8f619d20c34be355f061afef42` → `5d46fd7cf1ae6f8f619d20c34be355f061afef42` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/de_first_run.ts` | source/config | `a998b74b8c3c9733af2dbd4c0704122580b689a8` → `a998b74b8c3c9733af2dbd4c0704122580b689a8` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/de_notifications.ts` | source/config | `5453bb14741597a49eeb1b8b42e0f74312c12756` → `5453bb14741597a49eeb1b8b42e0f74312c12756` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/de_onboarding.ts` | source/config | `c31150daa4bafbded1dbf5fa341b30821bca0542` → `1fb6181df9a42ed65a0cbe10c56c05ff42bb7ad3` | Later staging revision. Original preserved by tag. |
| M | `apps/desktop/src/i18n/en.ts` | source/config | `1b2a5171af586244768f035732eff415171c2050` → `058d4928f114a080f3246ff1d33c86a601173656` | Later staging revision. Original preserved by tag. |
| M | `apps/desktop/src/i18n/en_boot.ts` | source/config | `f3e68fa8ef766d4ad1754e8f4e7518b30d040d90` → `f3e68fa8ef766d4ad1754e8f4e7518b30d040d90` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/en_error_codes.ts` | source/config | `076a40e975be347bcf7cc5a9fd2b79021e2c29bb` → `076a40e975be347bcf7cc5a9fd2b79021e2c29bb` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/en_first_run.ts` | source/config | `32f06f1aeea264283b9d776a3b878227619ea947` → `32f06f1aeea264283b9d776a3b878227619ea947` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/en_gateway_host.ts` | source/config | `ec0f9f29da38007771a4f9659215bd6d32923721` → `ec0f9f29da38007771a4f9659215bd6d32923721` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/en_notifications.ts` | source/config | `7811718da7501900d24b638e0af8d219c74164e6` → `7811718da7501900d24b638e0af8d219c74164e6` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/en_onboarding.ts` | source/config | `c7152b0be95119c555a109883071cbac2ca509e2` → `48b15fb3033bb4d95247310413c477eb28dab88d` | Later staging revision. Original preserved by tag. |
| M | `apps/desktop/src/i18n/es.ts` | source/config | `283022b51f08a1a54c8cf6ab98de2799a320fef0` → `e2538d596fc2900c1a691f34eb095de366b3a617` | Later staging revision. Original preserved by tag. |
| M | `apps/desktop/src/i18n/es_boot.ts` | source/config | `0ca0e8db10a7dc3092344702269408080f67267c` → `0ca0e8db10a7dc3092344702269408080f67267c` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/es_first_run.ts` | source/config | `f032287bf094657f283e3ebcdd31a6fff7ee1593` → `f032287bf094657f283e3ebcdd31a6fff7ee1593` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/es_gateway_host.ts` | source/config | `f4eec98dd610629654441d8903f4fe1bf453cee8` → `f4eec98dd610629654441d8903f4fe1bf453cee8` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/es_notifications.ts` | source/config | `6ba7823893f905d358bdc0bb2af519c9f2bd2a8b` → `6ba7823893f905d358bdc0bb2af519c9f2bd2a8b` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/es_onboarding.ts` | source/config | `72e72e8803cb267c4040b02e8c59778e5402f9a8` → `01ce72222a1ec7ece3964dc0481c5a2ab87bb416` | Later staging revision. Original preserved by tag. |
| M | `apps/desktop/src/i18n/fr.ts` | source/config | `006805a791c2c4a7233d8317e9d5165abef3b6aa` → `bf7e9a24a9ea59e9b7f1444b6619f7951b67b4ab` | Later staging revision. Original preserved by tag. |
| M | `apps/desktop/src/i18n/fr_boot.ts` | source/config | `a13b873685994b2e6366a994d344912b1be5af3a` → `a13b873685994b2e6366a994d344912b1be5af3a` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/fr_first_run.ts` | source/config | `eab4570d24cfc8712d223a9936658b06250f897a` → `eab4570d24cfc8712d223a9936658b06250f897a` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/fr_gateway_host.ts` | source/config | `3fbee4e792ea9a71598de22e36e945d493e3bc0c` → `3fbee4e792ea9a71598de22e36e945d493e3bc0c` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/fr_notifications.ts` | source/config | `658febf57d7db70a840f6943e970461c1081054e` → `658febf57d7db70a840f6943e970461c1081054e` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/fr_onboarding.ts` | source/config | `cee34cb713d134c36148a8f6307843ad53bb8b03` → `2e65cecb6ccac6087c608d513da565361d790bcd` | Later staging revision. Original preserved by tag. |
| M | `apps/desktop/src/i18n/ja.ts` | source/config | `554d830594e996e70a38766a63ab758e791960ae` → `e40d6c9f60df0beba30a4543c8191073bb312c5f` | Later staging revision. Original preserved by tag. |
| M | `apps/desktop/src/i18n/ja_boot.ts` | source/config | `77ff6a5fcf484bd23e93f8992b183bb3e4f7e508` → `77ff6a5fcf484bd23e93f8992b183bb3e4f7e508` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ja_first_run.ts` | source/config | `cf596a3c7fb35ac5f4fb453fc45c4f09f82888e8` → `cf596a3c7fb35ac5f4fb453fc45c4f09f82888e8` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ja_gateway_host.ts` | source/config | `9ba599aec0568ece1dab69cd166a3bd70d91f074` → `9ba599aec0568ece1dab69cd166a3bd70d91f074` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ja_notifications.ts` | source/config | `9531f8feb1c828998f4227e9bb508a9141dfa16a` → `9531f8feb1c828998f4227e9bb508a9141dfa16a` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ja_onboarding.ts` | source/config | `96d80f9bc01bf1f4c035e3f8cc165ff0e6add2c6` → `48b2466c671ee10b7f09d4324ba098685ff6aba6` | Later staging revision. Original preserved by tag. |
| M | `apps/desktop/src/i18n/ru.ts` | source/config | `38ef6062a5b670d8b9ed8d942ffe435602f54413` → `f763b0a26077dd5b10e63e787acafe5aeca6095a` | Later staging revision. Original preserved by tag. |
| M | `apps/desktop/src/i18n/ru_boot.ts` | source/config | `173595e5eb8a4e5ed36f4d8febd54630034cff25` → `173595e5eb8a4e5ed36f4d8febd54630034cff25` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ru_first_run.ts` | source/config | `0e9520ca160afb67057482baab7dd44faefef92d` → `0e9520ca160afb67057482baab7dd44faefef92d` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ru_gateway_host.ts` | source/config | `0a58bc30bfe7dcc184db139016278e732b0eac07` → `0a58bc30bfe7dcc184db139016278e732b0eac07` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ru_notifications.ts` | source/config | `bd998d4b0380f5b061af9040e01e421362c2de75` → `bd998d4b0380f5b061af9040e01e421362c2de75` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ru_onboarding.ts` | source/config | `f42f8a3a0f6c847313f74a4385c074442989f3ea` → `7f85eca66c051629078f11c0c643c58b9b609512` | Later staging revision. Original preserved by tag. |
| M | `apps/desktop/src/i18n/zh-hant_boot.ts` | source/config | `c709478b72971dc34e2de7f959b66f8cdfe3bcf7` → `fe0341de2e8bc05fd03cbef085cd943551f8bf85` | Later staging revision. Original preserved by tag. |
| M | `apps/desktop/src/i18n/zh-hant_chat.ts` | source/config | `871931c105c6f1f391bbe77f999cb096afdb52f3` → `2cbbb1a6e91ec50a10f88d943b0de19dd038957c` | Later staging revision. Original preserved by tag. |
| M | `apps/desktop/src/i18n/zh-hant_chrome.ts` | source/config | `fe8a932b534941c8c8a809360f150f66ad0093d4` → `fe8a932b534941c8c8a809360f150f66ad0093d4` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh-hant_diagnostics.ts` | source/config | `392cc8fbb86bfec5ccde50074a55fe1d2b61254e` → `392cc8fbb86bfec5ccde50074a55fe1d2b61254e` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh-hant_first_run.ts` | source/config | `a012b2cf622d2aaf693893ff7da98e2a41f4164b` → `a012b2cf622d2aaf693893ff7da98e2a41f4164b` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh-hant_settings.ts` | source/config | `a0462c5fec0c56480cceadd00ef3589ec6a25d7e` → `a0462c5fec0c56480cceadd00ef3589ec6a25d7e` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh.ts` | source/config | `33888fdae4c28865ee75fed494ba5ccfe649d6ba` → `e9d36172d970b4a9b87b1d7251fbe540cc3eda6b` | Later staging revision. Original preserved by tag. |
| M | `apps/desktop/src/i18n/zh_first_run.ts` | source/config | `d3b2f24eeee8ba16e0995c7b2442853dbe47ba69` → `d3b2f24eeee8ba16e0995c7b2442853dbe47ba69` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh_gateway_host.ts` | source/config | `411ce40bdbecabc88a945e9e2ca4404444f1607d` → `411ce40bdbecabc88a945e9e2ca4404444f1607d` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh_notifications.ts` | source/config | `d321b21d0039d0c4cdba03b477244b3828859ca1` → `d321b21d0039d0c4cdba03b477244b3828859ca1` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh_onboarding.ts` | source/config | `64b90ebfe73d3041bb9088a448ac996a7f394323` → `4479443e7b8b8c85cb337bc3ebf656dbbd50d775` | Later staging revision. Original preserved by tag. |
| M | `apps/desktop/src/lib/browser-notifications.ts` | source/config | `16742eaaafb23cd9dcb56a3ef28a5dcda77fb0f1` → `16742eaaafb23cd9dcb56a3ef28a5dcda77fb0f1` | Identical bytes and mode in staging |
| M | `apps/desktop/src/store/browser-tab-attention.test.ts` | test/fixture | `91a870ef579d9ba9349f9f6d7486fcb307a2cdf0` → `91a870ef579d9ba9349f9f6d7486fcb307a2cdf0` | Identical bytes and mode in staging |
| M | `apps/desktop/src/store/browser-tab-title.test.ts` | test/fixture | `701a35d60c17731e2a588ec6bf9b2d36bf25d275` → `701a35d60c17731e2a588ec6bf9b2d36bf25d275` | Identical bytes and mode in staging |
| M | `apps/desktop/src/store/browser-tab-title.ts` | source/config | `87dfd84a7765ade32d20a994e486d72b0ae6266b` → `87dfd84a7765ade32d20a994e486d72b0ae6266b` | Identical bytes and mode in staging |
| M | `docker/SOUL.md` | document/evidence | `191317bc5457fda759a5b37b0a32ba958e627d7d` → `191317bc5457fda759a5b37b0a32ba958e627d7d` | Identical bytes and mode in staging |
| A | `docs/getting-started.md` | document/evidence | `4bdb7f9d906b49ba25174a77ecd84231cd42f4a3` → `f27fc1a2b37610e3d618b7e348656d47eb1071a0` | Identical bytes and mode in engineering archive |
| M | `docs/internal/ARCHITECTURE.md` | document/evidence | `1bf3e839b2075ccb122443ae0551ea60336bfa10` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/AUDIT_INDEX.md` | document/evidence | `9cee922dd70163a6b5ad17e09726401a8e359f0c` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/BLOCKERS.md` | document/evidence | `fbbb068ef31f6baedb27c266d45d411cb0fdcd1e` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/BOOTSTRAP_OWNERSHIP.md` | document/evidence | `ef9dd0943c0c494318572f28e96e3ac183ab7d2f` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/COINSTALL_ARCHITECTURE.md` | document/evidence | `b137a41ef5ca6c40fa535e238eeabf811f120949` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/CONTINUATION.md` | document/evidence | `c589f88e56bd3483048c0eb980efa3a91d4ffef3` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/DECISIONS.md` | document/evidence | `9635d02b2f4171fd9f6f36bf9d41c3d71368d9a0` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/DISTRIBUTION.md` | document/evidence | `58e4fb9886e8ddf64dcf406125e03b7e16f77894` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/ENGINE.md` | document/evidence | `aae87d2c6313decbbac5cdbc198280ae557e018e` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/INTERFACES.md` | document/evidence | `c2d27df171129ad57f7a8b2615a3c1f03eb71b8b` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/NEXT_SESSION.md` | document/evidence | `6a976708c78b09a5ce13842489f5e5afdb29cec4` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/OWNER_ACTIONS.md` | document/evidence | `048012c62d76a79d631ee511155ed3bfa5a16788` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/PROJECT_STATE.md` | document/evidence | `f933c089647b18fd59d6c12ab855bd863772429d` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/REBRAND_PLAN.md` | document/evidence | `ea8ee9cd2e71def987d0da9a9f87034c38f3a9a2` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/REPOSITORY_ACCESS.md` | document/evidence | `c21b8708646ad8eb973a28ed0cd4132e5d0444b2` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/SESSION_LOG.md` | document/evidence | `8e654100c702e62d9b8e741ee788bf4ac99127fd` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/TEST_RESULTS.md` | document/evidence | `e245baf1de045247114ed053b63bcd296024a246` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/TOOL_BOUNDARIES.md` | document/evidence | `34fe073da238cd03f46df21024a39fe776ed801e` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/fixtures/owned_desktop_chat.mjs` | test/fixture | `7f864747aa8e990d29375990d80d762c72d1df47` → `7f864747aa8e990d29375990d80d762c72d1df47` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/packaged_bootstrap.py` | test/fixture | `ff95ba6a5db986e1442064c220a92bdc64eeb062` → `ff95ba6a5db986e1442064c220a92bdc64eeb062` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/runtime_verification.py` | test/fixture | `9b2cce3ad328676c546c82ccf9e69cc067c2702e` → `9b2cce3ad328676c546c82ccf9e69cc067c2702e` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/verify_desktop_chat.py` | test/fixture | `388b99053848bc37953f733be796fb629b84ff97` → `388b99053848bc37953f733be796fb629b84ff97` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/verify_desktop_window.py` | test/fixture | `f604cac2d26cf8cf23814b773528901db24818b1` → `639d947313d14b2e377b6ba728f1a0f6acf0647d` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/verify_macos_admission.py` | test/fixture | `0d03270a7e711a72dc0c6f4e29ed9b2ad60b6f21` → `3eec4a9ca952cf4739eea8ac558fd6eaae8c9427` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/verify_windows_admission.py` | test/fixture | `6f13a45cfb3f4cc729d3d7ac18b478b49be8af58` → `140b752da021c1b568d70f6d8e7f1a35426c89a2` | Later staging revision. Original preserved by tag. |
| A | `elnox_agents.py` | source/config | `747cd98dc9dccd6e6a13cd2eeaa28721e23f450b` → `747cd98dc9dccd6e6a13cd2eeaa28721e23f450b` | Identical bytes and mode in staging |
| A | `elnox_bootstrap.py` | source/config | `92c2911d57484115d3e11fb43f39d6c0fbd3912d` → `d95b8a97daeb5ae302d34fbf833e8ff79f674e4d` | Later staging revision. Original preserved by tag. |
| A | `elnox_gateway.py` | source/config | `d4baa50463a8b623111a098c84b3970333e16e99` → `d4baa50463a8b623111a098c84b3970333e16e99` | Identical bytes and mode in staging |
| A | `elnox_provision.py` | source/config | `6accfffba5e330f9a0e4ed96ca6c98daa8960ca3` → `6accfffba5e330f9a0e4ed96ca6c98daa8960ca3` | Identical bytes and mode in staging |
| A | `elnox_roster_migration.py` | source/config | `d96c10b3df66bc5fc919de4d8b8518a423861e8d` → `d96c10b3df66bc5fc919de4d8b8518a423861e8d` | Identical bytes and mode in staging |
| A | `elnox_session.py` | source/config | `cf44f96a2518ab245aa03e36112256abdb7b370c` → `cf44f96a2518ab245aa03e36112256abdb7b370c` | Identical bytes and mode in staging |
| A | `elnox_session_store.py` | source/config | `4fe503e16bafbb004c8784cdb231f4d1b71f491a` → `4fe503e16bafbb004c8784cdb231f4d1b71f491a` | Identical bytes and mode in staging |
| A | `elnox_windows_desktop.py` | source/config | `ec252f3626d8c6249642615d3e6012b050913956` → `ec252f3626d8c6249642615d3e6012b050913956` | Identical bytes and mode in staging |
| A | `elnox_windows_gateway.py` | source/config | `eac6a9ab7426188e5b77b3d8f92ff2d2a32a3a62` → `7ba8890662493dc3c0728945d3c7e7b7414118e9` | Later staging revision. Original preserved by tag. |
| A | `elnox_windows_store.py` | source/config | `031d30c9250881ee7d1f89e3eb5c4caba332477f` → `8c0d2c502f0a56ba91ff8a2b79c10bbee5836757` | Later staging revision. Original preserved by tag. |
| M | `gateway/run.py` | source/config | `0cb14e54325d6c385a98ee3eb3513289cec3700c` → `9ad5430c38e7d31a9296dc880c8dd207cd9f29a0` | Later staging revision. Original preserved by tag. |
| M | `gateway/run_runtime.py` | source/config | `61bc89dd99f70777fbb3b6d6e9ddef3c07cb5583` → `5819841aaaf7f6de843df98c11501ddad22a3475` | Later staging revision. Original preserved by tag. |
| M | `hermes_cli/_parser.py` | source/config | `f13fa2526111872279ea720dae0ca09c6a78422a` → `38fb050902c21d1b3965f892a57248b54eb6ae31` | Later staging revision. Original preserved by tag. |
| M | `hermes_cli/_startup_fast.py` | source/config | `63b32016c46facd1dd23fcc91e6a913bebe416d7` → `63b32016c46facd1dd23fcc91e6a913bebe416d7` | Identical bytes and mode in staging |
| M | `hermes_cli/banner.py` | source/config | `93331fb99afd830adcc359e143e3c40664aab450` → `93331fb99afd830adcc359e143e3c40664aab450` | Identical bytes and mode in staging |
| M | `hermes_cli/cli_render.py` | source/config | `41d24408aae6625663ea7afc159de70c892ee086` → `41d24408aae6625663ea7afc159de70c892ee086` | Identical bytes and mode in staging |
| M | `hermes_cli/cli_tui_mixin.py` | source/config | `66a097bb3e92c43899e47f7124e2389c485012c8` → `66a097bb3e92c43899e47f7124e2389c485012c8` | Identical bytes and mode in staging |
| M | `hermes_cli/commands.py` | source/config | `2e82984610e6c1ab6a19e8a3cb90ed93a013d03c` → `2e82984610e6c1ab6a19e8a3cb90ed93a013d03c` | Identical bytes and mode in staging |
| M | `hermes_cli/default_soul.py` | source/config | `a63536e256838b43b0ab9e6561821a4cfe85697b` → `a63536e256838b43b0ab9e6561821a4cfe85697b` | Identical bytes and mode in staging |
| M | `hermes_cli/gateway_chat_view.py` | source/config | `b8783e3e7e561906fb7d9f71ec9655cedb57ab20` → `b8783e3e7e561906fb7d9f71ec9655cedb57ab20` | Identical bytes and mode in staging |
| M | `hermes_cli/main.py` | source/config | `3144dc33e1099490928d8ebff9abb8725bcf8a01` → `456e46d610aa9fe7057255f8d037711fe57fc543` | Later staging revision. Original preserved by tag. |
| M | `hermes_cli/skin_engine.py` | source/config | `556c37c31d8568d2b24aa8a0400417b7823b0058` → `556c37c31d8568d2b24aa8a0400417b7823b0058` | Identical bytes and mode in staging |
| M | `hermes_cli/status.py` | source/config | `e29228b9bcb565778bda9945343d43aa122544ec` → `e29228b9bcb565778bda9945343d43aa122544ec` | Identical bytes and mode in staging |
| M | `locales/af.tui.yaml` | source/config | `0bbd82da9a7ffa449926614363d69c61473409d1` → `9e80485483b34ad3fb0b1bf91bd0319934c687d8` | Later staging revision. Original preserved by tag. |
| M | `locales/af.yaml` | source/config | `4669b4937efcad90c699ae694a56038e79b614f3` → `4669b4937efcad90c699ae694a56038e79b614f3` | Identical bytes and mode in staging |
| M | `locales/ar.tui.yaml` | source/config | `c80d6c8cd3015cdf6ed6081c2183fb52b5abaeb0` → `4f4e926a3753bd0485e3bfded2a9af073bbf3a65` | Later staging revision. Original preserved by tag. |
| M | `locales/ar.yaml` | source/config | `2ea40d2612eca9b0ff310f3ae4921593da2b49d3` → `2ea40d2612eca9b0ff310f3ae4921593da2b49d3` | Identical bytes and mode in staging |
| M | `locales/de.tui.yaml` | source/config | `8b389c856c46f8d63194d1e54bbd993740674ccd` → `d594e56d116f217c3829cb8f5544ebf5756d89aa` | Later staging revision. Original preserved by tag. |
| M | `locales/de.yaml` | source/config | `b4ed881beb3474d17ad533bd8e9cff6f06eb2400` → `b4ed881beb3474d17ad533bd8e9cff6f06eb2400` | Identical bytes and mode in staging |
| M | `locales/en.yaml` | source/config | `ec8e67781c52753e2703b091659398b9588125d8` → `ec8e67781c52753e2703b091659398b9588125d8` | Identical bytes and mode in staging |
| M | `locales/es.tui.yaml` | source/config | `7a7341c83e977a716d27639d77a8a1f335975552` → `9eaf4190bd962b8bda9ef2db3051c24645f78b11` | Later staging revision. Original preserved by tag. |
| M | `locales/es.yaml` | source/config | `3549a8026e3f2ed4aa2fc98298de7012fcc5ccbb` → `3549a8026e3f2ed4aa2fc98298de7012fcc5ccbb` | Identical bytes and mode in staging |
| M | `locales/fr.tui.yaml` | source/config | `bc46b879ee99081f637fc658154373ac00465714` → `d3bfc62b0475584594c46c8ee015c53d8463ddf2` | Later staging revision. Original preserved by tag. |
| M | `locales/fr.yaml` | source/config | `773885cd7acbfdd8b022b5044c13b15abee8dcf1` → `773885cd7acbfdd8b022b5044c13b15abee8dcf1` | Identical bytes and mode in staging |
| M | `locales/ga.tui.yaml` | source/config | `6e8f1dfdbd63c89c8a0ebb2f9b93492ae5838d92` → `4e4001836b1ec1a8e201046759c8b5badb26f1bc` | Later staging revision. Original preserved by tag. |
| M | `locales/ga.yaml` | source/config | `338709e0cffda1ae17b60ecb7d155fa21e0f531e` → `338709e0cffda1ae17b60ecb7d155fa21e0f531e` | Identical bytes and mode in staging |
| M | `locales/hu.tui.yaml` | source/config | `4891a7b2fcb81658b288f89d8df984b8b2731d77` → `e11dcb1531361c0a2528e5d068c7f9326adafda2` | Later staging revision. Original preserved by tag. |
| M | `locales/hu.yaml` | source/config | `6308513df05e855e594abdf0e093187ff0dc3d45` → `6308513df05e855e594abdf0e093187ff0dc3d45` | Identical bytes and mode in staging |
| M | `locales/it.tui.yaml` | source/config | `600d584a53283c499e86ad8587bdb063d7c8761a` → `47fd1ff19eb16bd451f583651188c036d216dec7` | Later staging revision. Original preserved by tag. |
| M | `locales/it.yaml` | source/config | `9ae71f999c0bc618a289a376ee01ff5eac290bd0` → `9ae71f999c0bc618a289a376ee01ff5eac290bd0` | Identical bytes and mode in staging |
| M | `locales/ja.tui.yaml` | source/config | `3ad413496fb73175cd6cc87871d548c70e1aae89` → `a704370375fd01895ee6c37d4569735cc239b0c1` | Later staging revision. Original preserved by tag. |
| M | `locales/ja.yaml` | source/config | `30e48926db6edcd01b13e32171ee59f9abab97be` → `30e48926db6edcd01b13e32171ee59f9abab97be` | Identical bytes and mode in staging |
| M | `locales/ko.tui.yaml` | source/config | `11d747839b4ce5cc01ceed7a4aeb180e1065a25a` → `2bbca903ca41378b12a620bd819df664886c42f9` | Later staging revision. Original preserved by tag. |
| M | `locales/ko.yaml` | source/config | `de6a4bbb9bac3cf43b8e747b2a2475b253dd06d0` → `de6a4bbb9bac3cf43b8e747b2a2475b253dd06d0` | Identical bytes and mode in staging |
| M | `locales/pt.tui.yaml` | source/config | `3f6bca941b4321e6159d272a5dd0ebe189b381b8` → `71b92929029c6efa4fda7fcff4d09250fe5628e1` | Later staging revision. Original preserved by tag. |
| M | `locales/pt.yaml` | source/config | `73958b14e2a55f36ddc4eacf4d75e99f622af5dd` → `73958b14e2a55f36ddc4eacf4d75e99f622af5dd` | Identical bytes and mode in staging |
| M | `locales/ru.tui.yaml` | source/config | `cca5cc5de779a7d5819367d015b3cc3af19c6f36` → `69db4f9fde27b81f06d073af304b7f29919847a8` | Later staging revision. Original preserved by tag. |
| M | `locales/ru.yaml` | source/config | `71e48a10f7616343a59b86e939a16f985db57cd6` → `71e48a10f7616343a59b86e939a16f985db57cd6` | Identical bytes and mode in staging |
| M | `locales/tr.tui.yaml` | source/config | `5c946e78ed2ce67858987fc3cc220791464f805b` → `d34e0e3f274be60a1bcdbb181903a1c9adb27054` | Later staging revision. Original preserved by tag. |
| M | `locales/tr.yaml` | source/config | `171cff0ed2612f52bef003b329669082089da293` → `171cff0ed2612f52bef003b329669082089da293` | Identical bytes and mode in staging |
| M | `locales/uk.tui.yaml` | source/config | `d00ef863161e012c92a0ebceaf30048945463ba5` → `a51fffaf2b6c718a89223aa4dd261161fed411c5` | Later staging revision. Original preserved by tag. |
| M | `locales/uk.yaml` | source/config | `ac12ed376eb552f6f8af70282b9ab4aa5dfff44d` → `ac12ed376eb552f6f8af70282b9ab4aa5dfff44d` | Identical bytes and mode in staging |
| M | `locales/zh-hant.tui.yaml` | source/config | `738ab5d49908fef55baf1a140222e4402993dcd4` → `934005e0ec0ebc58873193744395383bbd9ec12e` | Later staging revision. Original preserved by tag. |
| M | `locales/zh-hant.yaml` | source/config | `d6ac7f2e9dea8859cb9e2369dc0cbb4a878af1f3` → `d6ac7f2e9dea8859cb9e2369dc0cbb4a878af1f3` | Identical bytes and mode in staging |
| M | `locales/zh.tui.yaml` | source/config | `0aab6cd08a3fe00f4cd8f2a8fc37e4d01ff3d2be` → `df9d23183e002af105b7866036d4ee5c0016bbc3` | Later staging revision. Original preserved by tag. |
| M | `locales/zh.yaml` | source/config | `71c89165f477cf022ebce9e120746d5e17cd07c9` → `71c89165f477cf022ebce9e120746d5e17cd07c9` | Identical bytes and mode in staging |
| M | `persistence_assembly.py` | source/config | `7f9d93da1ca2dc6265c7a5ee7cccf6aa51323821` → `40efc84425a5f0fd04d52d10169998f400abcfbf` | Later staging revision. Original preserved by tag. |
| A | `product_ownership.py` | source/config | `c51e80d555f88743c051f89fe120c0853d788554` → `c51e80d555f88743c051f89fe120c0853d788554` | Identical bytes and mode in staging |
| A | `scripts/install-elnox` | source/config | `677a1cbf93e216e984794b7380de1d706c79be00` → `2412ba3d78cdb8db37d945b01fe8738d65a1d7b9` | Later staging revision. Original preserved by tag. |
| A | `scripts/install_elnox.py` | source/config | `c5729aea258bbde7bb7596810bda366ba113332d` → `c5729aea258bbde7bb7596810bda366ba113332d` | Identical bytes and mode in staging |
| A | `scripts/install_elnox_windows.py` | source/config | `1b6742ee9be0a70ad88fff4a0237c740bd4ee563` → `1b6742ee9be0a70ad88fff4a0237c740bd4ee563` | Identical bytes and mode in staging |
| A | `starter-profiles/README.md` | document/evidence | `239f20bc5988762b811085b71a697315dadb42cc` → `239f20bc5988762b811085b71a697315dadb42cc` | Identical bytes and mode in staging |
| A | `starter-profiles/axiom/SOUL.md` | document/evidence | `f7cf69b5043eda5d03f695e9301d484f6ca8af82` → `f7cf69b5043eda5d03f695e9301d484f6ca8af82` | Identical bytes and mode in staging |
| A | `starter-profiles/axiom/config.yaml` | source/config | `c4b59f249e7fcd7441f626674aa78bc98d768df2` → `c4b59f249e7fcd7441f626674aa78bc98d768df2` | Identical bytes and mode in staging |
| A | `starter-profiles/axiom/distribution.yaml` | source/config | `3109c78971910ff58a16d42d481baf345327660a` → `3109c78971910ff58a16d42d481baf345327660a` | Identical bytes and mode in staging |
| A | `starter-profiles/forge/SOUL.md` | document/evidence | `8c12235f7263ec30283c83200ca6df6f58f4bc21` → `8c12235f7263ec30283c83200ca6df6f58f4bc21` | Identical bytes and mode in staging |
| A | `starter-profiles/forge/config.yaml` | source/config | `c4b59f249e7fcd7441f626674aa78bc98d768df2` → `c4b59f249e7fcd7441f626674aa78bc98d768df2` | Identical bytes and mode in staging |
| A | `starter-profiles/forge/distribution.yaml` | source/config | `d622f80a3f4cb91ec9c9a2dbf0dcf874cd265773` → `d622f80a3f4cb91ec9c9a2dbf0dcf874cd265773` | Identical bytes and mode in staging |
| A | `starter-profiles/review/SOUL.md` | document/evidence | `72bcd6bfdd8eaa5ebe0690ea5db9f64002f02f7d` → `72bcd6bfdd8eaa5ebe0690ea5db9f64002f02f7d` | Identical bytes and mode in staging |
| A | `starter-profiles/review/config.yaml` | source/config | `c4b59f249e7fcd7441f626674aa78bc98d768df2` → `c4b59f249e7fcd7441f626674aa78bc98d768df2` | Identical bytes and mode in staging |
| A | `starter-profiles/review/distribution.yaml` | source/config | `ac7c7c8078f946cb494db46d9fc34d8faf88f88a` → `ac7c7c8078f946cb494db46d9fc34d8faf88f88a` | Identical bytes and mode in staging |
| A | `starter-profiles/scout/SOUL.md` | document/evidence | `4aa7822a0c892175916b71f7955b13b2545b31fc` → `4aa7822a0c892175916b71f7955b13b2545b31fc` | Identical bytes and mode in staging |
| A | `starter-profiles/scout/config.yaml` | source/config | `80344029a10613e426a4df91dfbc4f274ba6a6e0` → `80344029a10613e426a4df91dfbc4f274ba6a6e0` | Identical bytes and mode in staging |
| A | `starter-profiles/scout/distribution.yaml` | source/config | `d29071b3b8d0c577078201325d34c39436882a09` → `d29071b3b8d0c577078201325d34c39436882a09` | Identical bytes and mode in staging |
| A | `starter-profiles/vector/SOUL.md` | document/evidence | `5d6c7dbfb9008bfdf36f064a8f73d41a3b935c20` → `5d6c7dbfb9008bfdf36f064a8f73d41a3b935c20` | Identical bytes and mode in staging |
| A | `starter-profiles/vector/config.yaml` | source/config | `c4b59f249e7fcd7441f626674aa78bc98d768df2` → `c4b59f249e7fcd7441f626674aa78bc98d768df2` | Identical bytes and mode in staging |
| A | `starter-profiles/vector/distribution.yaml` | source/config | `d51f684103524166c04356c5c3e3d7ce81cb6af6` → `d51f684103524166c04356c5c3e3d7ce81cb6af6` | Identical bytes and mode in staging |
| M | `tests/acp_adapter/test_runtime_identity.py` | test/fixture | `1bb6499b4581bdc573cc734616a01b020dcd810b` → `1bb6499b4581bdc573cc734616a01b020dcd810b` | Identical bytes and mode in staging |
| M | `tests/agent/test_prompt_builder.py` | test/fixture | `f4d182b05e4c5475a4f1acdca1368cf1c9f249bc` → `f4d182b05e4c5475a4f1acdca1368cf1c9f249bc` | Identical bytes and mode in staging |
| M | `tests/agent/test_soul_md_profile_isolation.py` | test/fixture | `a77e7237ec7a7f67f62b8cfae91600376fa24504` → `a77e7237ec7a7f67f62b8cfae91600376fa24504` | Identical bytes and mode in staging |
| M | `tests/e2e/core/dashboard/test_dashboard_pty.py` | test/fixture | `ae345ee2555a79d0ddf706765bd8351a6cd5b387` → `ae345ee2555a79d0ddf706765bd8351a6cd5b387` | Identical bytes and mode in staging |
| M | `tests/e2e/core/tui_pty/_helpers.py` | test/fixture | `5e82e898297107666fbeaf25dc27acddbf7f205a` → `5e82e898297107666fbeaf25dc27acddbf7f205a` | Identical bytes and mode in staging |
| M | `tests/e2e/core/tui_pty/test_resume_compress.py` | test/fixture | `b546a7662a189057ebf14009f2a47baebfd1a070` → `b546a7662a189057ebf14009f2a47baebfd1a070` | Identical bytes and mode in staging |
| M | `tests/e2e/core/windows/test_boot_lifecycle.py` | test/fixture | `f865271d04f60b90f3f21cace3336b4ab8c7f6c4` → `f865271d04f60b90f3f21cace3336b4ab8c7f6c4` | Identical bytes and mode in staging |
| M | `tests/e2e/core/windows_update/test_fresh_install_update.py` | test/fixture | `d362f7eea3cf9bdaaf6cc09c8b5ab23af72cd122` → `d362f7eea3cf9bdaaf6cc09c8b5ab23af72cd122` | Identical bytes and mode in staging |
| M | `tests/e2e/core/windows_update/test_paths_and_acls.py` | test/fixture | `abaf2dfda0c2f35706df6a33e192016f1b192926` → `abaf2dfda0c2f35706df6a33e192016f1b192926` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/cli-code.claude.txt` | test/fixture | `66d471e76d8c05179a38bf6093411fcdac9c8a0c` → `5eb62139ce8402b8d363a45c79773d1746afddff` | Later staging revision. Original preserved by tag. |
| M | `tests/fixtures/prompt_surface/prompts/cli.claude.txt` | test/fixture | `e5f2abd455c9eb688c35e0717129e1adb5aa1986` → `d402c51c049bd0da9a263a260d2beae5629a4d0b` | Later staging revision. Original preserved by tag. |
| M | `tests/fixtures/prompt_surface/prompts/cli.gemini.txt` | test/fixture | `89151ea7013b6ae2f2defd5a8000d22c08d8243c` → `bf3ea81dbf33a167e890c2e00422156bca8b1306` | Later staging revision. Original preserved by tag. |
| M | `tests/fixtures/prompt_surface/prompts/cli.gpt.txt` | test/fixture | `85f93188a5d4bcb85fc9c809c460674a1ade3ce4` → `bd5860d460f762cb62f519a9d5774d70384fa262` | Later staging revision. Original preserved by tag. |
| M | `tests/fixtures/prompt_surface/prompts/cli.hermes.txt` | test/fixture | `12c1e82ddcafc946ce85c2881e2fcf52550d6623` → `93b804288985094ec398bbabf1a7ddecee3999ed` | Later staging revision. Original preserved by tag. |
| M | `tests/fixtures/prompt_surface/prompts/cron.claude.txt` | test/fixture | `743eec9e0d06f9a0424dd7199a9d48a6021f8ab1` → `743eec9e0d06f9a0424dd7199a9d48a6021f8ab1` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/desktop.claude.txt` | test/fixture | `210c5eb9abe44b3b758d1be4e4677193aaac4343` → `9ff31eb3dff1de732304dcd59aa12476a7f2ae62` | Later staging revision. Original preserved by tag. |
| M | `tests/fixtures/prompt_surface/prompts/discord.claude.txt` | test/fixture | `44e057a0dc8d88ea4908b74c985c3f55a17c7e04` → `4aeaba20b475392592a2e9308049c7f0267aaabc` | Later staging revision. Original preserved by tag. |
| M | `tests/fixtures/prompt_surface/prompts/telegram.claude.txt` | test/fixture | `aa5c1b959b91fd17adbaa71ba92293ea00c47cf1` → `48c7448c01a495624346793727aa092aa141eef7` | Later staging revision. Original preserved by tag. |
| M | `tests/fixtures/prompt_surface/surfaces.json` | test/fixture | `5280362aa2261df700b4f252b3b4ebf7ddc6dde7` → `b79d2f483fa61927f24f13091091b7c119ac1c45` | Later staging revision. Original preserved by tag. |
| M | `tests/hermes_cli/test_chat_launch.py` | test/fixture | `95de8c30ccf0530ab2508ab5511766fae399b41e` → `95de8c30ccf0530ab2508ab5511766fae399b41e` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_config.py` | test/fixture | `7798a264fa121d7c0c148c1d66bc1828e86055f0` → `7798a264fa121d7c0c148c1d66bc1828e86055f0` | Identical bytes and mode in staging |
| A | `tests/hermes_cli/test_elnox_starter_profiles.py` | test/fixture | `0f9a04f80f163841c089ba242d0c763b381594f6` → `0f9a04f80f163841c089ba242d0c763b381594f6` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_gateway_chat_commands_live.py` | test/fixture | `e234a39791775e4ae6045a36ca4c1a4477f383df` → `e234a39791775e4ae6045a36ca4c1a4477f383df` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_gateway_chat_native.py` | test/fixture | `b26058feed6c9e30b46f5ae8def486148af4d415` → `b26058feed6c9e30b46f5ae8def486148af4d415` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_gateway_chat_unknown.py` | test/fixture | `e5d182b0ce7c5ff978af8790fe666fac67622f79` → `e5d182b0ce7c5ff978af8790fe666fac67622f79` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_skin_engine.py` | test/fixture | `bff4044c45c1d7601b5f41e02702df72da5990cd` → `bff4044c45c1d7601b5f41e02702df72da5990cd` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_startup_fast_guards.py` | test/fixture | `8285079199b217de78b7e47a68523ef779a1211b` → `8285079199b217de78b7e47a68523ef779a1211b` | Identical bytes and mode in staging |
| A | `tests/scripts/install/test_elnox_roster_migration.py` | test/fixture | `f4aa82bacb91aafb2c033e550dbaabb8bd9ff7b3` → `f4aa82bacb91aafb2c033e550dbaabb8bd9ff7b3` | Identical bytes and mode in staging |
| A | `tests/scripts/install/test_install_elnox.py` | test/fixture | `2ab3f7bb76fa696f9686c2dd42518275b0d3842c` → `2ab3f7bb76fa696f9686c2dd42518275b0d3842c` | Identical bytes and mode in staging |
| A | `tests/test_elnox_agents.py` | test/fixture | `409e2cb5f7fa0feb3cd0f4256a772203c18dd07f` → `409e2cb5f7fa0feb3cd0f4256a772203c18dd07f` | Identical bytes and mode in staging |
| A | `tests/test_elnox_bootstrap.py` | test/fixture | `eaf9a1e6b947549e9880c33f019448f82ade6453` → `eaf9a1e6b947549e9880c33f019448f82ade6453` | Identical bytes and mode in staging |
| A | `tests/test_elnox_bootstrap_platform.py` | test/fixture | `e82f74ca80e68796ca0b17c7420be98a333d11dd` → `e82f74ca80e68796ca0b17c7420be98a333d11dd` | Identical bytes and mode in staging |
| A | `tests/test_elnox_desktop_admission.py` | test/fixture | `6b17439c75d3495233f0103e78f7eb940c2d86c2` → `6b17439c75d3495233f0103e78f7eb940c2d86c2` | Identical bytes and mode in staging |
| A | `tests/test_elnox_launch_probe.py` | test/fixture | `7e618ab25b514125c974e777ba3a4d1a136b8351` → `7e618ab25b514125c974e777ba3a4d1a136b8351` | Identical bytes and mode in staging |
| A | `tests/test_elnox_linux_session.py` | test/fixture | `cf1daf8cf67ac4277718a696919bccc98f71862a` → `cf1daf8cf67ac4277718a696919bccc98f71862a` | Identical bytes and mode in staging |
| A | `tests/test_elnox_owned_gateway.py` | test/fixture | `0607b7e3baf64792d32b8a11d0b07fa18c024c4b` → `0607b7e3baf64792d32b8a11d0b07fa18c024c4b` | Identical bytes and mode in staging |
| A | `tests/test_elnox_product_commands.py` | test/fixture | `ccae8d5bdd9aa0c8128e32c687a1837f7cd2ad09` → `ccae8d5bdd9aa0c8128e32c687a1837f7cd2ad09` | Identical bytes and mode in staging |
| A | `tests/test_elnox_provision.py` | test/fixture | `3caf3b45d0c80f433edc58207ae5c79ff44c8cbf` → `3caf3b45d0c80f433edc58207ae5c79ff44c8cbf` | Identical bytes and mode in staging |
| A | `tests/test_elnox_retained_runtime.py` | test/fixture | `d4445003f7d058b3830a7f2a4a8059524bd2a053` → `d4445003f7d058b3830a7f2a4a8059524bd2a053` | Identical bytes and mode in staging |
| A | `tests/test_elnox_runtime_verification.py` | test/fixture | `82aa1cb6ffd7f6fc50f49b65f65c815e17c3fb6a` → `82aa1cb6ffd7f6fc50f49b65f65c815e17c3fb6a` | Identical bytes and mode in staging |
| A | `tests/test_elnox_session_store.py` | test/fixture | `b7ab908d902c5a9032f3aa2c8eec583a6e46aa7c` → `b7ab908d902c5a9032f3aa2c8eec583a6e46aa7c` | Identical bytes and mode in staging |
| A | `tests/test_product_ownership.py` | test/fixture | `a311900b6717826a82faa0fc43ce37986677f50e` → `a311900b6717826a82faa0fc43ce37986677f50e` | Identical bytes and mode in staging |
| M | `tests/tui_gateway/test_onboarding_session.py` | test/fixture | `a91d47c1f7db2aa84fdbf4719ed99205c49d2c17` → `a91d47c1f7db2aa84fdbf4719ed99205c49d2c17` | Identical bytes and mode in staging |
| M | `ui-tui/README.md` | document/evidence | `c1c4eb4a21722cec6d41c31664a9e2e1d7965b2e` → `c1c4eb4a21722cec6d41c31664a9e2e1d7965b2e` | Identical bytes and mode in staging |
| M | `ui-tui/src/__tests__/brandingCanonicalSnapshot.test.ts` | test/fixture | `b695d04d6eb9f4a966c120ca86729c881de8e10a` → `b695d04d6eb9f4a966c120ca86729c881de8e10a` | Identical bytes and mode in staging |
| M | `ui-tui/src/__tests__/canonicalSlashCommands.test.ts` | test/fixture | `1aade5ee3df7d54022590ef0547a51c95efc9fd3` → `1aade5ee3df7d54022590ef0547a51c95efc9fd3` | Identical bytes and mode in staging |
| M | `ui-tui/src/__tests__/chatBitsCatalog.test.ts` | test/fixture | `f28196367d20f95352d6e9f8badd640d4d47b17c` → `f28196367d20f95352d6e9f8badd640d4d47b17c` | Identical bytes and mode in staging |
| M | `ui-tui/src/__tests__/connectorAccounts.test.ts` | test/fixture | `b3fa5afe5fd9afe051a01f677c90f6ff602d4453` → `b3fa5afe5fd9afe051a01f677c90f6ff602d4453` | Identical bytes and mode in staging |
| A | `ui-tui/src/__tests__/ownedGatewayBootstrap.test.ts` | test/fixture | `e5ef21bb67c358a513d381cee44d2d3e7a003d89` → `e5ef21bb67c358a513d381cee44d2d3e7a003d89` | Identical bytes and mode in staging |
| M | `ui-tui/src/app/slash/commands/core.ts` | source/config | `e2fd3387beff1e0845689cc37d6933be57166c7f` → `e2fd3387beff1e0845689cc37d6933be57166c7f` | Identical bytes and mode in staging |
| M | `ui-tui/src/app/slash/commands/wake.ts` | source/config | `3217b5248c6f57f169b0ba98acadaaf78963fa8f` → `3217b5248c6f57f169b0ba98acadaaf78963fa8f` | Identical bytes and mode in staging |
| M | `ui-tui/src/app/useMainApp.ts` | source/config | `365203eefbc72970f3eca99e4e3da8119fb59a4d` → `365203eefbc72970f3eca99e4e3da8119fb59a4d` | Identical bytes and mode in staging |
| M | `ui-tui/src/banner.ts` | source/config | `d352d58017c27b36f8718dfb2e5ef391cce40650` → `d352d58017c27b36f8718dfb2e5ef391cce40650` | Identical bytes and mode in staging |
| M | `ui-tui/src/components/appChrome.tsx` | source/config | `17c0e73d4e3354c46f018911fc01c782d8eee479` → `17c0e73d4e3354c46f018911fc01c782d8eee479` | Identical bytes and mode in staging |
| M | `ui-tui/src/components/branding.tsx` | source/config | `668e58595e126c8a79009c66ddc9ce73e367e983` → `668e58595e126c8a79009c66ddc9ce73e367e983` | Identical bytes and mode in staging |
| M | `ui-tui/src/gatewayClient.ts` | source/config | `a984ba604e9358dce603f3d30b418fc678629f18` → `a984ba604e9358dce603f3d30b418fc678629f18` | Identical bytes and mode in staging |
| M | `ui-tui/src/i18n/en/billing.ts` | source/config | `c6d248b4ed754fbf9b17a6a1a65675538de4af83` → `c6d248b4ed754fbf9b17a6a1a65675538de4af83` | Identical bytes and mode in staging |
| M | `ui-tui/src/i18n/en/chatBits.ts` | source/config | `ba47fdabf72acf1b256b8607cf5451b4a9532355` → `ba47fdabf72acf1b256b8607cf5451b4a9532355` | Identical bytes and mode in staging |
| M | `ui-tui/src/i18n/en/chrome.ts` | source/config | `eb88403600a13ec8d73333825e48afe1d401e96b` → `eb88403600a13ec8d73333825e48afe1d401e96b` | Identical bytes and mode in staging |
| M | `ui-tui/src/i18n/en/connection.ts` | source/config | `358107bb10a59ef1af0f5b7c218b2e7a24d5eb9e` → `358107bb10a59ef1af0f5b7c218b2e7a24d5eb9e` | Identical bytes and mode in staging |
| M | `ui-tui/src/i18n/en/connectors.ts` | source/config | `05da1c0a47cdb969d502180bd3838dd5a994bb0e` → `05da1c0a47cdb969d502180bd3838dd5a994bb0e` | Identical bytes and mode in staging |
| M | `ui-tui/src/i18n/en/content.ts` | source/config | `876f88c5660af8ecc7b59fe090ed8fa18f3a1a95` → `876f88c5660af8ecc7b59fe090ed8fa18f3a1a95` | Identical bytes and mode in staging |
| M | `ui-tui/src/i18n/en/libText.ts` | source/config | `18c855dd6d35226fb1e0b40e3c3e341a165ca0b4` → `18c855dd6d35226fb1e0b40e3c3e341a165ca0b4` | Identical bytes and mode in staging |
| M | `ui-tui/src/i18n/en/overlays.ts` | source/config | `4de91ba7c87f30e58b7caa3e182927747bea06bb` → `4de91ba7c87f30e58b7caa3e182927747bea06bb` | Identical bytes and mode in staging |
| M | `ui-tui/src/i18n/en/session.ts` | source/config | `952be3e2ea968a27a3b48520408c1447c9fa3db2` → `952be3e2ea968a27a3b48520408c1447c9fa3db2` | Identical bytes and mode in staging |
| M | `ui-tui/src/i18n/en/slashCmd/core.ts` | source/config | `ee6172596cbbed8fec3f087e95c5496d98074dd1` → `ee6172596cbbed8fec3f087e95c5496d98074dd1` | Identical bytes and mode in staging |
| M | `ui-tui/src/i18n/en/userMessages.ts` | source/config | `6a85ea374fd3f0135ebbf697a7c30ec8b904d16c` → `03b848b52bbd2fb9558efc576f3e53886bc8d756` | Later staging revision. Original preserved by tag. |
| M | `ui-tui/src/localGatewayBootstrap.ts` | source/config | `77ea811e88c83956f616125ea9de987a56a4c489` → `77ea811e88c83956f616125ea9de987a56a4c489` | Identical bytes and mode in staging |
| M | `ui-tui/src/theme.ts` | source/config | `9ca6a0b62faf01bb5465f09e83f8d7af2a2050d5` → `9ca6a0b62faf01bb5465f09e83f8d7af2a2050d5` | Identical bytes and mode in staging |
| M | `web/index.html` | source/config | `80cb5e80db808a309e1295eab34e74c7890684eb` → `80cb5e80db808a309e1295eab34e74c7890684eb` | Identical bytes and mode in staging |
| M | `web/src/App.tsx` | source/config | `eb3ffa9b1abd2b201d2542f94021d253875ffda5` → `eb3ffa9b1abd2b201d2542f94021d253875ffda5` | Identical bytes and mode in staging |
| M | `web/src/i18n/af.ts` | source/config | `daa089554aad3a39ddb8db60d0e23c515c1d558a` → `b3dfdb15c2eebab57266c8b8ebf42fc1a1cde95c` | Later staging revision. Original preserved by tag. |
| M | `web/src/i18n/ar.ts` | source/config | `06cc8caf6f1944f3ad816a1a41513084c0b08ce6` → `5423a5218399d1c498ec149bb0cba5e488977d80` | Later staging revision. Original preserved by tag. |
| M | `web/src/i18n/de.ts` | source/config | `39931ce621a85845c2904ce1a9dee8f48795169c` → `d659def521c2cef87c44f3d2ade7274247ded255` | Later staging revision. Original preserved by tag. |
| M | `web/src/i18n/en.ts` | source/config | `ff67b50ecfa12c2b1f5f7807e28290b6a8c3512f` → `29a09b8d316f4963aed753017bea560f6e0e2445` | Later staging revision. Original preserved by tag. |
| M | `web/src/i18n/es.ts` | source/config | `0bc996c93f234214f3c2f8e63d7ae4aea77939c0` → `f826ee146ccfd693cdc67ac5b6a01dcb8a0021ee` | Later staging revision. Original preserved by tag. |
| M | `web/src/i18n/fr.ts` | source/config | `d48e0c64bb6143b2461db0dd54e49143648fcb74` → `497f293819d814af9cc96795252d1b7c38406c3c` | Later staging revision. Original preserved by tag. |
| M | `web/src/i18n/ga.ts` | source/config | `4a1d00dab0989d91b56805284db831fa94f39dbc` → `5d4f2806cbb5df3656d519321b5653a47b45b4dd` | Later staging revision. Original preserved by tag. |
| M | `web/src/i18n/hu.ts` | source/config | `1422edb8b6f442c6d7769a4aa466c4d87d4cacb7` → `369c9307937946f6adb4e763a47118779672fcdb` | Later staging revision. Original preserved by tag. |
| M | `web/src/i18n/it.ts` | source/config | `ec666033a7e4d631ed38e8fa48676ec1d901122a` → `0c302613c652d3a25d8568250e67808b814588ee` | Later staging revision. Original preserved by tag. |
| M | `web/src/i18n/ja.ts` | source/config | `28d997d8c022119abb631acd16082615822a61b8` → `04b97b9c45a52b49c8ed43c25dc90959150d44d6` | Later staging revision. Original preserved by tag. |
| M | `web/src/i18n/ko.ts` | source/config | `07a36cf28032d901e7aba4e662e876a561bbf675` → `526854836684f6314e2ac55e2998ddd9b907dbf7` | Later staging revision. Original preserved by tag. |
| M | `web/src/i18n/pt.ts` | source/config | `0a77cd1dbc3474b589bcce782528524e8eff24cb` → `58e02272a098e6d399c8ccf49c4c94eb78eec0bf` | Later staging revision. Original preserved by tag. |
| M | `web/src/i18n/ru.ts` | source/config | `5c780ae7c11ea784a0af0c53e4674dcfe8b4a56e` → `5a988b5b6d2380e8554d19df4b1ad246daa46fb7` | Later staging revision. Original preserved by tag. |
| M | `web/src/i18n/tr.ts` | source/config | `00c1fd0770568cba9c522e90b937717cb701f650` → `d6c7a9144f57c86829f0aeef7c45903223f5dc50` | Later staging revision. Original preserved by tag. |
| M | `web/src/i18n/uk.ts` | source/config | `05c79b9bf1280f320e4a34ed217ea7169186b200` → `a4c65588b5ae9dec63f5b1040ccdf63062127040` | Later staging revision. Original preserved by tag. |
| M | `web/src/i18n/zh-hant.ts` | source/config | `82a9e1dc6bac1b8992a6356c95d567fafc80cb40` → `e8782a4c7b46c4a806e9ae301794f49e3b4b3f66` | Later staging revision. Original preserved by tag. |
| M | `web/src/i18n/zh.ts` | source/config | `f98afe94468772dcdc87100500b267e9028277f3` → `ec553ef8f81b301fdf7886bf4cd2db94781b487f` | Later staging revision. Original preserved by tag. |

</details>

### `engineering/rebrand-distribution`

- Annotated tag `archive/2026-12-08/engineering/rebrand-distribution` at tag object `0ec00c9cafdf356974e6061a4411c32d1a8379af` targets `9b72e31f1d5a49bfc871273a465f52ae1f8d756e`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `1527b04536eaa252f440ee302a81bc7f6ce59211` and `09b5b83ee9bf16a2a5ad838a21d0ab875906eed2`.
- Branch-local path inventory starts at `09b5b83ee9bf16a2a5ad838a21d0ab875906eed2`. It contains 53 changed paths.
- Original commits retained by tag. Review descendants and staging workflow scope changes below.

| Original exclusive commit | Consolidation replay | Subject |
| --- | --- | --- |
| `0b440de7970e3cebb28bdb7c8c15bb7a48af0874` | `fc64c8e9c51fca356dc843a7ba058a5e2383ded3` | Verify compiled Desktop components separately from application approval |
| `d0831334e27bc1e62a82db960fc8587e9a7ff2ac` | `647e65319b4b4e509fbd2c2b47bfed13a7289585` | Record first-release Desktop build and packaging blockers |
| `9857bb62d353de5d91e3a62d247fa874a754fadd` | `747dd1a6682ffec0663184f767a6b06fd87a4235` | Verify Desktop asset provenance and portable build evidence |
| `3d3081d2b357dbc4ad6013194354ce1f239fbeab` | `6461b91a31b68058bd1e0dc69fe62c807b98eb10` | Record compiled icon provenance and packaging verification |
| `c000f5f767f3750654d3ba51666bdfaaea97ae25` | `f39cecb1bdaf007db41ff724438f7de809728f2b` | Verify Desktop stylesheet attribution and map artwork clearance |
| `86a99edc10838c40e6c2ff77aab2593002029b83` | `a40924e52b70d2e48f779197b806cd314e645af1` | Record the distribution integration rehearsal and release gates |
| `b170b008e454fd1a949ec3acd95b21938eb6efca` | `c07b0e7bb163ac67e76009b551690d1596feb925` | Refresh distribution rehearsal against the current integration base |
| `e81f6649831048a2a5f612348c1b2449a063075c` | `f61951179b32b430f3fe4e79691a2566895d091f` | Stage reviewed plugin engine compatibility for elnox |
| `3752686b53bd1381d3fda284068aec30623c9dc0` | `18796612c3f21b8bd9a3879423d4a727149e87a5` | Build and verify the elnox Python application payload |
| `aa01f9ed594d997ab25e83feb15c96cb4e08780e` | `17414d27ebe9e2b5c6e9308861aff00e7c040f39` | Package the pinned Windows x64 Python engine runtime |
| `6630698d96805365916cafb35e9641b5e316369d` | `8435400b8d62dad7da79bdca4927c14dac3ef126` | Run Windows engine qualification as a standard user |
| `ff5c65cac4318c309a7befc4784ab13f8fce3419` | `52caa49d72f5bc8f19d13db9ce0c50fc03bf21ad` | Bind Windows startup to the staged standard library |
| `94be05a3ebaa6ba3e74a81d12436d7065cbe49cd` | `da0cd06b898696cbb2d6e8445a07271ca3d4f614` | Verify Windows wheel identities from installed metadata |
| `777bda0c42264a01eff76e57728c4cb9c577bf01` | `290f1a194caba2e1576a1263016f1440ac69230d` | Identify the signed Windows Defender loader module |
| `bc5f4e8f0279965ad2f8c109792439b2e99f58aa` | `ecaa7dc7d9d7983ad8514ac62beb24c2c939a267` | Bind the test plugin import to its reviewed profile fixture |
| `64d474405c9c39d8781e7d8f9dde31a30a88a56b` | `edbf4aec639d906045b7ec3fa49846559fcbc3ce` | Protect the Windows qualification native module inventory |
| `99cd057ab6f28c789677283ef841283581a2a0da` | `9d10e631f82b254498b1e246956dbd0db759e73e` | Grant the Windows qualification user read access to private staged inputs |
| `3993d8ed4128b9937ca2583b74e15f41d101535c` | `9bbf58366083e3174f91f34ed4b7fda725cd9355` | Keep the Windows loader allowance inside system library paths |
| `161ff6c27d1c831792ea7b8354144f8b5e56e33e` | `0de416c2f1dfa82bba930def6fe112780cbd1160` | Document the qualified Windows x64 engine and integration contract |
| `9ddc8904296ec6745beaf7b20f464b43dd6b283c` | `4277271321f79cb4249e20346b982062d0fc7c96` | Qualify pinned macOS engine inputs and native execution |
| `bbfdebfe2bb16dba2041937b3dd15a11436db60c` | `9d6e1d830eccdd15790abb520d3d73054201a757` | Verify macOS checkout identity and refuse additional native files |
| `34fcdd21c99944c94addc173cb2ded99d0140555` | `4580174c0f5829e907415c642e2e72d2a39841c7` | Identify built-in SQLite through its registered native initializer |
| `9b72e31f1d5a49bfc871273a465f52ae1f8d756e` | `1af765fdfb8a4fa96a9367ee019b97dc0afdd0aa` | Document native macOS qualification and Intel dependency gap |

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| A | `.github/workflows/elnox-macos-engine.yml` | CI/ownership | `85b9a8fb4e9e3976631d7cb5fa0353b1014b103a` → `4677b13928711bad77a638da35aec2b8d8d60145` | Identical bytes and mode in engineering archive |
| A | `.github/workflows/elnox-windows-engine.yml` | CI/ownership | `6cf8c8af8c6ee6259701debf4a5a58a7841f4548` → `2a0eaf0ffde48c4fc779f3a59764fe05184c3a4f` | Identical bytes and mode in engineering archive |
| A | `docs/internal/ELNOX_ENGINE_PAYLOAD.md` | document/evidence | `8b2f6a425410516bb9f1683babda293a0dde0391` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/ELNOX_MACOS_ENGINE.md` | document/evidence | `aaf0d17ef47228dbb3f9c0dd05adaf8435466ac0` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/ELNOX_PLUGIN_DISTRIBUTION.md` | document/evidence | `97ade63cf4b984c2073e881b0c8709f073712c67` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/ELNOX_WINDOWS_ENGINE.md` | document/evidence | `d59e54393808570086dac839e5c3d38fe323979f` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/FIRST_RELEASE_DESKTOP_ASSETS.json` | document/evidence | `afd897fe3bf47f51492d9ad2d10b1d194f4d3943` → `afd897fe3bf47f51492d9ad2d10b1d194f4d3943` | Identical bytes and mode in staging |
| A | `docs/internal/FIRST_RELEASE_DESKTOP_ASSETS.md` | document/evidence | `6a6d74d0ff75bf5e1ae21a1a155e466944bb4e6c` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/REBRAND_DISTRIBUTION_HANDOFF.md` | document/evidence | `349309eb01b62c01cec0df1b29f703ab58fbfa14` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/first-release-notices/OFL-1.1.txt` | document/evidence | `6fe84ee21ebe5d2b54dc63b53b4d5c404c083409` → `6fe84ee21ebe5d2b54dc63b53b4d5c404c083409` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/codicons-CC-BY-4.0.txt.b64` | document/evidence | `9c5c426e1381149ae6d0d60cc0dc151bd94ba616` → `9c5c426e1381149ae6d0d60cc0dc151bd94ba616` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/codicons-code-MIT.txt.b64` | document/evidence | `9797c417d7b6e2784e06b528b01063743499bb44` → `9797c417d7b6e2784e06b528b01063743499bb44` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/driver-js-CSS-MIT.txt` | document/evidence | `7ceaeef6ddb796075f089375c5953463b0e0db52` → `7ceaeef6ddb796075f089375c5953463b0e0db52` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/font-embedded-attributions.json` | document/evidence | `c964299bae1fa3fbd07a65dc41f40a33846a78d6` → `c964299bae1fa3fbd07a65dc41f40a33846a78d6` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/jetbrains-mono-OFL.txt.b64` | document/evidence | `e6c69c1362bc5624103915cf012eb20ef8bdab86` → `e6c69c1362bc5624103915cf012eb20ef8bdab86` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/katex-code-MIT.txt` | document/evidence | `37c6433e3bedca7a97e08fe35d98582a5f7bac0c` → `37c6433e3bedca7a97e08fe35d98582a5f7bac0c` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/lucide-react-LICENSE.txt` | document/evidence | `322e0d86e5b36cb0adb6f41132c7764b875a6d0a` → `322e0d86e5b36cb0adb6f41132c7764b875a6d0a` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/tailwind-CSS-MIT.txt` | document/evidence | `d6a82290738a9f78946cbcb4594535d6984086dd` → `d6a82290738a9f78946cbcb4594535d6984086dd` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/tw-shimmer-CSS-MIT.txt` | document/evidence | `1be0da052dc2f3add7a56609d310d47c29e2f1bf` → `1be0da052dc2f3add7a56609d310d47c29e2f1bf` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/xterm-CSS-MIT.txt` | document/evidence | `4472336c9f3dee53c82f951cff3d9ddbadc65614` → `4472336c9f3dee53c82f951cff3d9ddbadc65614` | Identical bytes and mode in staging |
| A | `docs/internal/trace-first-release-stylesheets.mjs` | document/evidence | `4430afdd4cca32f9911b26094ea0e41975e3231f` → `4430afdd4cca32f9911b26094ea0e41975e3231f` | Identical bytes and mode in staging |
| M | `scripts/elnox_desktop_dist/application.py` | source/config | `358787ea629438f723a9631f6e6ee4e802654a62` → `358787ea629438f723a9631f6e6ee4e802654a62` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/asset_review.py` | source/config | `19510661db0e824ee3d7cef0896fc7e2e7d4ea10` → `19510661db0e824ee3d7cef0896fc7e2e7d4ea10` | Identical bytes and mode in staging |
| M | `scripts/elnox_desktop_dist/candidate.py` | source/config | `715933cc8b0a432fa0b5b6571f1fa6e0a5038fc8` → `715933cc8b0a432fa0b5b6571f1fa6e0a5038fc8` | Identical bytes and mode in staging |
| M | `scripts/elnox_desktop_distribution.py` | source/config | `939db7d212e1b3487023b2506df2e9beda062728` → `939db7d212e1b3487023b2506df2e9beda062728` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/engine_payload.py` | source/config | `f6ab81d8350e102e166414754221bf764ca01b82` → `f6ab81d8350e102e166414754221bf764ca01b82` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/engine_stamp.py` | source/config | `cff4f41d3d7ba2cfc59d3b165617acf0ef139b92` → `cff4f41d3d7ba2cfc59d3b165617acf0ef139b92` | Identical bytes and mode in staging |
| M | `scripts/elnox_dist/native_binary.py` | source/config | `26fcf4e8b8319281f82b3fd0b00ec66987e06f95` → `26fcf4e8b8319281f82b3fd0b00ec66987e06f95` | Identical bytes and mode in staging |
| M | `scripts/elnox_dist/runtime_archive.py` | source/config | `f1f46d621aa19274796b37c6b8c25e457ca6e5a4` → `f1f46d621aa19274796b37c6b8c25e457ca6e5a4` | Identical bytes and mode in staging |
| M | `scripts/elnox_dist/source.py` | source/config | `d772023981ca48d00af1c72a975a7a8a780fee6f` → `d772023981ca48d00af1c72a975a7a8a780fee6f` | Identical bytes and mode in staging |
| M | `scripts/elnox_distribution.py` | source/config | `167d9a84bdc416128d3a5716a0a4d4a45ff28665` → `167d9a84bdc416128d3a5716a0a4d4a45ff28665` | Identical bytes and mode in staging |
| A | `scripts/elnox_first_release_inspection.py` | source/config | `332b18977e48a6eb44e39261d05b5b08b592c5bb` → `332b18977e48a6eb44e39261d05b5b08b592c5bb` | Identical bytes and mode in staging |
| A | `scripts/elnox_macengine/darwin-arm64-wheels.json` | source/config | `7b6d1369d7468212ce71b3cba43276552480f1db` → `7b6d1369d7468212ce71b3cba43276552480f1db` | Identical bytes and mode in staging |
| A | `scripts/elnox_macengine/darwin-x64-wheels.json` | source/config | `ab2721a35729a93bd53a909ccaabd6841ea853df` → `ab2721a35729a93bd53a909ccaabd6841ea853df` | Identical bytes and mode in staging |
| A | `scripts/elnox_macengine/lane.py` | source/config | `85ff748a37fce6d0ae5f074e1f8f50e91a906914` → `85ff748a37fce6d0ae5f074e1f8f50e91a906914` | Identical bytes and mode in staging |
| A | `scripts/elnox_macengine/macho.py` | source/config | `b84f3816ffaedfb08c4ccd162b257b7d9f949dc1` → `b84f3816ffaedfb08c4ccd162b257b7d9f949dc1` | Identical bytes and mode in staging |
| A | `scripts/elnox_macengine/native.py` | source/config | `863f8f3e19e003c91bcc554c6ccfa2d1fc7e9edd` → `863f8f3e19e003c91bcc554c6ccfa2d1fc7e9edd` | Identical bytes and mode in staging |
| A | `scripts/elnox_macengine/runtime.py` | source/config | `1643ba1bf1cdfb14f92f7fe51890e6197a8b071a` → `1643ba1bf1cdfb14f92f7fe51890e6197a8b071a` | Identical bytes and mode in staging |
| A | `scripts/elnox_macos_engine.py` | source/config | `8213cf13b22fed6556e5a4f0a4aa6cd8d3415620` → `8213cf13b22fed6556e5a4f0a4aa6cd8d3415620` | Identical bytes and mode in staging |
| A | `scripts/elnox_windows_engine.py` | source/config | `79e6caa7d5c4e5338f53ee0ddb334920a41d809c` → `79e6caa7d5c4e5338f53ee0ddb334920a41d809c` | Identical bytes and mode in staging |
| A | `scripts/elnox_winengine/acceptance.py` | source/config | `e8e9d7bee44d5f2b1db68fd8dda0cf3299b633fe` → `e8e9d7bee44d5f2b1db68fd8dda0cf3299b633fe` | Identical bytes and mode in staging |
| A | `scripts/elnox_winengine/fixture.json` | source/config | `cbbc912ebca9ea1f4107299c468a08942507e85d` → `cbbc912ebca9ea1f4107299c468a08942507e85d` | Identical bytes and mode in staging |
| A | `scripts/elnox_winengine/lane.py` | source/config | `f407174a154f0136486217594d2d5d1c61e2c059` → `f407174a154f0136486217594d2d5d1c61e2c059` | Identical bytes and mode in staging |
| A | `scripts/elnox_winengine/plugins.py` | source/config | `e25d41b92b1a475f2d5965c042fd3a37ddaf9748` → `e25d41b92b1a475f2d5965c042fd3a37ddaf9748` | Identical bytes and mode in staging |
| A | `scripts/elnox_winengine/runtime.py` | source/config | `a6c29a4a7025fc1be1238f01ba92e29388dfd2fd` → `a6c29a4a7025fc1be1238f01ba92e29388dfd2fd` | Identical bytes and mode in staging |
| A | `scripts/elnox_winengine/wheels.json` | source/config | `fbc8977a6e7ae679fbd8d45c745c08c1efa36dde` → `fbc8977a6e7ae679fbd8d45c745c08c1efa36dde` | Identical bytes and mode in staging |
| M | `tests/scripts/test_bundle_payload.py` | test/fixture | `2a7c911a45eba9641a842374c82454d0479858e7` → `2a7c911a45eba9641a842374c82454d0479858e7` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_desktop_asset_review.py` | test/fixture | `ad8c0244a04776a7bf1761080effad8b651fb560` → `ad8c0244a04776a7bf1761080effad8b651fb560` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_engine_payload.py` | test/fixture | `72650c906572598875e98d44ef6bcce15e12f963` → `72650c906572598875e98d44ef6bcce15e12f963` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_engine_stamp.py` | test/fixture | `3c4177325e7c57ba31957e06242f7f68b4e1f938` → `3c4177325e7c57ba31957e06242f7f68b4e1f938` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_first_release_inspection.py` | test/fixture | `fe4456a5b0bb90a631952b14acb05c79a75cd743` → `fe4456a5b0bb90a631952b14acb05c79a75cd743` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_macos_engine.py` | test/fixture | `ba6dce2ef53b9845cc76c7773ad4cf71ab86db42` → `ba6dce2ef53b9845cc76c7773ad4cf71ab86db42` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_windows_engine.py` | test/fixture | `324c508035a7d770b58e6f2359a85fad7b77ecf0` → `324c508035a7d770b58e6f2359a85fad7b77ecf0` | Identical bytes and mode in staging |

</details>

### `engineering/rebrand-finalization`

- Annotated tag `archive/2026-12-08/engineering/rebrand-finalization` at tag object `e89c2c16020580097a463b1124b2e81a62f42ed7` targets `c2dd1677551bb81c8b3ae5bed4befb7aa9ea8549`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `1527b04536eaa252f440ee302a81bc7f6ce59211` and `0dfebbb01db03d039ae4b326a734b0e70c27d47f`.
- Branch-local path inventory starts at `0dfebbb01db03d039ae4b326a734b0e70c27d47f`. It contains 92 changed paths.
- Original commits retained by tag. Review descendants and staging workflow scope changes below.

| Original exclusive commit | Consolidation replay | Subject |
| --- | --- | --- |
| `c2dd1677551bb81c8b3ae5bed4befb7aa9ea8549` | `2189df9513ff0bd60fbcde0cb5fdeccf3a387e8b` | Finalize elnox display copy across supported surfaces |

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| M | `acp_adapter/entry.py` | source/config | `3d6fe1cdacd77a6c1d0f92b85c0331c938b54241` → `3d6fe1cdacd77a6c1d0f92b85c0331c938b54241` | Identical bytes and mode in staging |
| M | `agent/prompt_builder.py` | source/config | `bb45668882d619180c4589ed29bdf8789d25cd1e` → `bb45668882d619180c4589ed29bdf8789d25cd1e` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ar_boot.ts` | source/config | `5f761d30afa34da3164c5a4e2e31398299f3e492` → `5f761d30afa34da3164c5a4e2e31398299f3e492` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/catalog-completeness.test.ts` | test/fixture | `b6ab4d9764b5e2f702f11ae175302a0742649549` → `b6ab4d9764b5e2f702f11ae175302a0742649549` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/de.ts` | source/config | `9236dc44100478aa1b5ce0871daaa222d61d383e` → `9236dc44100478aa1b5ce0871daaa222d61d383e` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/de_approval.ts` | source/config | `168c6f18e7f44c623231cdc8294dc54486362dff` → `168c6f18e7f44c623231cdc8294dc54486362dff` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/de_clarify.ts` | source/config | `fe116881a9a95c9f7d164ad89c10b704ce42a202` → `fe116881a9a95c9f7d164ad89c10b704ce42a202` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/de_onboarding.ts` | source/config | `1fb6181df9a42ed65a0cbe10c56c05ff42bb7ad3` → `1fb6181df9a42ed65a0cbe10c56c05ff42bb7ad3` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/en.ts` | source/config | `058d4928f114a080f3246ff1d33c86a601173656` → `058d4928f114a080f3246ff1d33c86a601173656` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/en_clarify.ts` | source/config | `91a4708969760caf38d739d2d300e1638d564717` → `91a4708969760caf38d739d2d300e1638d564717` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/en_onboarding.ts` | source/config | `48b15fb3033bb4d95247310413c477eb28dab88d` → `48b15fb3033bb4d95247310413c477eb28dab88d` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/es.ts` | source/config | `e2538d596fc2900c1a691f34eb095de366b3a617` → `e2538d596fc2900c1a691f34eb095de366b3a617` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/es_clarify.ts` | source/config | `0a851f8b5f3856318c78cc0a17accfcea2dd8d0a` → `0a851f8b5f3856318c78cc0a17accfcea2dd8d0a` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/es_onboarding.ts` | source/config | `01ce72222a1ec7ece3964dc0481c5a2ab87bb416` → `01ce72222a1ec7ece3964dc0481c5a2ab87bb416` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/fr.ts` | source/config | `bf7e9a24a9ea59e9b7f1444b6619f7951b67b4ab` → `bf7e9a24a9ea59e9b7f1444b6619f7951b67b4ab` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/fr_approval.ts` | source/config | `e7fa89d82c663ee81d722725c0080f9fd742fc8c` → `e7fa89d82c663ee81d722725c0080f9fd742fc8c` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/fr_clarify.ts` | source/config | `40f43a2a88743dd43b93a85218b59706eba51e94` → `40f43a2a88743dd43b93a85218b59706eba51e94` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/fr_onboarding.ts` | source/config | `2e65cecb6ccac6087c608d513da565361d790bcd` → `2e65cecb6ccac6087c608d513da565361d790bcd` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ja.ts` | source/config | `e40d6c9f60df0beba30a4543c8191073bb312c5f` → `e40d6c9f60df0beba30a4543c8191073bb312c5f` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ja_approval.ts` | source/config | `60fae1c6aa6c63ffb741aa56203e0c998f7e6677` → `60fae1c6aa6c63ffb741aa56203e0c998f7e6677` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ja_clarify.ts` | source/config | `5e1172e295621ca196a2fb89ee0ef974308cf87e` → `5e1172e295621ca196a2fb89ee0ef974308cf87e` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ja_onboarding.ts` | source/config | `48b2466c671ee10b7f09d4324ba098685ff6aba6` → `48b2466c671ee10b7f09d4324ba098685ff6aba6` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ru.ts` | source/config | `f763b0a26077dd5b10e63e787acafe5aeca6095a` → `f763b0a26077dd5b10e63e787acafe5aeca6095a` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ru_approval.ts` | source/config | `59500b51b040f6e795219bf749066196b3d42bd8` → `59500b51b040f6e795219bf749066196b3d42bd8` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ru_clarify.ts` | source/config | `c1f663f9b65254053c6c3f6e638adf5ee307a962` → `c1f663f9b65254053c6c3f6e638adf5ee307a962` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ru_onboarding.ts` | source/config | `7f85eca66c051629078f11c0c643c58b9b609512` → `7f85eca66c051629078f11c0c643c58b9b609512` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh-hant_assistant.ts` | source/config | `26855cdb2e4c80b8d313e8092504e6d4a1f9ba61` → `26855cdb2e4c80b8d313e8092504e6d4a1f9ba61` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh-hant_boot.ts` | source/config | `fe0341de2e8bc05fd03cbef085cd943551f8bf85` → `fe0341de2e8bc05fd03cbef085cd943551f8bf85` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh-hant_chat.ts` | source/config | `2cbbb1a6e91ec50a10f88d943b0de19dd038957c` → `2cbbb1a6e91ec50a10f88d943b0de19dd038957c` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh.ts` | source/config | `e9d36172d970b4a9b87b1d7251fbe540cc3eda6b` → `e9d36172d970b4a9b87b1d7251fbe540cc3eda6b` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh_approval.ts` | source/config | `c486194eebdedd0b755a287ec0ee9a3d66f2beae` → `c486194eebdedd0b755a287ec0ee9a3d66f2beae` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh_clarify.ts` | source/config | `ff86f2c431cfd00c5a6574337d85afe4365ffcf8` → `ff86f2c431cfd00c5a6574337d85afe4365ffcf8` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh_onboarding.ts` | source/config | `4479443e7b8b8c85cb337bc3ebf656dbbd50d775` → `4479443e7b8b8c85cb337bc3ebf656dbbd50d775` | Identical bytes and mode in staging |
| A | `docs/internal/ELNOX_REBRAND_FINALIZATION.md` | document/evidence | `34998068e550b26f8b4668269e94fa4f4ffab06d` → absent | Identical bytes and mode in engineering archive |
| M | `hermes_cli/_parser.py` | source/config | `38fb050902c21d1b3965f892a57248b54eb6ae31` → `38fb050902c21d1b3965f892a57248b54eb6ae31` | Identical bytes and mode in staging |
| M | `hermes_cli/main.py` | source/config | `456e46d610aa9fe7057255f8d037711fe57fc543` → `456e46d610aa9fe7057255f8d037711fe57fc543` | Identical bytes and mode in staging |
| M | `hermes_cli/plugins_cmd_catalog.py` | source/config | `cc124e71fa52c4862f08fdd1fdaa7bd72c562608` → `cc124e71fa52c4862f08fdd1fdaa7bd72c562608` | Identical bytes and mode in staging |
| M | `hermes_cli/plugins_cmd_update_all.py` | source/config | `9ceba6fc8fca2b76ac2df07e593f428a3ba3cf7b` → `9ceba6fc8fca2b76ac2df07e593f428a3ba3cf7b` | Identical bytes and mode in staging |
| M | `locales/af.tui.yaml` | source/config | `9e80485483b34ad3fb0b1bf91bd0319934c687d8` → `9e80485483b34ad3fb0b1bf91bd0319934c687d8` | Identical bytes and mode in staging |
| M | `locales/ar.tui.yaml` | source/config | `4f4e926a3753bd0485e3bfded2a9af073bbf3a65` → `4f4e926a3753bd0485e3bfded2a9af073bbf3a65` | Identical bytes and mode in staging |
| M | `locales/de.tui.yaml` | source/config | `d594e56d116f217c3829cb8f5544ebf5756d89aa` → `d594e56d116f217c3829cb8f5544ebf5756d89aa` | Identical bytes and mode in staging |
| M | `locales/es.tui.yaml` | source/config | `9eaf4190bd962b8bda9ef2db3051c24645f78b11` → `9eaf4190bd962b8bda9ef2db3051c24645f78b11` | Identical bytes and mode in staging |
| M | `locales/fr.tui.yaml` | source/config | `d3bfc62b0475584594c46c8ee015c53d8463ddf2` → `d3bfc62b0475584594c46c8ee015c53d8463ddf2` | Identical bytes and mode in staging |
| M | `locales/ga.tui.yaml` | source/config | `4e4001836b1ec1a8e201046759c8b5badb26f1bc` → `4e4001836b1ec1a8e201046759c8b5badb26f1bc` | Identical bytes and mode in staging |
| M | `locales/hu.tui.yaml` | source/config | `e11dcb1531361c0a2528e5d068c7f9326adafda2` → `e11dcb1531361c0a2528e5d068c7f9326adafda2` | Identical bytes and mode in staging |
| M | `locales/it.tui.yaml` | source/config | `47fd1ff19eb16bd451f583651188c036d216dec7` → `47fd1ff19eb16bd451f583651188c036d216dec7` | Identical bytes and mode in staging |
| M | `locales/ja.tui.yaml` | source/config | `a704370375fd01895ee6c37d4569735cc239b0c1` → `a704370375fd01895ee6c37d4569735cc239b0c1` | Identical bytes and mode in staging |
| M | `locales/ko.tui.yaml` | source/config | `2bbca903ca41378b12a620bd819df664886c42f9` → `2bbca903ca41378b12a620bd819df664886c42f9` | Identical bytes and mode in staging |
| M | `locales/pt.tui.yaml` | source/config | `71b92929029c6efa4fda7fcff4d09250fe5628e1` → `71b92929029c6efa4fda7fcff4d09250fe5628e1` | Identical bytes and mode in staging |
| M | `locales/ru.tui.yaml` | source/config | `69db4f9fde27b81f06d073af304b7f29919847a8` → `69db4f9fde27b81f06d073af304b7f29919847a8` | Identical bytes and mode in staging |
| M | `locales/tr.tui.yaml` | source/config | `d34e0e3f274be60a1bcdbb181903a1c9adb27054` → `d34e0e3f274be60a1bcdbb181903a1c9adb27054` | Identical bytes and mode in staging |
| M | `locales/uk.tui.yaml` | source/config | `a51fffaf2b6c718a89223aa4dd261161fed411c5` → `a51fffaf2b6c718a89223aa4dd261161fed411c5` | Identical bytes and mode in staging |
| M | `locales/zh-hant.tui.yaml` | source/config | `934005e0ec0ebc58873193744395383bbd9ec12e` → `934005e0ec0ebc58873193744395383bbd9ec12e` | Identical bytes and mode in staging |
| M | `locales/zh.tui.yaml` | source/config | `df9d23183e002af105b7866036d4ee5c0016bbc3` → `df9d23183e002af105b7866036d4ee5c0016bbc3` | Identical bytes and mode in staging |
| M | `tests/agent/test_system_prompt.py` | test/fixture | `2420b2c459f12cd13b0ec38ed5966fe32f0c7ed1` → `2420b2c459f12cd13b0ec38ed5966fe32f0c7ed1` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/cli-code.claude.txt` | test/fixture | `5eb62139ce8402b8d363a45c79773d1746afddff` → `5eb62139ce8402b8d363a45c79773d1746afddff` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/cli.claude.txt` | test/fixture | `d402c51c049bd0da9a263a260d2beae5629a4d0b` → `d402c51c049bd0da9a263a260d2beae5629a4d0b` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/cli.gemini.txt` | test/fixture | `bf3ea81dbf33a167e890c2e00422156bca8b1306` → `bf3ea81dbf33a167e890c2e00422156bca8b1306` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/cli.gpt.txt` | test/fixture | `bd5860d460f762cb62f519a9d5774d70384fa262` → `bd5860d460f762cb62f519a9d5774d70384fa262` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/cli.hermes.txt` | test/fixture | `93b804288985094ec398bbabf1a7ddecee3999ed` → `93b804288985094ec398bbabf1a7ddecee3999ed` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/desktop.claude.txt` | test/fixture | `9ff31eb3dff1de732304dcd59aa12476a7f2ae62` → `9ff31eb3dff1de732304dcd59aa12476a7f2ae62` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/discord.claude.txt` | test/fixture | `4aeaba20b475392592a2e9308049c7f0267aaabc` → `4aeaba20b475392592a2e9308049c7f0267aaabc` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/telegram.claude.txt` | test/fixture | `48c7448c01a495624346793727aa092aa141eef7` → `48c7448c01a495624346793727aa092aa141eef7` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/surfaces.json` | test/fixture | `b79d2f483fa61927f24f13091091b7c119ac1c45` → `b79d2f483fa61927f24f13091091b7c119ac1c45` | Identical bytes and mode in staging |
| A | `tests/hermes_cli/test_elnox_help_copy.py` | test/fixture | `99954b46d4d305826d12d7c499684d4695604b1c` → `99954b46d4d305826d12d7c499684d4695604b1c` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_plugins_catalog_requires_hermes.py` | test/fixture | `8519c21f6ad5387a51e2ee199448f4acb6f4756e` → `8519c21f6ad5387a51e2ee199448f4acb6f4756e` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_unsupervised_pid1_warning.py` | test/fixture | `83b283d0781a2a5126fe1e355da043a0511daf92` → `83b283d0781a2a5126fe1e355da043a0511daf92` | Identical bytes and mode in staging |
| M | `tests/tui_gateway/test_hud_surface_note.py` | test/fixture | `a8ec62d4f1a037a3e1796f65dfa8fe22546b5508` → `a8ec62d4f1a037a3e1796f65dfa8fe22546b5508` | Identical bytes and mode in staging |
| M | `ui-tui/src/__tests__/userMessages.test.ts` | test/fixture | `7bf35755eaa3ba4235e75f0cf2a1048b5c2f8c84` → `7bf35755eaa3ba4235e75f0cf2a1048b5c2f8c84` | Identical bytes and mode in staging |
| M | `ui-tui/src/__tests__/userMessagesUnavailableMethod.test.ts` | test/fixture | `7a34921baff4b1768996075104c6b9303853396e` → `7a34921baff4b1768996075104c6b9303853396e` | Identical bytes and mode in staging |
| M | `ui-tui/src/i18n/en/userMessages.ts` | source/config | `03b848b52bbd2fb9558efc576f3e53886bc8d756` → `03b848b52bbd2fb9558efc576f3e53886bc8d756` | Identical bytes and mode in staging |
| A | `web/src/components/SharedMetricsConsentBanner.test.tsx` | test/fixture | `36cfcf5afaaf3ecb67c7fc62375147028fa99a0e` → `36cfcf5afaaf3ecb67c7fc62375147028fa99a0e` | Identical bytes and mode in staging |
| M | `web/src/components/SharedMetricsConsentBanner.tsx` | source/config | `6ea0c4482edb28b6e947f7e1bd5afbff5e9d412c` → `6ea0c4482edb28b6e947f7e1bd5afbff5e9d412c` | Identical bytes and mode in staging |
| M | `web/src/i18n/af.ts` | source/config | `b3dfdb15c2eebab57266c8b8ebf42fc1a1cde95c` → `b3dfdb15c2eebab57266c8b8ebf42fc1a1cde95c` | Identical bytes and mode in staging |
| M | `web/src/i18n/ar.ts` | source/config | `5423a5218399d1c498ec149bb0cba5e488977d80` → `5423a5218399d1c498ec149bb0cba5e488977d80` | Identical bytes and mode in staging |
| M | `web/src/i18n/de.ts` | source/config | `d659def521c2cef87c44f3d2ade7274247ded255` → `d659def521c2cef87c44f3d2ade7274247ded255` | Identical bytes and mode in staging |
| M | `web/src/i18n/en.ts` | source/config | `29a09b8d316f4963aed753017bea560f6e0e2445` → `29a09b8d316f4963aed753017bea560f6e0e2445` | Identical bytes and mode in staging |
| M | `web/src/i18n/es.ts` | source/config | `f826ee146ccfd693cdc67ac5b6a01dcb8a0021ee` → `f826ee146ccfd693cdc67ac5b6a01dcb8a0021ee` | Identical bytes and mode in staging |
| M | `web/src/i18n/fr.ts` | source/config | `497f293819d814af9cc96795252d1b7c38406c3c` → `497f293819d814af9cc96795252d1b7c38406c3c` | Identical bytes and mode in staging |
| M | `web/src/i18n/ga.ts` | source/config | `5d4f2806cbb5df3656d519321b5653a47b45b4dd` → `5d4f2806cbb5df3656d519321b5653a47b45b4dd` | Identical bytes and mode in staging |
| M | `web/src/i18n/hu.ts` | source/config | `369c9307937946f6adb4e763a47118779672fcdb` → `369c9307937946f6adb4e763a47118779672fcdb` | Identical bytes and mode in staging |
| M | `web/src/i18n/it.ts` | source/config | `0c302613c652d3a25d8568250e67808b814588ee` → `0c302613c652d3a25d8568250e67808b814588ee` | Identical bytes and mode in staging |
| M | `web/src/i18n/ja.ts` | source/config | `04b97b9c45a52b49c8ed43c25dc90959150d44d6` → `04b97b9c45a52b49c8ed43c25dc90959150d44d6` | Identical bytes and mode in staging |
| M | `web/src/i18n/ko.ts` | source/config | `526854836684f6314e2ac55e2998ddd9b907dbf7` → `526854836684f6314e2ac55e2998ddd9b907dbf7` | Identical bytes and mode in staging |
| M | `web/src/i18n/pt.ts` | source/config | `58e02272a098e6d399c8ccf49c4c94eb78eec0bf` → `58e02272a098e6d399c8ccf49c4c94eb78eec0bf` | Identical bytes and mode in staging |
| M | `web/src/i18n/ru.ts` | source/config | `5a988b5b6d2380e8554d19df4b1ad246daa46fb7` → `5a988b5b6d2380e8554d19df4b1ad246daa46fb7` | Identical bytes and mode in staging |
| M | `web/src/i18n/tr.ts` | source/config | `d6c7a9144f57c86829f0aeef7c45903223f5dc50` → `d6c7a9144f57c86829f0aeef7c45903223f5dc50` | Identical bytes and mode in staging |
| M | `web/src/i18n/uk.ts` | source/config | `a4c65588b5ae9dec63f5b1040ccdf63062127040` → `a4c65588b5ae9dec63f5b1040ccdf63062127040` | Identical bytes and mode in staging |
| M | `web/src/i18n/zh-hant.ts` | source/config | `e8782a4c7b46c4a806e9ae301794f49e3b4b3f66` → `e8782a4c7b46c4a806e9ae301794f49e3b4b3f66` | Identical bytes and mode in staging |
| M | `web/src/i18n/zh.ts` | source/config | `ec553ef8f81b301fdf7886bf4cd2db94781b487f` → `ec553ef8f81b301fdf7886bf4cd2db94781b487f` | Identical bytes and mode in staging |
| M | `web/src/themes/presets.test.ts` | test/fixture | `c8e0b9bfbb0d94bc80d48c36ba1804e215e8ea59` → `c8e0b9bfbb0d94bc80d48c36ba1804e215e8ea59` | Identical bytes and mode in staging |
| M | `web/src/themes/presets.ts` | source/config | `f75a916c48349241f195d1fc952f0805e16688dc` → `f75a916c48349241f195d1fc952f0805e16688dc` | Identical bytes and mode in staging |

</details>

### `engineering/windows-canonical-integration`

- Annotated tag `archive/2026-12-08/engineering/windows-canonical-integration` at tag object `80d35264771c897e7e9b0740a3f73d7ab18d908c` targets `621c6a6ab03e39d1c34ad2d048123ef9782da9e5`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `1527b04536eaa252f440ee302a81bc7f6ce59211` and `621c6a6ab03e39d1c34ad2d048123ef9782da9e5`.
- Branch-local path inventory starts at `1527b04536eaa252f440ee302a81bc7f6ce59211`. It contains 25 changed paths.
- Keep original tag. Review later file changes listed below.

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| M | `.github/workflows/elnox-native-acceptance.yml` | CI/ownership | `53afab3a61c96dd765cb15d134e5d9cfa425c318` → `18d73e0818fc973ecb6164f7b025fed1fc08231f` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/elnox-windows-receipt.yml` | CI/ownership | `c85c5532845942fd6e7a0e39c7f136bf0cbca109` → `dfebf0fa1719f8e56bc89ac5b4531aaeb05a712c` | Later staging revision. Original preserved by tag. |
| M | `docs/internal/BLOCKERS.md` | document/evidence | `6d8acfc96885d7adb4242eafd45df992c4d3bb5c` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/BOOTSTRAP_OWNERSHIP.md` | document/evidence | `a58bbdaf52e3e8848176054650a80093c8fd8a9b` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/CONTINUATION.md` | document/evidence | `4b8edc792f91b4a6d2174a63782a13b0c6ee6835` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/NEXT_SESSION.md` | document/evidence | `2886c1fba940bc03e1eacbb0df9278c21382bc25` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/OWNER_ACTIONS.md` | document/evidence | `6fb46c65b4ee30d5e22b6eeded7589690ac7604b` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/TEST_RESULTS.md` | document/evidence | `2a1f69e138a04d15073f9ba98f914cf1e368ab17` → absent | Outside staging. Original preserved by tag. |
| A | `docs/internal/WINDOWS_CANONICAL_WORKER_REVIEW.md` | document/evidence | `9c21b1a77a914858465dcc48fdf85e0c85b7b30e` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/fixtures/verify_desktop_window.py` | test/fixture | `639d947313d14b2e377b6ba728f1a0f6acf0647d` → `639d947313d14b2e377b6ba728f1a0f6acf0647d` | Identical bytes and mode in staging |
| M | `docs/internal/fixtures/verify_windows_admission.py` | test/fixture | `98f4f265d80832e34f1a410e59d9050adaaefedb` → `140b752da021c1b568d70f6d8e7f1a35426c89a2` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_asgi_probe.py` | test/fixture | `b2142ca8024a78cf0a99cbda00dbd55a592d95bb` → `142b54317a2f0c7daf48fd93bf271437cb216bcf` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_canonical_store.py` | test/fixture | `f8fed22b270638bc17916c6a547f57a9e794846b` → `ea607805072865b387126f3f9787834073f76823` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_confinement.c` | test/fixture | `d1eca84c9b2193f2d7d2272bbaae0ea3d96e0d0e` → `9a4bd0aa47b6f1cd93d69d4219402423dac3ec3b` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_iocp_probe.py` | test/fixture | `1711fe0a3337a09276ebbd77cdb6fc1855e7efe8` → `1711fe0a3337a09276ebbd77cdb6fc1855e7efe8` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_listener_probe.py` | test/fixture | `104d77aa76c706dc286d9e1d92ce5c022c26c3f3` → `6efed0cc3219c404853c4df764830800f4a45220` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_network_evidence.py` | test/fixture | `14389e40c0590162a5b8d3d200e901216815aad0` → `58ae78999d77543d938b43566883c71837574df5` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_runtime_probe.py` | test/fixture | `8434bb86329510401732be749ca2059d89eb6ab5` → `9acd538e632fe280e124b0548ae5e7d09324b314` | Later staging revision. Original preserved by tag. |
| M | `elnox_windows_gateway.py` | source/config | `7ba8890662493dc3c0728945d3c7e7b7414118e9` → `7ba8890662493dc3c0728945d3c7e7b7414118e9` | Identical bytes and mode in staging |
| A | `elnox_windows_provider.py` | source/config | `5b405264f9e1a3602fa8257d8a1c9396f50a9ea1` → `8ee208260667713f721e6418304d69ef96034438` | Later staging revision. Original preserved by tag. |
| M | `hermes_cli/dashboard_auth/native_http.py` | source/config | `f67894bb43267c972bff11b453a4a3573d3d860b` → `f67894bb43267c972bff11b453a4a3573d3d860b` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_gateway.py` | test/fixture | `89af78ee05bb5cc129ad23f0daff473dd477a8af` → `89af78ee05bb5cc129ad23f0daff473dd477a8af` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_listener_offer.py` | test/fixture | `3f06947a2a518bd7493d13c2c659e1b87e78eb2e` → `741a12ce548a8286aef2c066d823a39ab2a2f5c6` | Later staging revision. Original preserved by tag. |
| A | `tests/test_elnox_windows_network_evidence.py` | test/fixture | `566c49b242b9623f135a26cde7cc197a1742e760` → `17801321174f1e8998e11a143ca272724425bb09` | Later staging revision. Original preserved by tag. |
| A | `tests/test_elnox_windows_provider.py` | test/fixture | `b06741d4fec2e9067d74ac67f76b13a594af8ddf` → `b06741d4fec2e9067d74ac67f76b13a594af8ddf` | Identical bytes and mode in staging |

</details>

### `engineering/windows-canonical-takeover`

- Annotated tag `archive/2026-12-08/engineering/windows-canonical-takeover` at tag object `88020c853cd1591ffae247b128f5665c665d5caa` targets `6c54ee6bb498712da4103e4d98d4eff66500ebbe`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `1527b04536eaa252f440ee302a81bc7f6ce59211` and `6c54ee6bb498712da4103e4d98d4eff66500ebbe`.
- Branch-local path inventory starts at `1527b04536eaa252f440ee302a81bc7f6ce59211`. It contains 19 changed paths.
- Keep original tag. Review later file changes listed below.

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| M | `.github/workflows/elnox-native-acceptance.yml` | CI/ownership | `ed8a178888198b014783dabbd55a5c0d946ffae7` → `18d73e0818fc973ecb6164f7b025fed1fc08231f` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/elnox-windows-receipt.yml` | CI/ownership | `ddf51cd4192ac7e8f5f3a5a3064075564cf0b4cd` → `dfebf0fa1719f8e56bc89ac5b4531aaeb05a712c` | Later staging revision. Original preserved by tag. |
| M | `docs/internal/BLOCKERS.md` | document/evidence | `d08b91a327b07f315ab6b387c22c0bfccd407c75` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/BOOTSTRAP_OWNERSHIP.md` | document/evidence | `ae2ff5fd39f6aad5db75d1f840e65a09fa62e71a` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/CONTINUATION.md` | document/evidence | `d20ce74381feca510033cd8724b91d3bf78a2d09` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/NEXT_SESSION.md` | document/evidence | `7a8ec53d4e1d358b636a9dbadf328bb3c3f7d399` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/TEST_RESULTS.md` | document/evidence | `fbfe63bbe9c9926febaffc6a83bf1424512d5626` → absent | Outside staging. Original preserved by tag. |
| A | `docs/internal/WINDOWS_CANONICAL_WORKER_REVIEW.md` | document/evidence | `4784f6401cf88b2caaed616f045700e0756de599` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/fixtures/verify_desktop_window.py` | test/fixture | `639d947313d14b2e377b6ba728f1a0f6acf0647d` → `639d947313d14b2e377b6ba728f1a0f6acf0647d` | Identical bytes and mode in staging |
| M | `docs/internal/fixtures/verify_windows_admission.py` | test/fixture | `594aa1b2b1cbd4c90824f113994a0fb333823080` → `140b752da021c1b568d70f6d8e7f1a35426c89a2` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_canonical_store.py` | test/fixture | `f8fed22b270638bc17916c6a547f57a9e794846b` → `ea607805072865b387126f3f9787834073f76823` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_confinement.c` | test/fixture | `bc2d7ed92062c5bacabf23179ccfcc50ec086d10` → `9a4bd0aa47b6f1cd93d69d4219402423dac3ec3b` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_network_evidence.py` | test/fixture | `14389e40c0590162a5b8d3d200e901216815aad0` → `58ae78999d77543d938b43566883c71837574df5` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_runtime_probe.py` | test/fixture | `0df7a347312c12ba3156c33a5a0e681cd868f683` → `9acd538e632fe280e124b0548ae5e7d09324b314` | Later staging revision. Original preserved by tag. |
| M | `elnox_windows_gateway.py` | source/config | `7ba8890662493dc3c0728945d3c7e7b7414118e9` → `7ba8890662493dc3c0728945d3c7e7b7414118e9` | Identical bytes and mode in staging |
| A | `elnox_windows_provider.py` | source/config | `5b405264f9e1a3602fa8257d8a1c9396f50a9ea1` → `8ee208260667713f721e6418304d69ef96034438` | Later staging revision. Original preserved by tag. |
| A | `tests/test_elnox_windows_gateway.py` | test/fixture | `89af78ee05bb5cc129ad23f0daff473dd477a8af` → `89af78ee05bb5cc129ad23f0daff473dd477a8af` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_network_evidence.py` | test/fixture | `566c49b242b9623f135a26cde7cc197a1742e760` → `17801321174f1e8998e11a143ca272724425bb09` | Later staging revision. Original preserved by tag. |
| A | `tests/test_elnox_windows_provider.py` | test/fixture | `b06741d4fec2e9067d74ac67f76b13a594af8ddf` → `b06741d4fec2e9067d74ac67f76b13a594af8ddf` | Identical bytes and mode in staging |

</details>

### `engineering/windows-canonical-worker`

- Annotated tag `archive/2026-12-08/engineering/windows-canonical-worker` at tag object `105dd2f5cb8ef7656feee8484cabbd2802bac197` targets `4f94618865c9642097986f63d5887f2d27968c80`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `1527b04536eaa252f440ee302a81bc7f6ce59211` and `4f94618865c9642097986f63d5887f2d27968c80`.
- Branch-local path inventory starts at `1527b04536eaa252f440ee302a81bc7f6ce59211`. It contains 16 changed paths.
- Keep original tag. Review later file changes listed below.

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| M | `.github/workflows/elnox-native-acceptance.yml` | CI/ownership | `192f9c96251bce8b506fa861e3278163a9d9ace4` → `18d73e0818fc973ecb6164f7b025fed1fc08231f` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/elnox-windows-receipt.yml` | CI/ownership | `572f313f5abc8c5e2ac8126c3be3bc17d447e388` → `dfebf0fa1719f8e56bc89ac5b4531aaeb05a712c` | Later staging revision. Original preserved by tag. |
| M | `docs/internal/BLOCKERS.md` | document/evidence | `a18be06bab09b36a239df789d8e10d38d3edd3ae` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/BOOTSTRAP_OWNERSHIP.md` | document/evidence | `1041c1751d5d4dfd857e5b74717b58a3d994b009` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/CONTINUATION.md` | document/evidence | `4d14a3c358e8fdc7fd62f6e924ba60830f1f6ecc` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/NEXT_SESSION.md` | document/evidence | `d5586bfcf18592fe52029ca527bed0dbd2c9c265` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/TEST_RESULTS.md` | document/evidence | `9ea6429b1fb034c9059ba518111b83245d7e250a` → absent | Outside staging. Original preserved by tag. |
| A | `docs/internal/WINDOWS_CANONICAL_WORKER_REVIEW.md` | document/evidence | `55c0329864586532d49259ad06b8520cd8da7f30` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/fixtures/verify_desktop_window.py` | test/fixture | `639d947313d14b2e377b6ba728f1a0f6acf0647d` → `639d947313d14b2e377b6ba728f1a0f6acf0647d` | Identical bytes and mode in staging |
| M | `docs/internal/fixtures/verify_windows_admission.py` | test/fixture | `7ee4b1aea13212156259159f46f524f6a261c552` → `140b752da021c1b568d70f6d8e7f1a35426c89a2` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_confinement.c` | test/fixture | `a85feb26b89cd1b4547d821fe05ebf54469600b2` → `9a4bd0aa47b6f1cd93d69d4219402423dac3ec3b` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_network_evidence.py` | test/fixture | `14389e40c0590162a5b8d3d200e901216815aad0` → `58ae78999d77543d938b43566883c71837574df5` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_runtime_probe.py` | test/fixture | `b29507208cc49ef0446171e62b3088ae7075499b` → `9acd538e632fe280e124b0548ae5e7d09324b314` | Later staging revision. Original preserved by tag. |
| M | `elnox_windows_gateway.py` | source/config | `7ba8890662493dc3c0728945d3c7e7b7414118e9` → `7ba8890662493dc3c0728945d3c7e7b7414118e9` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_gateway.py` | test/fixture | `89af78ee05bb5cc129ad23f0daff473dd477a8af` → `89af78ee05bb5cc129ad23f0daff473dd477a8af` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_network_evidence.py` | test/fixture | `566c49b242b9623f135a26cde7cc197a1742e760` → `17801321174f1e8998e11a143ca272724425bb09` | Later staging revision. Original preserved by tag. |

</details>

### `engineering/windows-gateway-runtime`

- Annotated tag `archive/2026-12-08/engineering/windows-gateway-runtime` at tag object `5292913f783a5291a3afb02bdd5b4330a6e47d56` targets `a54bd4a971c9c6d1f32a225601a6a1df7a0785d2`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `1527b04536eaa252f440ee302a81bc7f6ce59211` and `a54bd4a971c9c6d1f32a225601a6a1df7a0785d2`.
- Branch-local path inventory starts at `1527b04536eaa252f440ee302a81bc7f6ce59211`. It contains 55 changed paths.
- Keep original tag. Review later file changes listed below.

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| M | `.github/workflows/elnox-native-acceptance.yml` | CI/ownership | `9e29122a2914d3dfd6976490e6abb98d21e3c576` → `18d73e0818fc973ecb6164f7b025fed1fc08231f` | Later staging revision. Original preserved by tag. |
| M | `.github/workflows/elnox-windows-receipt.yml` | CI/ownership | `bbe715b975765ecc68a7c08459dca2ffcfd89ecc` → `dfebf0fa1719f8e56bc89ac5b4531aaeb05a712c` | Later staging revision. Original preserved by tag. |
| M | `agent/process_bootstrap.py` | source/config | `304e89c31a899491f5eca3e784966a3b0a63f7e2` → `304e89c31a899491f5eca3e784966a3b0a63f7e2` | Identical bytes and mode in staging |
| M | `agent/safe_worker_policy.py` | source/config | `4b56de0529e09af9b2dfbb43b9638e2c2bfa5851` → `4b56de0529e09af9b2dfbb43b9638e2c2bfa5851` | Identical bytes and mode in staging |
| M | `docs/internal/BLOCKERS.md` | document/evidence | `0b8175863661e897894aef3be459224798d85ed6` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/BOOTSTRAP_OWNERSHIP.md` | document/evidence | `cc8cfb09fb6c2b6a139ca575068ebd3bbd7257b8` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/CONTINUATION.md` | document/evidence | `99499702847a62cecc12ba61d8da5cf2d0cddd07` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/NEXT_SESSION.md` | document/evidence | `326ecfc350ea856e6d6ae33a833ff64ab679aebe` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/OWNER_ACTIONS.md` | document/evidence | `124f6bea1af1ec96409e84fed555802753ae5594` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/PROJECT_STATE.md` | document/evidence | `f1c5011a239b479c8f1d2af51180bcad12d4ebea` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/TEST_RESULTS.md` | document/evidence | `2e8404d38f05655e0c1a91b3fb04afef25a56855` → absent | Outside staging. Original preserved by tag. |
| A | `docs/internal/WINDOWS_CANONICAL_WORKER_REVIEW.md` | document/evidence | `664fa3531a28a43bc3d9b6e5a3fcd8c7275e0aa3` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/fixtures/verify_desktop_window.py` | test/fixture | `639d947313d14b2e377b6ba728f1a0f6acf0647d` → `639d947313d14b2e377b6ba728f1a0f6acf0647d` | Identical bytes and mode in staging |
| M | `docs/internal/fixtures/verify_macos_admission.py` | test/fixture | `3eec4a9ca952cf4739eea8ac558fd6eaae8c9427` → `3eec4a9ca952cf4739eea8ac558fd6eaae8c9427` | Identical bytes and mode in staging |
| M | `docs/internal/fixtures/verify_windows_admission.py` | test/fixture | `1987cdbed2131fae144acc3dea4d39f693a85b05` → `140b752da021c1b568d70f6d8e7f1a35426c89a2` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_asgi_probe.py` | test/fixture | `e97debff62dd8da0d4f560011c050046ab273b0b` → `142b54317a2f0c7daf48fd93bf271437cb216bcf` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_canonical_store.py` | test/fixture | `c9a08489de068eda3ad0dbd0958083ba45a87267` → `ea607805072865b387126f3f9787834073f76823` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_confinement.c` | test/fixture | `11e31204b0b71523fcf4902c8a0c6ffc4e99262f` → `9a4bd0aa47b6f1cd93d69d4219402423dac3ec3b` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_gateway_runtime_sources.txt` | test/fixture | `774c49859250fd74ab212b5566de3e36ba65ba71` → `774c49859250fd74ab212b5566de3e36ba65ba71` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_iocp_probe.py` | test/fixture | `1711fe0a3337a09276ebbd77cdb6fc1855e7efe8` → `1711fe0a3337a09276ebbd77cdb6fc1855e7efe8` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_listener_probe.py` | test/fixture | `6efed0cc3219c404853c4df764830800f4a45220` → `6efed0cc3219c404853c4df764830800f4a45220` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_network_evidence.py` | test/fixture | `14389e40c0590162a5b8d3d200e901216815aad0` → `58ae78999d77543d938b43566883c71837574df5` | Later staging revision. Original preserved by tag. |
| A | `docs/internal/fixtures/windows_runtime_probe.py` | test/fixture | `f58371aefdcac54e5e885a5401748061a1ce2ccc` → `9acd538e632fe280e124b0548ae5e7d09324b314` | Later staging revision. Original preserved by tag. |
| M | `elnox_bootstrap.py` | source/config | `d95b8a97daeb5ae302d34fbf833e8ff79f674e4d` → `d95b8a97daeb5ae302d34fbf833e8ff79f674e4d` | Identical bytes and mode in staging |
| A | `elnox_windows_epoch.py` | source/config | `ce405afe878a93b420dbf0913f83892cbd99c09c` → `ce405afe878a93b420dbf0913f83892cbd99c09c` | Identical bytes and mode in staging |
| M | `elnox_windows_gateway.py` | source/config | `7ba8890662493dc3c0728945d3c7e7b7414118e9` → `7ba8890662493dc3c0728945d3c7e7b7414118e9` | Identical bytes and mode in staging |
| A | `elnox_windows_provider.py` | source/config | `8ee208260667713f721e6418304d69ef96034438` → `8ee208260667713f721e6418304d69ef96034438` | Identical bytes and mode in staging |
| A | `elnox_windows_session_owner.py` | source/config | `525cc55ef2d2df1899623e56384c3a9a2fb98337` → `7b79022aff8d0872b3f4999b43085617f0c78741` | Later staging revision. Original preserved by tag. |
| A | `elnox_windows_session_wire.py` | source/config | `d270c24b082d08e894e9d369f3706e2cd461ecae` → `fca7b700a3b9e097a473a7413a2e18dddc764496` | Later staging revision. Original preserved by tag. |
| M | `elnox_windows_store.py` | source/config | `6d4c53e848f9815808da2d5e246e8302037ce3df` → `8c0d2c502f0a56ba91ff8a2b79c10bbee5836757` | Later staging revision. Original preserved by tag. |
| M | `gateway/run.py` | source/config | `9ad5430c38e7d31a9296dc880c8dd207cd9f29a0` → `9ad5430c38e7d31a9296dc880c8dd207cd9f29a0` | Identical bytes and mode in staging |
| M | `gateway/run_common.py` | source/config | `e0f9e1e3380254c883e459ce270cb31f5a8f55cd` → `e0f9e1e3380254c883e459ce270cb31f5a8f55cd` | Identical bytes and mode in staging |
| M | `gateway/run_runtime.py` | source/config | `5819841aaaf7f6de843df98c11501ddad22a3475` → `5819841aaaf7f6de843df98c11501ddad22a3475` | Identical bytes and mode in staging |
| M | `gateway/run_runtime_init.py` | source/config | `2c7de642f4e36b038066caad11c3f24560267cf9` → `2c7de642f4e36b038066caad11c3f24560267cf9` | Identical bytes and mode in staging |
| M | `gateway/run_startup.py` | source/config | `f354b69d4310a8263dedf62769be9561c538fc96` → `f354b69d4310a8263dedf62769be9561c538fc96` | Identical bytes and mode in staging |
| M | `gateway/runtime_bootstrap.py` | source/config | `8460dfa9fc5df4cc72efbce0b36b36915213157b` → `8460dfa9fc5df4cc72efbce0b36b36915213157b` | Identical bytes and mode in staging |
| M | `gateway/session.py` | source/config | `14afb0d3fe9dc4e6b869c74dbe2f440a36b84d13` → `14afb0d3fe9dc4e6b869c74dbe2f440a36b84d13` | Identical bytes and mode in staging |
| M | `gateway/session_authorities.py` | source/config | `8632f6044462b4c5bd90e756c3c2053525d75923` → `8632f6044462b4c5bd90e756c3c2053525d75923` | Identical bytes and mode in staging |
| M | `gateway/session_authority.py` | source/config | `081d4cfa01b61218fb7790ab0d6e2c4cc0aff1fe` → `081d4cfa01b61218fb7790ab0d6e2c4cc0aff1fe` | Identical bytes and mode in staging |
| M | `gateway/session_local_recovery.py` | source/config | `9b341442c19370c6ad81a5b4479e0beba02e66bf` → `9b341442c19370c6ad81a5b4479e0beba02e66bf` | Identical bytes and mode in staging |
| M | `gateway/session_results.py` | source/config | `d3e0b696af312ffc01ec84c21696937db130fea1` → `d3e0b696af312ffc01ec84c21696937db130fea1` | Identical bytes and mode in staging |
| M | `gateway/session_settlement_recovery.py` | source/config | `6e971627f48476be9a3c2ef7aad5c95ca27000f1` → `6e971627f48476be9a3c2ef7aad5c95ca27000f1` | Identical bytes and mode in staging |
| M | `gateway/session_transcript.py` | source/config | `0030aeb21f3c4a78be386ae2a1e37c321b120d1a` → `0030aeb21f3c4a78be386ae2a1e37c321b120d1a` | Identical bytes and mode in staging |
| M | `hermes_cli/dashboard_auth/native_http.py` | source/config | `f67894bb43267c972bff11b453a4a3573d3d860b` → `f67894bb43267c972bff11b453a4a3573d3d860b` | Identical bytes and mode in staging |
| M | `persistence/authority/admissions.py` | source/config | `1ae90420f9f57d0b8d968ae9c477feabbfd938cd` → `1ae90420f9f57d0b8d968ae9c477feabbfd938cd` | Identical bytes and mode in staging |
| M | `persistence/sqlite/authority/_admission_store.py` | source/config | `932d2e37242c38049aa426f357dd0e7840dec759` → `932d2e37242c38049aa426f357dd0e7840dec759` | Identical bytes and mode in staging |
| M | `persistence/sqlite/authority/admissions.py` | source/config | `88336326108b16894234c3e43070e7229d197b90` → `88336326108b16894234c3e43070e7229d197b90` | Identical bytes and mode in staging |
| A | `tests/gateway/test_admitted_gateway_construction.py` | test/fixture | `3a8329acc8b8c6054db44aa0b4927de01c187af6` → `3a8329acc8b8c6054db44aa0b4927de01c187af6` | Identical bytes and mode in staging |
| M | `tests/gateway/test_runtime_bootstrap.py` | test/fixture | `845754be856009862e738e75935cac3ec69f8d9d` → `845754be856009862e738e75935cac3ec69f8d9d` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_epoch.py` | test/fixture | `126445df392bbd24bd5f7494a9e56a6ef27dd8d5` → `126445df392bbd24bd5f7494a9e56a6ef27dd8d5` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_gateway.py` | test/fixture | `89af78ee05bb5cc129ad23f0daff473dd477a8af` → `89af78ee05bb5cc129ad23f0daff473dd477a8af` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_listener_offer.py` | test/fixture | `741a12ce548a8286aef2c066d823a39ab2a2f5c6` → `741a12ce548a8286aef2c066d823a39ab2a2f5c6` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_network_evidence.py` | test/fixture | `566c49b242b9623f135a26cde7cc197a1742e760` → `17801321174f1e8998e11a143ca272724425bb09` | Later staging revision. Original preserved by tag. |
| A | `tests/test_elnox_windows_provider.py` | test/fixture | `b06741d4fec2e9067d74ac67f76b13a594af8ddf` → `b06741d4fec2e9067d74ac67f76b13a594af8ddf` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_sessions.py` | test/fixture | `82d16f1d38d28d9e46a824bb11922e6162761c4a` → `a43324099bdb9dec88b95e289f6335e3107f4a29` | Later staging revision. Original preserved by tag. |

</details>

### `integration/rebrand-candidate`

- Annotated tag `archive/2026-12-08/integration/rebrand-candidate` at tag object `bc4095146f1759fc3981d6e2fc9a9591b08518b2` targets `0dfebbb01db03d039ae4b326a734b0e70c27d47f`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `1527b04536eaa252f440ee302a81bc7f6ce59211` and `0dfebbb01db03d039ae4b326a734b0e70c27d47f`.
- Branch-local path inventory starts at `1527b04536eaa252f440ee302a81bc7f6ce59211`. It contains 153 changed paths.
- Keep original tag. Review later file changes listed below.

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| M | `.github/workflows/archive-inputs.yml` | CI/ownership | `693c3ff9197ae5efa622efe84cd7d896bb6148f7` → `693c3ff9197ae5efa622efe84cd7d896bb6148f7` | Identical bytes and mode in staging |
| M | `.github/workflows/bootstrap-installer-build.yml` | CI/ownership | `b11c5fc864f0695b88d7e8f0e7847537b0678dd0` → `b11c5fc864f0695b88d7e8f0e7847537b0678dd0` | Identical bytes and mode in staging |
| M | `.github/workflows/canary-release.yml` | CI/ownership | `dd7227cfbd8d99f3475bc477f490ff0df78f4902` → `dd7227cfbd8d99f3475bc477f490ff0df78f4902` | Identical bytes and mode in staging |
| M | `.github/workflows/deploy-site.yml` | CI/ownership | `51090d9438ae76553b52d3e3b552e858a97f8675` → `51090d9438ae76553b52d3e3b552e858a97f8675` | Identical bytes and mode in staging |
| M | `.github/workflows/desktop-bundled-release.yml` | CI/ownership | `df94f99aa0b1362dcd213407106ec2c401113ab9` → `df94f99aa0b1362dcd213407106ec2c401113ab9` | Identical bytes and mode in staging |
| M | `.github/workflows/docker.yml` | CI/ownership | `e05af15f965d387d0c9417578f8bd1836cf435d8` → `e05af15f965d387d0c9417578f8bd1836cf435d8` | Identical bytes and mode in staging |
| A | `.github/workflows/elnox-desktop-rehearsal.yml` | CI/ownership | `c840f1b7c97ae313cb0f224ec523d1590a1950e5` → `fe6a7df699a171faa0e1b34f9d34e48689b438c9` | Identical bytes and mode in engineering archive |
| M | `.github/workflows/elnox-native-acceptance.yml` | CI/ownership | `18d73e0818fc973ecb6164f7b025fed1fc08231f` → `18d73e0818fc973ecb6164f7b025fed1fc08231f` | Identical bytes and mode in staging |
| A | `.github/workflows/elnox-runtime-rehearsal.yml` | CI/ownership | `8537ba89858fdf2d7dfbea614dae4ffd43773940` → `58232fef7190b0d94ac3ad0ea46f8607174a910d` | Identical bytes and mode in engineering archive |
| A | `.github/workflows/elnox-source-distribution.yml` | CI/ownership | `93416a50b1bf754da13ba4f70bcb8b753a5f12ed` → `5a7778eef9c0445258532186213488c22523f0e2` | Identical bytes and mode in engineering archive |
| A | `.github/workflows/elnox-sqlite-abi.yml` | CI/ownership | `8f5998225e46149f57c8c8bcb48408356a5d2d62` → `42e1b21d48023cdb0400df31bd7b7399c3cf38b2` | Identical bytes and mode in engineering archive |
| M | `.github/workflows/elnox-windows-receipt.yml` | CI/ownership | `dfebf0fa1719f8e56bc89ac5b4531aaeb05a712c` → `dfebf0fa1719f8e56bc89ac5b4531aaeb05a712c` | Identical bytes and mode in staging |
| M | `.github/workflows/stable-release-publication.yml` | CI/ownership | `5cd9cf8c17eb018da8d06b7712f8150e83a696a8` → `5cd9cf8c17eb018da8d06b7712f8150e83a696a8` | Identical bytes and mode in staging |
| M | `.github/workflows/stable-release.yml` | CI/ownership | `eadead405857a94a58624dbb86ad79cd0f6c334f` → `eadead405857a94a58624dbb86ad79cd0f6c334f` | Identical bytes and mode in staging |
| M | `.github/workflows/termux-verify.yml` | CI/ownership | `a305f50fc8a4ba513d84fa5e25f841773431e797` → `a305f50fc8a4ba513d84fa5e25f841773431e797` | Identical bytes and mode in staging |
| M | `agent/process_bootstrap.py` | source/config | `304e89c31a899491f5eca3e784966a3b0a63f7e2` → `304e89c31a899491f5eca3e784966a3b0a63f7e2` | Identical bytes and mode in staging |
| M | `agent/safe_worker_policy.py` | source/config | `4b56de0529e09af9b2dfbb43b9638e2c2bfa5851` → `4b56de0529e09af9b2dfbb43b9638e2c2bfa5851` | Identical bytes and mode in staging |
| M | `apps/desktop/electron-builder.config.cjs` | source/config | `eeb685068d70d9557f0a4db620dc1280332bca56` → `eeb685068d70d9557f0a4db620dc1280332bca56` | Identical bytes and mode in staging |
| M | `apps/desktop/scripts/run-electron-builder.mjs` | source/config | `a9113eef90297d42fd6a3c7eebfb1936707c3675` → `a9113eef90297d42fd6a3c7eebfb1936707c3675` | Identical bytes and mode in staging |
| M | `apps/desktop/scripts/run-electron-builder.test.mjs` | test/fixture | `f4045a55d73ccbed0508d9724e6a9fd5be935961` → `f4045a55d73ccbed0508d9724e6a9fd5be935961` | Identical bytes and mode in staging |
| M | `docs/internal/BLOCKERS.md` | document/evidence | `599b192f0fbdbffc7312e077b27149332070cf2f` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/BOOTSTRAP_OWNERSHIP.md` | document/evidence | `cc8cfb09fb6c2b6a139ca575068ebd3bbd7257b8` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/COEXISTENCE_EVIDENCE.md` | document/evidence | `d39a871c0b0cf7eb90aed7c87951ec8247ac83bc` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/CONTINUATION.md` | document/evidence | `99499702847a62cecc12ba61d8da5cf2d0cddd07` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/INTEGRATION_READINESS.md` | document/evidence | `23d5b5368c002c79245dd59eb6e89c9a1f9e8e67` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/NEXT_SESSION.md` | document/evidence | `9e8262f7fdde580bb66bc5cd51bb43a00722e40d` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/OWNER_ACTIONS.md` | document/evidence | `124f6bea1af1ec96409e84fed555802753ae5594` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/PROJECT_STATE.md` | document/evidence | `f1c5011a239b479c8f1d2af51180bcad12d4ebea` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/REBRAND_DISTRIBUTION_HANDOFF.md` | document/evidence | `994130c6b0f675ec1504789207363658d2234ec5` → absent | Outside staging. Original preserved by tag. |
| M | `docs/internal/TEST_RESULTS.md` | document/evidence | `b361e64e3cd016c1d988638c8c21894275e63931` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/WINDOWS_CANONICAL_WORKER_REVIEW.md` | document/evidence | `afab1b4a71c989b59e52a3fafc3e3287751f4fb7` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/fixtures/prepare_windows_stock_hermes.ps1` | test/fixture | `2d94b831d3fe81817c783c1a88eeea04014b82c5` → `2d94b831d3fe81817c783c1a88eeea04014b82c5` | Identical bytes and mode in staging |
| M | `docs/internal/fixtures/verify_desktop_window.py` | test/fixture | `639d947313d14b2e377b6ba728f1a0f6acf0647d` → `639d947313d14b2e377b6ba728f1a0f6acf0647d` | Identical bytes and mode in staging |
| M | `docs/internal/fixtures/verify_macos_admission.py` | test/fixture | `3eec4a9ca952cf4739eea8ac558fd6eaae8c9427` → `3eec4a9ca952cf4739eea8ac558fd6eaae8c9427` | Identical bytes and mode in staging |
| M | `docs/internal/fixtures/verify_windows_admission.py` | test/fixture | `140b752da021c1b568d70f6d8e7f1a35426c89a2` → `140b752da021c1b568d70f6d8e7f1a35426c89a2` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_asgi_probe.py` | test/fixture | `142b54317a2f0c7daf48fd93bf271437cb216bcf` → `142b54317a2f0c7daf48fd93bf271437cb216bcf` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_canonical_store.py` | test/fixture | `ea607805072865b387126f3f9787834073f76823` → `ea607805072865b387126f3f9787834073f76823` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_confinement.c` | test/fixture | `9a4bd0aa47b6f1cd93d69d4219402423dac3ec3b` → `9a4bd0aa47b6f1cd93d69d4219402423dac3ec3b` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_diagnostic_socket.py` | test/fixture | `316532cf69427fd95f3422168dc7b36a4276c1b8` → `316532cf69427fd95f3422168dc7b36a4276c1b8` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_gateway_runtime_sources.txt` | test/fixture | `774c49859250fd74ab212b5566de3e36ba65ba71` → `774c49859250fd74ab212b5566de3e36ba65ba71` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_iocp_probe.py` | test/fixture | `1711fe0a3337a09276ebbd77cdb6fc1855e7efe8` → `1711fe0a3337a09276ebbd77cdb6fc1855e7efe8` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_listener_probe.py` | test/fixture | `6efed0cc3219c404853c4df764830800f4a45220` → `6efed0cc3219c404853c4df764830800f4a45220` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_live_coexistence.py` | test/fixture | `19b268f4853ee03f7c89bbf26c66c552a58f042c` → `19b268f4853ee03f7c89bbf26c66c552a58f042c` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_maintenance_cases.py` | test/fixture | `8a2899c7eddcde28c81364ab403df81a556f5d9f` → `8a2899c7eddcde28c81364ab403df81a556f5d9f` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_network_evidence.py` | test/fixture | `58ae78999d77543d938b43566883c71837574df5` → `58ae78999d77543d938b43566883c71837574df5` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_runtime_probe.py` | test/fixture | `9acd538e632fe280e124b0548ae5e7d09324b314` → `9acd538e632fe280e124b0548ae5e7d09324b314` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_stock_hermes.py` | test/fixture | `cb3f010f15b84c038dc88d0622912c8b52faa862` → `cb3f010f15b84c038dc88d0622912c8b52faa862` | Identical bytes and mode in staging |
| M | `elnox_bootstrap.py` | source/config | `d95b8a97daeb5ae302d34fbf833e8ff79f674e4d` → `d95b8a97daeb5ae302d34fbf833e8ff79f674e4d` | Identical bytes and mode in staging |
| A | `elnox_windows_epoch.py` | source/config | `ce405afe878a93b420dbf0913f83892cbd99c09c` → `ce405afe878a93b420dbf0913f83892cbd99c09c` | Identical bytes and mode in staging |
| M | `elnox_windows_gateway.py` | source/config | `7ba8890662493dc3c0728945d3c7e7b7414118e9` → `7ba8890662493dc3c0728945d3c7e7b7414118e9` | Identical bytes and mode in staging |
| A | `elnox_windows_provider.py` | source/config | `8ee208260667713f721e6418304d69ef96034438` → `8ee208260667713f721e6418304d69ef96034438` | Identical bytes and mode in staging |
| A | `elnox_windows_session_owner.py` | source/config | `7b79022aff8d0872b3f4999b43085617f0c78741` → `7b79022aff8d0872b3f4999b43085617f0c78741` | Identical bytes and mode in staging |
| A | `elnox_windows_session_wire.py` | source/config | `fca7b700a3b9e097a473a7413a2e18dddc764496` → `fca7b700a3b9e097a473a7413a2e18dddc764496` | Identical bytes and mode in staging |
| M | `elnox_windows_store.py` | source/config | `8c0d2c502f0a56ba91ff8a2b79c10bbee5836757` → `8c0d2c502f0a56ba91ff8a2b79c10bbee5836757` | Identical bytes and mode in staging |
| M | `gateway/run.py` | source/config | `9ad5430c38e7d31a9296dc880c8dd207cd9f29a0` → `9ad5430c38e7d31a9296dc880c8dd207cd9f29a0` | Identical bytes and mode in staging |
| M | `gateway/run_common.py` | source/config | `e0f9e1e3380254c883e459ce270cb31f5a8f55cd` → `e0f9e1e3380254c883e459ce270cb31f5a8f55cd` | Identical bytes and mode in staging |
| M | `gateway/run_runtime.py` | source/config | `5819841aaaf7f6de843df98c11501ddad22a3475` → `5819841aaaf7f6de843df98c11501ddad22a3475` | Identical bytes and mode in staging |
| M | `gateway/run_runtime_init.py` | source/config | `2c7de642f4e36b038066caad11c3f24560267cf9` → `2c7de642f4e36b038066caad11c3f24560267cf9` | Identical bytes and mode in staging |
| M | `gateway/run_startup.py` | source/config | `f354b69d4310a8263dedf62769be9561c538fc96` → `f354b69d4310a8263dedf62769be9561c538fc96` | Identical bytes and mode in staging |
| M | `gateway/runtime_bootstrap.py` | source/config | `8460dfa9fc5df4cc72efbce0b36b36915213157b` → `8460dfa9fc5df4cc72efbce0b36b36915213157b` | Identical bytes and mode in staging |
| M | `gateway/session.py` | source/config | `14afb0d3fe9dc4e6b869c74dbe2f440a36b84d13` → `14afb0d3fe9dc4e6b869c74dbe2f440a36b84d13` | Identical bytes and mode in staging |
| M | `gateway/session_authorities.py` | source/config | `8632f6044462b4c5bd90e756c3c2053525d75923` → `8632f6044462b4c5bd90e756c3c2053525d75923` | Identical bytes and mode in staging |
| M | `gateway/session_authority.py` | source/config | `081d4cfa01b61218fb7790ab0d6e2c4cc0aff1fe` → `081d4cfa01b61218fb7790ab0d6e2c4cc0aff1fe` | Identical bytes and mode in staging |
| M | `gateway/session_local_recovery.py` | source/config | `9b341442c19370c6ad81a5b4479e0beba02e66bf` → `9b341442c19370c6ad81a5b4479e0beba02e66bf` | Identical bytes and mode in staging |
| M | `gateway/session_results.py` | source/config | `d3e0b696af312ffc01ec84c21696937db130fea1` → `d3e0b696af312ffc01ec84c21696937db130fea1` | Identical bytes and mode in staging |
| M | `gateway/session_settlement_recovery.py` | source/config | `6e971627f48476be9a3c2ef7aad5c95ca27000f1` → `6e971627f48476be9a3c2ef7aad5c95ca27000f1` | Identical bytes and mode in staging |
| M | `gateway/session_transcript.py` | source/config | `0030aeb21f3c4a78be386ae2a1e37c321b120d1a` → `0030aeb21f3c4a78be386ae2a1e37c321b120d1a` | Identical bytes and mode in staging |
| M | `hermes_cli/dashboard_auth/native_http.py` | source/config | `f67894bb43267c972bff11b453a4a3573d3d860b` → `f67894bb43267c972bff11b453a4a3573d3d860b` | Identical bytes and mode in staging |
| M | `hermes_cli/source_check.py` | source/config | `d87e506a3af6f1657c11ffe6e614dac5b5476555` → `d87e506a3af6f1657c11ffe6e614dac5b5476555` | Identical bytes and mode in staging |
| M | `hermes_cli/steward.py` | source/config | `036060a1f40dc55310474aee4e07a6a38af6b4da` → `036060a1f40dc55310474aee4e07a6a38af6b4da` | Identical bytes and mode in staging |
| M | `hermes_cli/update_cmd.py` | source/config | `aadd811658c38faf9af2482a5957fbc2a23664d0` → `aadd811658c38faf9af2482a5957fbc2a23664d0` | Identical bytes and mode in staging |
| M | `hermes_cli/update_contract.py` | source/config | `4aaa4cbd469977e0dd0f7e7f664a97fa98a8ac31` → `4aaa4cbd469977e0dd0f7e7f664a97fa98a8ac31` | Identical bytes and mode in staging |
| M | `hermes_cli/update_owning_install.py` | source/config | `b111ef2779337b3b0e5c9562c78194d08e73877b` → `b111ef2779337b3b0e5c9562c78194d08e73877b` | Identical bytes and mode in staging |
| M | `persistence/authority/admissions.py` | source/config | `1ae90420f9f57d0b8d968ae9c477feabbfd938cd` → `1ae90420f9f57d0b8d968ae9c477feabbfd938cd` | Identical bytes and mode in staging |
| M | `persistence/sqlite/_holder.py` | source/config | `5d0ae1272a1304b6d0fa402fc2ce1494f599a48d` → `5d0ae1272a1304b6d0fa402fc2ce1494f599a48d` | Identical bytes and mode in staging |
| M | `persistence/sqlite/admin/_backup.py` | source/config | `257c6911166e7c0de117b0416d756d0a60a599a1` → `257c6911166e7c0de117b0416d756d0a60a599a1` | Identical bytes and mode in staging |
| A | `persistence/sqlite/admin/_windows_maintenance.py` | source/config | `0666e00043c0ab5dce4ccff43ae9a2fb1d2179a6` → `0666e00043c0ab5dce4ccff43ae9a2fb1d2179a6` | Identical bytes and mode in staging |
| M | `persistence/sqlite/authority/_admission_store.py` | source/config | `932d2e37242c38049aa426f357dd0e7840dec759` → `932d2e37242c38049aa426f357dd0e7840dec759` | Identical bytes and mode in staging |
| M | `persistence/sqlite/authority/admissions.py` | source/config | `88336326108b16894234c3e43070e7229d197b90` → `88336326108b16894234c3e43070e7229d197b90` | Identical bytes and mode in staging |
| M | `persistence_assembly.py` | source/config | `40efc84425a5f0fd04d52d10169998f400abcfbf` → `40efc84425a5f0fd04d52d10169998f400abcfbf` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/__init__.py` | source/config | `8ef28afc23df3012057bd8f3b6c65f972a652547` → `8ef28afc23df3012057bd8f3b6c65f972a652547` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/application.py` | source/config | `4e804163f21fb5fbe80d7dae976136b776dd37f5` → `358787ea629438f723a9631f6e6ee4e802654a62` | Later staging revision. Original preserved by tag. |
| A | `scripts/elnox_desktop_dist/asar.py` | source/config | `228464be800c36328c55a6fe98b06c00ab42cb25` → `228464be800c36328c55a6fe98b06c00ab42cb25` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/candidate.py` | source/config | `f1f585762e385912fe2f97f9d74143df1daccced` → `715933cc8b0a432fa0b5b6571f1fa6e0a5038fc8` | Later staging revision. Original preserved by tag. |
| A | `scripts/elnox_desktop_dist/electron.py` | source/config | `51ab5025f8ebf3d79771ef6bebe4bb02684cea0d` → `51ab5025f8ebf3d79771ef6bebe4bb02684cea0d` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/feed.py` | source/config | `fb027a0da03f3666de535e4a0bf68076adfd9261` → `fb027a0da03f3666de535e4a0bf68076adfd9261` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/identity.py` | source/config | `280df8330d0c64069ab0b783cdef221f3d0f7cd2` → `280df8330d0c64069ab0b783cdef221f3d0f7cd2` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/inputs.py` | source/config | `8fb1ca58069e2377dcdc63d7a75d2c924f76e4c9` → `8fb1ca58069e2377dcdc63d7a75d2c924f76e4c9` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/layout.py` | source/config | `ac9f91dd03c5db2f60bb3c51b04d3acf3e9c9f3d` → `ac9f91dd03c5db2f60bb3c51b04d3acf3e9c9f3d` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/linux_build.py` | source/config | `cd7d9db66c70086ac7796a7d422b2e066190e122` → `cd7d9db66c70086ac7796a7d422b2e066190e122` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/macho.py` | source/config | `c6f4f5a83e2e5648091fb4980668485949b569e1` → `c6f4f5a83e2e5648091fb4980668485949b569e1` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/modules.py` | source/config | `055e999821427500f491d63e3782e3770f9b3ef1` → `055e999821427500f491d63e3782e3770f9b3ef1` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_distribution.py` | source/config | `ee06f33b8032e6eddd396ce685396a0d894253f1` → `939db7d212e1b3487023b2506df2e9beda062728` | Later staging revision. Original preserved by tag. |
| A | `scripts/elnox_desktop_rehearsal.py` | source/config | `83fec8977cf84a3f516cc7aa41f866ed43f0ac08` → `83fec8977cf84a3f516cc7aa41f866ed43f0ac08` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/__init__.py` | source/config | `5b4e90decdf5c1174c6449ac5ee4f21dd9fc5cc2` → `5b4e90decdf5c1174c6449ac5ee4f21dd9fc5cc2` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/identity.py` | source/config | `c9d3cf0a8083bfb8d858f4aedb0533d92a5325b3` → `c9d3cf0a8083bfb8d858f4aedb0533d92a5325b3` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/identity.template.json` | source/config | `801c02e9363daa24eedb4af8e8246899a62ec309` → `801c02e9363daa24eedb4af8e8246899a62ec309` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/native_binary.py` | source/config | `e6a1acd8780aca66057d6ee1f6841af982a043a0` → `26fcf4e8b8319281f82b3fd0b00ec66987e06f95` | Later staging revision. Original preserved by tag. |
| A | `scripts/elnox_dist/native_check.py` | source/config | `9098435f15897065778bc821813f980dc1818407` → `9098435f15897065778bc821813f980dc1818407` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/runtime.py` | source/config | `bd28833b4883156329ce91cfbec4912291daca17` → `bd28833b4883156329ce91cfbec4912291daca17` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/runtime_archive.py` | source/config | `62e9f719bb283f519f7f41b53dcc1529c36f1653` → `f1f46d621aa19274796b37c6b8c25e457ca6e5a4` | Later staging revision. Original preserved by tag. |
| A | `scripts/elnox_dist/runtime_candidate.py` | source/config | `8b0da2fe641f21d3956a761f40a52c8ca1720ec8` → `8b0da2fe641f21d3956a761f40a52c8ca1720ec8` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/runtime_feed.py` | source/config | `6b07e9152c85e0befadfc34a4ce65c4055db6b9b` → `6b07e9152c85e0befadfc34a4ce65c4055db6b9b` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/runtime_inputs.py` | source/config | `c2e72ef73b008391ff301d1fd90be12d6cd4eb23` → `c2e72ef73b008391ff301d1fd90be12d6cd4eb23` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/runtime_payload.py` | source/config | `e6a6dafdc6689e043852c55fd73091cb328d43dc` → `e6a6dafdc6689e043852c55fd73091cb328d43dc` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/source.py` | source/config | `629ad2c49cb724e2e1555003ccfe78796dabb647` → `d772023981ca48d00af1c72a975a7a8a780fee6f` | Later staging revision. Original preserved by tag. |
| A | `scripts/elnox_dist/staging.py` | source/config | `55c53cff5493e8a07895355699ee4f77363f8ae6` → `55c53cff5493e8a07895355699ee4f77363f8ae6` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/upgrade.py` | source/config | `1e4a565016aa7f3ea3c7736abf4915f1efccd66f` → `1e4a565016aa7f3ea3c7736abf4915f1efccd66f` | Identical bytes and mode in staging |
| A | `scripts/elnox_distribution.py` | source/config | `187aebfe08e8c235ec20540f794ddb943b140289` → `167d9a84bdc416128d3a5716a0a4d4a45ff28665` | Later staging revision. Original preserved by tag. |
| A | `scripts/elnox_distribution_acceptance.py` | source/config | `ca4be94fbf9248fc531b0a554cde6c8709784e5b` → `ca4be94fbf9248fc531b0a554cde6c8709784e5b` | Identical bytes and mode in staging |
| A | `scripts/elnox_first_release_inspection.py` | source/config | `46cd95341892236e1e2eb2357daebfce128ca5e3` → `332b18977e48a6eb44e39261d05b5b08b592c5bb` | Later staging revision. Original preserved by tag. |
| A | `scripts/elnox_runtime_distribution.py` | source/config | `ecda599ccfce4177ae6c6debb0b57fd382f45e13` → `ecda599ccfce4177ae6c6debb0b57fd382f45e13` | Identical bytes and mode in staging |
| A | `scripts/elnox_runtime_rehearsal.py` | source/config | `7a46d1c5eac759caaafa339b3908a1f8f8c3191f` → `7a46d1c5eac759caaafa339b3908a1f8f8c3191f` | Identical bytes and mode in staging |
| A | `scripts/elnox_sqlite_candidate.py` | source/config | `6128cd82f8772f2665feba49c7627a790b54a110` → `6128cd82f8772f2665feba49c7627a790b54a110` | Identical bytes and mode in staging |
| A | `scripts/elnox_sqlite_pe.py` | source/config | `95397e79482ff8649e37088f538d2e50360d155d` → `95397e79482ff8649e37088f538d2e50360d155d` | Identical bytes and mode in staging |
| M | `scripts/install-elnox` | source/config | `2412ba3d78cdb8db37d945b01fe8738d65a1d7b9` → `2412ba3d78cdb8db37d945b01fe8738d65a1d7b9` | Identical bytes and mode in staging |
| A | `scripts/install-elnox.cmd` | source/config | `67aa32dea48b08193ef95a722181aa3789148be3` → `67aa32dea48b08193ef95a722181aa3789148be3` | Identical bytes and mode in staging |
| A | `scripts/install-elnox.ps1` | source/config | `2edde4d15d15f6416843f8b793a3ad2e15c6549d` → `2edde4d15d15f6416843f8b793a3ad2e15c6549d` | Identical bytes and mode in staging |
| M | `scripts/install.cmd` | source/config | `2bc205d35bf52c4b094405004ca1225839c31e22` → `2bc205d35bf52c4b094405004ca1225839c31e22` | Identical bytes and mode in staging |
| M | `scripts/install.ps1` | source/config | `24a70e76d0be719d49c0b448a7510ce63dbd4e1d` → `24a70e76d0be719d49c0b448a7510ce63dbd4e1d` | Identical bytes and mode in staging |
| M | `scripts/install.sh` | source/config | `1a072292af736ae6775ceb0a584af59aeae412ed` → `1a072292af736ae6775ceb0a584af59aeae412ed` | Identical bytes and mode in staging |
| M | `scripts/release.py` | source/config | `2168ccd7f303489cd35120a8f8827e3c916d0464` → `2168ccd7f303489cd35120a8f8827e3c916d0464` | Identical bytes and mode in staging |
| M | `scripts/releases/channel_build.py` | source/config | `1bcbb850041175dbee23d9374fa6b2b5ff72103d` → `1bcbb850041175dbee23d9374fa6b2b5ff72103d` | Identical bytes and mode in staging |
| M | `scripts/releases/channel_publish.py` | source/config | `14f2f2b1d620b9236d2db9db42497301433be9f8` → `14f2f2b1d620b9236d2db9db42497301433be9f8` | Identical bytes and mode in staging |
| A | `scripts/releases/distribution_product.py` | source/config | `82b91743842c6c74bb2143085810fc722d22cc8e` → `82b91743842c6c74bb2143085810fc722d22cc8e` | Identical bytes and mode in staging |
| M | `scripts/releases/r2.py` | source/config | `d55a6439d7400df1b6a37eca238e57becd10c5a8` → `d55a6439d7400df1b6a37eca238e57becd10c5a8` | Identical bytes and mode in staging |
| M | `scripts/releases/r2_scope.py` | source/config | `8831ff0c110a1ed43cb1df7e5769e647cf665c68` → `8831ff0c110a1ed43cb1df7e5769e647cf665c68` | Identical bytes and mode in staging |
| A | `tests/gateway/test_admitted_gateway_construction.py` | test/fixture | `3a8329acc8b8c6054db44aa0b4927de01c187af6` → `3a8329acc8b8c6054db44aa0b4927de01c187af6` | Identical bytes and mode in staging |
| M | `tests/gateway/test_runtime_bootstrap.py` | test/fixture | `845754be856009862e738e75935cac3ec69f8d9d` → `845754be856009862e738e75935cac3ec69f8d9d` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_cmd_update_docker.py` | test/fixture | `8771078b02a556c6cd23e7bad41e49ef89b4f953` → `8771078b02a556c6cd23e7bad41e49ef89b4f953` | Identical bytes and mode in staging |
| A | `tests/hermes_cli/test_elnox_update_admission.py` | test/fixture | `719ce33c4894f8bec299024e3f377e988d21a738` → `719ce33c4894f8bec299024e3f377e988d21a738` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_shared_metrics_update_stop_reasons.py` | test/fixture | `880b06ae054a87dbdaac20df818ba05b675a7409` → `880b06ae054a87dbdaac20df818ba05b675a7409` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_update_list_venv_holders.py` | test/fixture | `300e144ace671f44cd664d48e34b6866898095b5` → `300e144ace671f44cd664d48e34b6866898095b5` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_update_receipt.py` | test/fixture | `d488966f0bf5a5148459f8f244ea9cdcbdf34e8d` → `d488966f0bf5a5148459f8f244ea9cdcbdf34e8d` | Identical bytes and mode in staging |
| A | `tests/persistence_sqlite/admin/test_windows_maintenance_fts.py` | test/fixture | `09f2f5cf180facc209c83cca4124be5fedbb1ff8` → `09f2f5cf180facc209c83cca4124be5fedbb1ff8` | Identical bytes and mode in staging |
| M | `tests/persistence_sqlite/core/test_assembly.py` | test/fixture | `4f1deb2ebcbb2fa378b5d39573b0a5c93a3a3798` → `4f1deb2ebcbb2fa378b5d39573b0a5c93a3a3798` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_desktop_distribution.py` | test/fixture | `e4f47fc6c23f95791b271b3752452a4e5dd498ed` → `e4f47fc6c23f95791b271b3752452a4e5dd498ed` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_desktop_layout.py` | test/fixture | `878d6332b0ef0dedbe21c0b870dfbf90c264407d` → `878d6332b0ef0dedbe21c0b870dfbf90c264407d` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_distribution.py` | test/fixture | `ba3949b52060236c9046c40d6a90e252a9e533b2` → `ba3949b52060236c9046c40d6a90e252a9e533b2` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_first_release_inspection.py` | test/fixture | `65a8e728e3a9f5205dfbfc31b525fea8127032a2` → `fe4456a5b0bb90a631952b14acb05c79a75cd743` | Later staging revision. Original preserved by tag. |
| A | `tests/scripts/test_elnox_release_identity.py` | test/fixture | `a58c86fca9ac60f0402da17986cccf226b33ec5a` → `a58c86fca9ac60f0402da17986cccf226b33ec5a` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_runtime_distribution.py` | test/fixture | `3a4a661c5d57c0bb3473cd1131ef4f0ce919a2ea` → `3a4a661c5d57c0bb3473cd1131ef4f0ce919a2ea` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_source_package.py` | test/fixture | `185d78923aa0ed700f9f3e9b15ecdaafc408b7fc` → `185d78923aa0ed700f9f3e9b15ecdaafc408b7fc` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_sqlite_candidate.py` | test/fixture | `19379b8b0fac2417cbd9feffc090eb7499725c65` → `19379b8b0fac2417cbd9feffc090eb7499725c65` | Identical bytes and mode in staging |
| M | `tests/scripts/test_release_channel_build.py` | test/fixture | `909352386290c9dfbbba65f7abbfad91191f7da1` → `909352386290c9dfbbba65f7abbfad91191f7da1` | Identical bytes and mode in staging |
| M | `tests/scripts/test_release_r2.py` | test/fixture | `cbadcf1057d9f370241abfd11011a5c05ca41781` → `cbadcf1057d9f370241abfd11011a5c05ca41781` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_diagnostic_socket.py` | test/fixture | `5fff20d8edf4b948346aa754be7b7c3e3f7f0331` → `5fff20d8edf4b948346aa754be7b7c3e3f7f0331` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_epoch.py` | test/fixture | `126445df392bbd24bd5f7494a9e56a6ef27dd8d5` → `126445df392bbd24bd5f7494a9e56a6ef27dd8d5` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_gateway.py` | test/fixture | `89af78ee05bb5cc129ad23f0daff473dd477a8af` → `89af78ee05bb5cc129ad23f0daff473dd477a8af` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_listener_offer.py` | test/fixture | `741a12ce548a8286aef2c066d823a39ab2a2f5c6` → `741a12ce548a8286aef2c066d823a39ab2a2f5c6` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_network_evidence.py` | test/fixture | `17801321174f1e8998e11a143ca272724425bb09` → `17801321174f1e8998e11a143ca272724425bb09` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_provider.py` | test/fixture | `b06741d4fec2e9067d74ac67f76b13a594af8ddf` → `b06741d4fec2e9067d74ac67f76b13a594af8ddf` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_sessions.py` | test/fixture | `a43324099bdb9dec88b95e289f6335e3107f4a29` → `a43324099bdb9dec88b95e289f6335e3107f4a29` | Identical bytes and mode in staging |

</details>

### `integration/rebrand-consolidation`

- Annotated tag `archive/2026-12-08/integration/rebrand-consolidation` at tag object `13a773c54e92b72cfe66731ca930e2d1c197cea7` targets `588e8df14fef9122bb0ac6b976a2ada3e3c951b7`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `1527b04536eaa252f440ee302a81bc7f6ce59211` and `588e8df14fef9122bb0ac6b976a2ada3e3c951b7`.
- Branch-local path inventory starts at `1527b04536eaa252f440ee302a81bc7f6ce59211`. It contains 290 changed paths.
- Keep original tag. Review later file changes listed below.

<details>
<summary>Changed paths and Git object evidence</summary>

| Branch delta | Path | Kind | Branch blob → staging blob | Current disposition |
| --- | --- | --- | --- | --- |
| M | `.github/workflows/archive-inputs.yml` | CI/ownership | `693c3ff9197ae5efa622efe84cd7d896bb6148f7` → `693c3ff9197ae5efa622efe84cd7d896bb6148f7` | Identical bytes and mode in staging |
| M | `.github/workflows/bootstrap-installer-build.yml` | CI/ownership | `b11c5fc864f0695b88d7e8f0e7847537b0678dd0` → `b11c5fc864f0695b88d7e8f0e7847537b0678dd0` | Identical bytes and mode in staging |
| M | `.github/workflows/canary-release.yml` | CI/ownership | `dd7227cfbd8d99f3475bc477f490ff0df78f4902` → `dd7227cfbd8d99f3475bc477f490ff0df78f4902` | Identical bytes and mode in staging |
| M | `.github/workflows/deploy-site.yml` | CI/ownership | `51090d9438ae76553b52d3e3b552e858a97f8675` → `51090d9438ae76553b52d3e3b552e858a97f8675` | Identical bytes and mode in staging |
| M | `.github/workflows/desktop-bundled-release.yml` | CI/ownership | `df94f99aa0b1362dcd213407106ec2c401113ab9` → `df94f99aa0b1362dcd213407106ec2c401113ab9` | Identical bytes and mode in staging |
| M | `.github/workflows/docker.yml` | CI/ownership | `e05af15f965d387d0c9417578f8bd1836cf435d8` → `e05af15f965d387d0c9417578f8bd1836cf435d8` | Identical bytes and mode in staging |
| A | `.github/workflows/elnox-desktop-rehearsal.yml` | CI/ownership | `c840f1b7c97ae313cb0f224ec523d1590a1950e5` → `fe6a7df699a171faa0e1b34f9d34e48689b438c9` | Identical bytes and mode in engineering archive |
| A | `.github/workflows/elnox-macos-engine.yml` | CI/ownership | `85b9a8fb4e9e3976631d7cb5fa0353b1014b103a` → `4677b13928711bad77a638da35aec2b8d8d60145` | Identical bytes and mode in engineering archive |
| M | `.github/workflows/elnox-native-acceptance.yml` | CI/ownership | `18d73e0818fc973ecb6164f7b025fed1fc08231f` → `18d73e0818fc973ecb6164f7b025fed1fc08231f` | Identical bytes and mode in staging |
| A | `.github/workflows/elnox-runtime-rehearsal.yml` | CI/ownership | `8537ba89858fdf2d7dfbea614dae4ffd43773940` → `58232fef7190b0d94ac3ad0ea46f8607174a910d` | Identical bytes and mode in engineering archive |
| A | `.github/workflows/elnox-source-distribution.yml` | CI/ownership | `93416a50b1bf754da13ba4f70bcb8b753a5f12ed` → `5a7778eef9c0445258532186213488c22523f0e2` | Identical bytes and mode in engineering archive |
| A | `.github/workflows/elnox-sqlite-abi.yml` | CI/ownership | `8f5998225e46149f57c8c8bcb48408356a5d2d62` → `42e1b21d48023cdb0400df31bd7b7399c3cf38b2` | Identical bytes and mode in engineering archive |
| A | `.github/workflows/elnox-windows-engine.yml` | CI/ownership | `6cf8c8af8c6ee6259701debf4a5a58a7841f4548` → `2a0eaf0ffde48c4fc779f3a59764fe05184c3a4f` | Identical bytes and mode in engineering archive |
| M | `.github/workflows/elnox-windows-receipt.yml` | CI/ownership | `dfebf0fa1719f8e56bc89ac5b4531aaeb05a712c` → `dfebf0fa1719f8e56bc89ac5b4531aaeb05a712c` | Identical bytes and mode in staging |
| M | `.github/workflows/stable-release-publication.yml` | CI/ownership | `5cd9cf8c17eb018da8d06b7712f8150e83a696a8` → `5cd9cf8c17eb018da8d06b7712f8150e83a696a8` | Identical bytes and mode in staging |
| M | `.github/workflows/stable-release.yml` | CI/ownership | `eadead405857a94a58624dbb86ad79cd0f6c334f` → `eadead405857a94a58624dbb86ad79cd0f6c334f` | Identical bytes and mode in staging |
| M | `.github/workflows/termux-verify.yml` | CI/ownership | `a305f50fc8a4ba513d84fa5e25f841773431e797` → `a305f50fc8a4ba513d84fa5e25f841773431e797` | Identical bytes and mode in staging |
| M | `acp_adapter/entry.py` | source/config | `3d6fe1cdacd77a6c1d0f92b85c0331c938b54241` → `3d6fe1cdacd77a6c1d0f92b85c0331c938b54241` | Identical bytes and mode in staging |
| M | `agent/process_bootstrap.py` | source/config | `304e89c31a899491f5eca3e784966a3b0a63f7e2` → `304e89c31a899491f5eca3e784966a3b0a63f7e2` | Identical bytes and mode in staging |
| M | `agent/prompt_builder.py` | source/config | `bb45668882d619180c4589ed29bdf8789d25cd1e` → `bb45668882d619180c4589ed29bdf8789d25cd1e` | Identical bytes and mode in staging |
| M | `agent/safe_worker_policy.py` | source/config | `4b56de0529e09af9b2dfbb43b9638e2c2bfa5851` → `4b56de0529e09af9b2dfbb43b9638e2c2bfa5851` | Identical bytes and mode in staging |
| M | `apps/desktop/electron-builder.config.cjs` | source/config | `eeb685068d70d9557f0a4db620dc1280332bca56` → `eeb685068d70d9557f0a4db620dc1280332bca56` | Identical bytes and mode in staging |
| M | `apps/desktop/scripts/run-electron-builder.mjs` | source/config | `a9113eef90297d42fd6a3c7eebfb1936707c3675` → `a9113eef90297d42fd6a3c7eebfb1936707c3675` | Identical bytes and mode in staging |
| M | `apps/desktop/scripts/run-electron-builder.test.mjs` | test/fixture | `f4045a55d73ccbed0508d9724e6a9fd5be935961` → `f4045a55d73ccbed0508d9724e6a9fd5be935961` | Identical bytes and mode in staging |
| M | `apps/desktop/src/components/assistant-ui/thread/streaming.test.tsx` | test/fixture | `02c82b58a864f580e0f6c4bf97b985e5fcd72526` → `02c82b58a864f580e0f6c4bf97b985e5fcd72526` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ar_boot.ts` | source/config | `5f761d30afa34da3164c5a4e2e31398299f3e492` → `5f761d30afa34da3164c5a4e2e31398299f3e492` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/catalog-completeness.test.ts` | test/fixture | `b6ab4d9764b5e2f702f11ae175302a0742649549` → `b6ab4d9764b5e2f702f11ae175302a0742649549` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/de.ts` | source/config | `9236dc44100478aa1b5ce0871daaa222d61d383e` → `9236dc44100478aa1b5ce0871daaa222d61d383e` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/de_approval.ts` | source/config | `168c6f18e7f44c623231cdc8294dc54486362dff` → `168c6f18e7f44c623231cdc8294dc54486362dff` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/de_clarify.ts` | source/config | `fe116881a9a95c9f7d164ad89c10b704ce42a202` → `fe116881a9a95c9f7d164ad89c10b704ce42a202` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/de_onboarding.ts` | source/config | `1fb6181df9a42ed65a0cbe10c56c05ff42bb7ad3` → `1fb6181df9a42ed65a0cbe10c56c05ff42bb7ad3` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/en.ts` | source/config | `058d4928f114a080f3246ff1d33c86a601173656` → `058d4928f114a080f3246ff1d33c86a601173656` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/en_clarify.ts` | source/config | `91a4708969760caf38d739d2d300e1638d564717` → `91a4708969760caf38d739d2d300e1638d564717` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/en_onboarding.ts` | source/config | `48b15fb3033bb4d95247310413c477eb28dab88d` → `48b15fb3033bb4d95247310413c477eb28dab88d` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/es.ts` | source/config | `e2538d596fc2900c1a691f34eb095de366b3a617` → `e2538d596fc2900c1a691f34eb095de366b3a617` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/es_clarify.ts` | source/config | `0a851f8b5f3856318c78cc0a17accfcea2dd8d0a` → `0a851f8b5f3856318c78cc0a17accfcea2dd8d0a` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/es_onboarding.ts` | source/config | `01ce72222a1ec7ece3964dc0481c5a2ab87bb416` → `01ce72222a1ec7ece3964dc0481c5a2ab87bb416` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/fr.ts` | source/config | `bf7e9a24a9ea59e9b7f1444b6619f7951b67b4ab` → `bf7e9a24a9ea59e9b7f1444b6619f7951b67b4ab` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/fr_approval.ts` | source/config | `e7fa89d82c663ee81d722725c0080f9fd742fc8c` → `e7fa89d82c663ee81d722725c0080f9fd742fc8c` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/fr_clarify.ts` | source/config | `40f43a2a88743dd43b93a85218b59706eba51e94` → `40f43a2a88743dd43b93a85218b59706eba51e94` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/fr_onboarding.ts` | source/config | `2e65cecb6ccac6087c608d513da565361d790bcd` → `2e65cecb6ccac6087c608d513da565361d790bcd` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ja.ts` | source/config | `e40d6c9f60df0beba30a4543c8191073bb312c5f` → `e40d6c9f60df0beba30a4543c8191073bb312c5f` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ja_approval.ts` | source/config | `60fae1c6aa6c63ffb741aa56203e0c998f7e6677` → `60fae1c6aa6c63ffb741aa56203e0c998f7e6677` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ja_clarify.ts` | source/config | `5e1172e295621ca196a2fb89ee0ef974308cf87e` → `5e1172e295621ca196a2fb89ee0ef974308cf87e` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ja_onboarding.ts` | source/config | `48b2466c671ee10b7f09d4324ba098685ff6aba6` → `48b2466c671ee10b7f09d4324ba098685ff6aba6` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ru.ts` | source/config | `f763b0a26077dd5b10e63e787acafe5aeca6095a` → `f763b0a26077dd5b10e63e787acafe5aeca6095a` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ru_approval.ts` | source/config | `59500b51b040f6e795219bf749066196b3d42bd8` → `59500b51b040f6e795219bf749066196b3d42bd8` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ru_clarify.ts` | source/config | `c1f663f9b65254053c6c3f6e638adf5ee307a962` → `c1f663f9b65254053c6c3f6e638adf5ee307a962` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/ru_onboarding.ts` | source/config | `7f85eca66c051629078f11c0c643c58b9b609512` → `7f85eca66c051629078f11c0c643c58b9b609512` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh-hant_assistant.ts` | source/config | `26855cdb2e4c80b8d313e8092504e6d4a1f9ba61` → `26855cdb2e4c80b8d313e8092504e6d4a1f9ba61` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh-hant_boot.ts` | source/config | `fe0341de2e8bc05fd03cbef085cd943551f8bf85` → `fe0341de2e8bc05fd03cbef085cd943551f8bf85` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh-hant_chat.ts` | source/config | `2cbbb1a6e91ec50a10f88d943b0de19dd038957c` → `2cbbb1a6e91ec50a10f88d943b0de19dd038957c` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh.ts` | source/config | `e9d36172d970b4a9b87b1d7251fbe540cc3eda6b` → `e9d36172d970b4a9b87b1d7251fbe540cc3eda6b` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh_approval.ts` | source/config | `c486194eebdedd0b755a287ec0ee9a3d66f2beae` → `c486194eebdedd0b755a287ec0ee9a3d66f2beae` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh_clarify.ts` | source/config | `ff86f2c431cfd00c5a6574337d85afe4365ffcf8` → `ff86f2c431cfd00c5a6574337d85afe4365ffcf8` | Identical bytes and mode in staging |
| M | `apps/desktop/src/i18n/zh_onboarding.ts` | source/config | `4479443e7b8b8c85cb337bc3ebf656dbbd50d775` → `4479443e7b8b8c85cb337bc3ebf656dbbd50d775` | Identical bytes and mode in staging |
| M | `docs/internal/BLOCKERS.md` | document/evidence | `599b192f0fbdbffc7312e077b27149332070cf2f` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/BOOTSTRAP_OWNERSHIP.md` | document/evidence | `cc8cfb09fb6c2b6a139ca575068ebd3bbd7257b8` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/COEXISTENCE_EVIDENCE.md` | document/evidence | `d39a871c0b0cf7eb90aed7c87951ec8247ac83bc` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/CONTINUATION.md` | document/evidence | `99499702847a62cecc12ba61d8da5cf2d0cddd07` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/ELNOX_CONSOLIDATION_REVIEW.md` | document/evidence | `9eccccd066316d4a95e85ad1764ece04d1b5d227` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/ELNOX_ENGINE_PAYLOAD.md` | document/evidence | `8b2f6a425410516bb9f1683babda293a0dde0391` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/ELNOX_MACOS_ENGINE.md` | document/evidence | `aaf0d17ef47228dbb3f9c0dd05adaf8435466ac0` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/ELNOX_PLUGIN_DISTRIBUTION.md` | document/evidence | `97ade63cf4b984c2073e881b0c8709f073712c67` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/ELNOX_REBRAND_FINALIZATION.md` | document/evidence | `34998068e550b26f8b4668269e94fa4f4ffab06d` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/ELNOX_WINDOWS_ENGINE.md` | document/evidence | `d59e54393808570086dac839e5c3d38fe323979f` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/FIRST_RELEASE_DESKTOP_ASSETS.json` | document/evidence | `afd897fe3bf47f51492d9ad2d10b1d194f4d3943` → `afd897fe3bf47f51492d9ad2d10b1d194f4d3943` | Identical bytes and mode in staging |
| A | `docs/internal/FIRST_RELEASE_DESKTOP_ASSETS.md` | document/evidence | `6a6d74d0ff75bf5e1ae21a1a155e466944bb4e6c` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/INTEGRATION_READINESS.md` | document/evidence | `23d5b5368c002c79245dd59eb6e89c9a1f9e8e67` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/NEXT_SESSION.md` | document/evidence | `9e8262f7fdde580bb66bc5cd51bb43a00722e40d` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/OWNER_ACTIONS.md` | document/evidence | `124f6bea1af1ec96409e84fed555802753ae5594` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/PROJECT_STATE.md` | document/evidence | `f1c5011a239b479c8f1d2af51180bcad12d4ebea` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/REBRAND_DISTRIBUTION_HANDOFF.md` | document/evidence | `349309eb01b62c01cec0df1b29f703ab58fbfa14` → absent | Identical bytes and mode in engineering archive |
| M | `docs/internal/TEST_RESULTS.md` | document/evidence | `b361e64e3cd016c1d988638c8c21894275e63931` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/WINDOWS_CANONICAL_WORKER_REVIEW.md` | document/evidence | `afab1b4a71c989b59e52a3fafc3e3287751f4fb7` → absent | Identical bytes and mode in engineering archive |
| A | `docs/internal/first-release-notices/OFL-1.1.txt` | document/evidence | `6fe84ee21ebe5d2b54dc63b53b4d5c404c083409` → `6fe84ee21ebe5d2b54dc63b53b4d5c404c083409` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/codicons-CC-BY-4.0.txt.b64` | document/evidence | `9c5c426e1381149ae6d0d60cc0dc151bd94ba616` → `9c5c426e1381149ae6d0d60cc0dc151bd94ba616` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/codicons-code-MIT.txt.b64` | document/evidence | `9797c417d7b6e2784e06b528b01063743499bb44` → `9797c417d7b6e2784e06b528b01063743499bb44` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/driver-js-CSS-MIT.txt` | document/evidence | `7ceaeef6ddb796075f089375c5953463b0e0db52` → `7ceaeef6ddb796075f089375c5953463b0e0db52` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/font-embedded-attributions.json` | document/evidence | `c964299bae1fa3fbd07a65dc41f40a33846a78d6` → `c964299bae1fa3fbd07a65dc41f40a33846a78d6` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/jetbrains-mono-OFL.txt.b64` | document/evidence | `e6c69c1362bc5624103915cf012eb20ef8bdab86` → `e6c69c1362bc5624103915cf012eb20ef8bdab86` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/katex-code-MIT.txt` | document/evidence | `37c6433e3bedca7a97e08fe35d98582a5f7bac0c` → `37c6433e3bedca7a97e08fe35d98582a5f7bac0c` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/lucide-react-LICENSE.txt` | document/evidence | `322e0d86e5b36cb0adb6f41132c7764b875a6d0a` → `322e0d86e5b36cb0adb6f41132c7764b875a6d0a` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/tailwind-CSS-MIT.txt` | document/evidence | `d6a82290738a9f78946cbcb4594535d6984086dd` → `d6a82290738a9f78946cbcb4594535d6984086dd` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/tw-shimmer-CSS-MIT.txt` | document/evidence | `1be0da052dc2f3add7a56609d310d47c29e2f1bf` → `1be0da052dc2f3add7a56609d310d47c29e2f1bf` | Identical bytes and mode in staging |
| A | `docs/internal/first-release-notices/xterm-CSS-MIT.txt` | document/evidence | `4472336c9f3dee53c82f951cff3d9ddbadc65614` → `4472336c9f3dee53c82f951cff3d9ddbadc65614` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/prepare_windows_stock_hermes.ps1` | test/fixture | `2d94b831d3fe81817c783c1a88eeea04014b82c5` → `2d94b831d3fe81817c783c1a88eeea04014b82c5` | Identical bytes and mode in staging |
| M | `docs/internal/fixtures/verify_desktop_window.py` | test/fixture | `639d947313d14b2e377b6ba728f1a0f6acf0647d` → `639d947313d14b2e377b6ba728f1a0f6acf0647d` | Identical bytes and mode in staging |
| M | `docs/internal/fixtures/verify_macos_admission.py` | test/fixture | `3eec4a9ca952cf4739eea8ac558fd6eaae8c9427` → `3eec4a9ca952cf4739eea8ac558fd6eaae8c9427` | Identical bytes and mode in staging |
| M | `docs/internal/fixtures/verify_windows_admission.py` | test/fixture | `140b752da021c1b568d70f6d8e7f1a35426c89a2` → `140b752da021c1b568d70f6d8e7f1a35426c89a2` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_asgi_probe.py` | test/fixture | `142b54317a2f0c7daf48fd93bf271437cb216bcf` → `142b54317a2f0c7daf48fd93bf271437cb216bcf` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_canonical_store.py` | test/fixture | `ea607805072865b387126f3f9787834073f76823` → `ea607805072865b387126f3f9787834073f76823` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_confinement.c` | test/fixture | `9a4bd0aa47b6f1cd93d69d4219402423dac3ec3b` → `9a4bd0aa47b6f1cd93d69d4219402423dac3ec3b` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_diagnostic_socket.py` | test/fixture | `316532cf69427fd95f3422168dc7b36a4276c1b8` → `316532cf69427fd95f3422168dc7b36a4276c1b8` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_gateway_runtime_sources.txt` | test/fixture | `774c49859250fd74ab212b5566de3e36ba65ba71` → `774c49859250fd74ab212b5566de3e36ba65ba71` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_iocp_probe.py` | test/fixture | `1711fe0a3337a09276ebbd77cdb6fc1855e7efe8` → `1711fe0a3337a09276ebbd77cdb6fc1855e7efe8` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_listener_probe.py` | test/fixture | `6efed0cc3219c404853c4df764830800f4a45220` → `6efed0cc3219c404853c4df764830800f4a45220` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_live_coexistence.py` | test/fixture | `19b268f4853ee03f7c89bbf26c66c552a58f042c` → `19b268f4853ee03f7c89bbf26c66c552a58f042c` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_maintenance_cases.py` | test/fixture | `8a2899c7eddcde28c81364ab403df81a556f5d9f` → `8a2899c7eddcde28c81364ab403df81a556f5d9f` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_network_evidence.py` | test/fixture | `58ae78999d77543d938b43566883c71837574df5` → `58ae78999d77543d938b43566883c71837574df5` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_runtime_probe.py` | test/fixture | `9acd538e632fe280e124b0548ae5e7d09324b314` → `9acd538e632fe280e124b0548ae5e7d09324b314` | Identical bytes and mode in staging |
| A | `docs/internal/fixtures/windows_stock_hermes.py` | test/fixture | `cb3f010f15b84c038dc88d0622912c8b52faa862` → `cb3f010f15b84c038dc88d0622912c8b52faa862` | Identical bytes and mode in staging |
| A | `docs/internal/trace-first-release-stylesheets.mjs` | document/evidence | `4430afdd4cca32f9911b26094ea0e41975e3231f` → `4430afdd4cca32f9911b26094ea0e41975e3231f` | Identical bytes and mode in staging |
| M | `elnox_bootstrap.py` | source/config | `d95b8a97daeb5ae302d34fbf833e8ff79f674e4d` → `d95b8a97daeb5ae302d34fbf833e8ff79f674e4d` | Identical bytes and mode in staging |
| A | `elnox_windows_epoch.py` | source/config | `ce405afe878a93b420dbf0913f83892cbd99c09c` → `ce405afe878a93b420dbf0913f83892cbd99c09c` | Identical bytes and mode in staging |
| M | `elnox_windows_gateway.py` | source/config | `7ba8890662493dc3c0728945d3c7e7b7414118e9` → `7ba8890662493dc3c0728945d3c7e7b7414118e9` | Identical bytes and mode in staging |
| A | `elnox_windows_provider.py` | source/config | `8ee208260667713f721e6418304d69ef96034438` → `8ee208260667713f721e6418304d69ef96034438` | Identical bytes and mode in staging |
| A | `elnox_windows_session_owner.py` | source/config | `7b79022aff8d0872b3f4999b43085617f0c78741` → `7b79022aff8d0872b3f4999b43085617f0c78741` | Identical bytes and mode in staging |
| A | `elnox_windows_session_wire.py` | source/config | `fca7b700a3b9e097a473a7413a2e18dddc764496` → `fca7b700a3b9e097a473a7413a2e18dddc764496` | Identical bytes and mode in staging |
| M | `elnox_windows_store.py` | source/config | `8c0d2c502f0a56ba91ff8a2b79c10bbee5836757` → `8c0d2c502f0a56ba91ff8a2b79c10bbee5836757` | Identical bytes and mode in staging |
| M | `gateway/run.py` | source/config | `9ad5430c38e7d31a9296dc880c8dd207cd9f29a0` → `9ad5430c38e7d31a9296dc880c8dd207cd9f29a0` | Identical bytes and mode in staging |
| M | `gateway/run_common.py` | source/config | `e0f9e1e3380254c883e459ce270cb31f5a8f55cd` → `e0f9e1e3380254c883e459ce270cb31f5a8f55cd` | Identical bytes and mode in staging |
| M | `gateway/run_runtime.py` | source/config | `5819841aaaf7f6de843df98c11501ddad22a3475` → `5819841aaaf7f6de843df98c11501ddad22a3475` | Identical bytes and mode in staging |
| M | `gateway/run_runtime_init.py` | source/config | `2c7de642f4e36b038066caad11c3f24560267cf9` → `2c7de642f4e36b038066caad11c3f24560267cf9` | Identical bytes and mode in staging |
| M | `gateway/run_startup.py` | source/config | `f354b69d4310a8263dedf62769be9561c538fc96` → `f354b69d4310a8263dedf62769be9561c538fc96` | Identical bytes and mode in staging |
| M | `gateway/runtime_bootstrap.py` | source/config | `8460dfa9fc5df4cc72efbce0b36b36915213157b` → `8460dfa9fc5df4cc72efbce0b36b36915213157b` | Identical bytes and mode in staging |
| M | `gateway/session.py` | source/config | `14afb0d3fe9dc4e6b869c74dbe2f440a36b84d13` → `14afb0d3fe9dc4e6b869c74dbe2f440a36b84d13` | Identical bytes and mode in staging |
| M | `gateway/session_authorities.py` | source/config | `8632f6044462b4c5bd90e756c3c2053525d75923` → `8632f6044462b4c5bd90e756c3c2053525d75923` | Identical bytes and mode in staging |
| M | `gateway/session_authority.py` | source/config | `081d4cfa01b61218fb7790ab0d6e2c4cc0aff1fe` → `081d4cfa01b61218fb7790ab0d6e2c4cc0aff1fe` | Identical bytes and mode in staging |
| M | `gateway/session_local_recovery.py` | source/config | `9b341442c19370c6ad81a5b4479e0beba02e66bf` → `9b341442c19370c6ad81a5b4479e0beba02e66bf` | Identical bytes and mode in staging |
| M | `gateway/session_results.py` | source/config | `d3e0b696af312ffc01ec84c21696937db130fea1` → `d3e0b696af312ffc01ec84c21696937db130fea1` | Identical bytes and mode in staging |
| M | `gateway/session_settlement_recovery.py` | source/config | `6e971627f48476be9a3c2ef7aad5c95ca27000f1` → `6e971627f48476be9a3c2ef7aad5c95ca27000f1` | Identical bytes and mode in staging |
| M | `gateway/session_transcript.py` | source/config | `0030aeb21f3c4a78be386ae2a1e37c321b120d1a` → `0030aeb21f3c4a78be386ae2a1e37c321b120d1a` | Identical bytes and mode in staging |
| M | `hermes_cli/_parser.py` | source/config | `38fb050902c21d1b3965f892a57248b54eb6ae31` → `38fb050902c21d1b3965f892a57248b54eb6ae31` | Identical bytes and mode in staging |
| M | `hermes_cli/dashboard_auth/native_http.py` | source/config | `f67894bb43267c972bff11b453a4a3573d3d860b` → `f67894bb43267c972bff11b453a4a3573d3d860b` | Identical bytes and mode in staging |
| M | `hermes_cli/main.py` | source/config | `456e46d610aa9fe7057255f8d037711fe57fc543` → `456e46d610aa9fe7057255f8d037711fe57fc543` | Identical bytes and mode in staging |
| M | `hermes_cli/plugins_cmd_catalog.py` | source/config | `cc124e71fa52c4862f08fdd1fdaa7bd72c562608` → `cc124e71fa52c4862f08fdd1fdaa7bd72c562608` | Identical bytes and mode in staging |
| M | `hermes_cli/plugins_cmd_update_all.py` | source/config | `9ceba6fc8fca2b76ac2df07e593f428a3ba3cf7b` → `9ceba6fc8fca2b76ac2df07e593f428a3ba3cf7b` | Identical bytes and mode in staging |
| M | `hermes_cli/source_check.py` | source/config | `d87e506a3af6f1657c11ffe6e614dac5b5476555` → `d87e506a3af6f1657c11ffe6e614dac5b5476555` | Identical bytes and mode in staging |
| M | `hermes_cli/steward.py` | source/config | `036060a1f40dc55310474aee4e07a6a38af6b4da` → `036060a1f40dc55310474aee4e07a6a38af6b4da` | Identical bytes and mode in staging |
| M | `hermes_cli/update_cmd.py` | source/config | `aadd811658c38faf9af2482a5957fbc2a23664d0` → `aadd811658c38faf9af2482a5957fbc2a23664d0` | Identical bytes and mode in staging |
| M | `hermes_cli/update_contract.py` | source/config | `4aaa4cbd469977e0dd0f7e7f664a97fa98a8ac31` → `4aaa4cbd469977e0dd0f7e7f664a97fa98a8ac31` | Identical bytes and mode in staging |
| M | `hermes_cli/update_owning_install.py` | source/config | `b111ef2779337b3b0e5c9562c78194d08e73877b` → `b111ef2779337b3b0e5c9562c78194d08e73877b` | Identical bytes and mode in staging |
| M | `locales/af.tui.yaml` | source/config | `9e80485483b34ad3fb0b1bf91bd0319934c687d8` → `9e80485483b34ad3fb0b1bf91bd0319934c687d8` | Identical bytes and mode in staging |
| M | `locales/ar.tui.yaml` | source/config | `4f4e926a3753bd0485e3bfded2a9af073bbf3a65` → `4f4e926a3753bd0485e3bfded2a9af073bbf3a65` | Identical bytes and mode in staging |
| M | `locales/de.tui.yaml` | source/config | `d594e56d116f217c3829cb8f5544ebf5756d89aa` → `d594e56d116f217c3829cb8f5544ebf5756d89aa` | Identical bytes and mode in staging |
| M | `locales/es.tui.yaml` | source/config | `9eaf4190bd962b8bda9ef2db3051c24645f78b11` → `9eaf4190bd962b8bda9ef2db3051c24645f78b11` | Identical bytes and mode in staging |
| M | `locales/fr.tui.yaml` | source/config | `d3bfc62b0475584594c46c8ee015c53d8463ddf2` → `d3bfc62b0475584594c46c8ee015c53d8463ddf2` | Identical bytes and mode in staging |
| M | `locales/ga.tui.yaml` | source/config | `4e4001836b1ec1a8e201046759c8b5badb26f1bc` → `4e4001836b1ec1a8e201046759c8b5badb26f1bc` | Identical bytes and mode in staging |
| M | `locales/hu.tui.yaml` | source/config | `e11dcb1531361c0a2528e5d068c7f9326adafda2` → `e11dcb1531361c0a2528e5d068c7f9326adafda2` | Identical bytes and mode in staging |
| M | `locales/it.tui.yaml` | source/config | `47fd1ff19eb16bd451f583651188c036d216dec7` → `47fd1ff19eb16bd451f583651188c036d216dec7` | Identical bytes and mode in staging |
| M | `locales/ja.tui.yaml` | source/config | `a704370375fd01895ee6c37d4569735cc239b0c1` → `a704370375fd01895ee6c37d4569735cc239b0c1` | Identical bytes and mode in staging |
| M | `locales/ko.tui.yaml` | source/config | `2bbca903ca41378b12a620bd819df664886c42f9` → `2bbca903ca41378b12a620bd819df664886c42f9` | Identical bytes and mode in staging |
| M | `locales/pt.tui.yaml` | source/config | `71b92929029c6efa4fda7fcff4d09250fe5628e1` → `71b92929029c6efa4fda7fcff4d09250fe5628e1` | Identical bytes and mode in staging |
| M | `locales/ru.tui.yaml` | source/config | `69db4f9fde27b81f06d073af304b7f29919847a8` → `69db4f9fde27b81f06d073af304b7f29919847a8` | Identical bytes and mode in staging |
| M | `locales/tr.tui.yaml` | source/config | `d34e0e3f274be60a1bcdbb181903a1c9adb27054` → `d34e0e3f274be60a1bcdbb181903a1c9adb27054` | Identical bytes and mode in staging |
| M | `locales/uk.tui.yaml` | source/config | `a51fffaf2b6c718a89223aa4dd261161fed411c5` → `a51fffaf2b6c718a89223aa4dd261161fed411c5` | Identical bytes and mode in staging |
| M | `locales/zh-hant.tui.yaml` | source/config | `934005e0ec0ebc58873193744395383bbd9ec12e` → `934005e0ec0ebc58873193744395383bbd9ec12e` | Identical bytes and mode in staging |
| M | `locales/zh.tui.yaml` | source/config | `df9d23183e002af105b7866036d4ee5c0016bbc3` → `df9d23183e002af105b7866036d4ee5c0016bbc3` | Identical bytes and mode in staging |
| M | `persistence/authority/admissions.py` | source/config | `1ae90420f9f57d0b8d968ae9c477feabbfd938cd` → `1ae90420f9f57d0b8d968ae9c477feabbfd938cd` | Identical bytes and mode in staging |
| M | `persistence/sqlite/_holder.py` | source/config | `5d0ae1272a1304b6d0fa402fc2ce1494f599a48d` → `5d0ae1272a1304b6d0fa402fc2ce1494f599a48d` | Identical bytes and mode in staging |
| M | `persistence/sqlite/admin/_backup.py` | source/config | `257c6911166e7c0de117b0416d756d0a60a599a1` → `257c6911166e7c0de117b0416d756d0a60a599a1` | Identical bytes and mode in staging |
| A | `persistence/sqlite/admin/_windows_maintenance.py` | source/config | `0666e00043c0ab5dce4ccff43ae9a2fb1d2179a6` → `0666e00043c0ab5dce4ccff43ae9a2fb1d2179a6` | Identical bytes and mode in staging |
| M | `persistence/sqlite/authority/_admission_store.py` | source/config | `932d2e37242c38049aa426f357dd0e7840dec759` → `932d2e37242c38049aa426f357dd0e7840dec759` | Identical bytes and mode in staging |
| M | `persistence/sqlite/authority/admissions.py` | source/config | `88336326108b16894234c3e43070e7229d197b90` → `88336326108b16894234c3e43070e7229d197b90` | Identical bytes and mode in staging |
| M | `persistence_assembly.py` | source/config | `40efc84425a5f0fd04d52d10169998f400abcfbf` → `40efc84425a5f0fd04d52d10169998f400abcfbf` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/__init__.py` | source/config | `8ef28afc23df3012057bd8f3b6c65f972a652547` → `8ef28afc23df3012057bd8f3b6c65f972a652547` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/application.py` | source/config | `358787ea629438f723a9631f6e6ee4e802654a62` → `358787ea629438f723a9631f6e6ee4e802654a62` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/asar.py` | source/config | `228464be800c36328c55a6fe98b06c00ab42cb25` → `228464be800c36328c55a6fe98b06c00ab42cb25` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/asset_review.py` | source/config | `19510661db0e824ee3d7cef0896fc7e2e7d4ea10` → `19510661db0e824ee3d7cef0896fc7e2e7d4ea10` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/candidate.py` | source/config | `715933cc8b0a432fa0b5b6571f1fa6e0a5038fc8` → `715933cc8b0a432fa0b5b6571f1fa6e0a5038fc8` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/electron.py` | source/config | `51ab5025f8ebf3d79771ef6bebe4bb02684cea0d` → `51ab5025f8ebf3d79771ef6bebe4bb02684cea0d` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/feed.py` | source/config | `fb027a0da03f3666de535e4a0bf68076adfd9261` → `fb027a0da03f3666de535e4a0bf68076adfd9261` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/identity.py` | source/config | `280df8330d0c64069ab0b783cdef221f3d0f7cd2` → `280df8330d0c64069ab0b783cdef221f3d0f7cd2` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/inputs.py` | source/config | `8fb1ca58069e2377dcdc63d7a75d2c924f76e4c9` → `8fb1ca58069e2377dcdc63d7a75d2c924f76e4c9` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/layout.py` | source/config | `ac9f91dd03c5db2f60bb3c51b04d3acf3e9c9f3d` → `ac9f91dd03c5db2f60bb3c51b04d3acf3e9c9f3d` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/linux_build.py` | source/config | `cd7d9db66c70086ac7796a7d422b2e066190e122` → `cd7d9db66c70086ac7796a7d422b2e066190e122` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/macho.py` | source/config | `c6f4f5a83e2e5648091fb4980668485949b569e1` → `c6f4f5a83e2e5648091fb4980668485949b569e1` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_dist/modules.py` | source/config | `055e999821427500f491d63e3782e3770f9b3ef1` → `055e999821427500f491d63e3782e3770f9b3ef1` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_distribution.py` | source/config | `939db7d212e1b3487023b2506df2e9beda062728` → `939db7d212e1b3487023b2506df2e9beda062728` | Identical bytes and mode in staging |
| A | `scripts/elnox_desktop_rehearsal.py` | source/config | `83fec8977cf84a3f516cc7aa41f866ed43f0ac08` → `83fec8977cf84a3f516cc7aa41f866ed43f0ac08` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/__init__.py` | source/config | `5b4e90decdf5c1174c6449ac5ee4f21dd9fc5cc2` → `5b4e90decdf5c1174c6449ac5ee4f21dd9fc5cc2` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/engine_payload.py` | source/config | `f6ab81d8350e102e166414754221bf764ca01b82` → `f6ab81d8350e102e166414754221bf764ca01b82` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/engine_stamp.py` | source/config | `cff4f41d3d7ba2cfc59d3b165617acf0ef139b92` → `cff4f41d3d7ba2cfc59d3b165617acf0ef139b92` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/identity.py` | source/config | `c9d3cf0a8083bfb8d858f4aedb0533d92a5325b3` → `c9d3cf0a8083bfb8d858f4aedb0533d92a5325b3` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/identity.template.json` | source/config | `801c02e9363daa24eedb4af8e8246899a62ec309` → `801c02e9363daa24eedb4af8e8246899a62ec309` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/native_binary.py` | source/config | `26fcf4e8b8319281f82b3fd0b00ec66987e06f95` → `26fcf4e8b8319281f82b3fd0b00ec66987e06f95` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/native_check.py` | source/config | `9098435f15897065778bc821813f980dc1818407` → `9098435f15897065778bc821813f980dc1818407` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/runtime.py` | source/config | `bd28833b4883156329ce91cfbec4912291daca17` → `bd28833b4883156329ce91cfbec4912291daca17` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/runtime_archive.py` | source/config | `f1f46d621aa19274796b37c6b8c25e457ca6e5a4` → `f1f46d621aa19274796b37c6b8c25e457ca6e5a4` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/runtime_candidate.py` | source/config | `8b0da2fe641f21d3956a761f40a52c8ca1720ec8` → `8b0da2fe641f21d3956a761f40a52c8ca1720ec8` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/runtime_feed.py` | source/config | `6b07e9152c85e0befadfc34a4ce65c4055db6b9b` → `6b07e9152c85e0befadfc34a4ce65c4055db6b9b` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/runtime_inputs.py` | source/config | `c2e72ef73b008391ff301d1fd90be12d6cd4eb23` → `c2e72ef73b008391ff301d1fd90be12d6cd4eb23` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/runtime_payload.py` | source/config | `e6a6dafdc6689e043852c55fd73091cb328d43dc` → `e6a6dafdc6689e043852c55fd73091cb328d43dc` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/source.py` | source/config | `d772023981ca48d00af1c72a975a7a8a780fee6f` → `d772023981ca48d00af1c72a975a7a8a780fee6f` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/staging.py` | source/config | `55c53cff5493e8a07895355699ee4f77363f8ae6` → `55c53cff5493e8a07895355699ee4f77363f8ae6` | Identical bytes and mode in staging |
| A | `scripts/elnox_dist/upgrade.py` | source/config | `1e4a565016aa7f3ea3c7736abf4915f1efccd66f` → `1e4a565016aa7f3ea3c7736abf4915f1efccd66f` | Identical bytes and mode in staging |
| A | `scripts/elnox_distribution.py` | source/config | `167d9a84bdc416128d3a5716a0a4d4a45ff28665` → `167d9a84bdc416128d3a5716a0a4d4a45ff28665` | Identical bytes and mode in staging |
| A | `scripts/elnox_distribution_acceptance.py` | source/config | `ca4be94fbf9248fc531b0a554cde6c8709784e5b` → `ca4be94fbf9248fc531b0a554cde6c8709784e5b` | Identical bytes and mode in staging |
| A | `scripts/elnox_first_release_inspection.py` | source/config | `332b18977e48a6eb44e39261d05b5b08b592c5bb` → `332b18977e48a6eb44e39261d05b5b08b592c5bb` | Identical bytes and mode in staging |
| A | `scripts/elnox_macengine/darwin-arm64-wheels.json` | source/config | `7b6d1369d7468212ce71b3cba43276552480f1db` → `7b6d1369d7468212ce71b3cba43276552480f1db` | Identical bytes and mode in staging |
| A | `scripts/elnox_macengine/darwin-x64-wheels.json` | source/config | `ab2721a35729a93bd53a909ccaabd6841ea853df` → `ab2721a35729a93bd53a909ccaabd6841ea853df` | Identical bytes and mode in staging |
| A | `scripts/elnox_macengine/lane.py` | source/config | `85ff748a37fce6d0ae5f074e1f8f50e91a906914` → `85ff748a37fce6d0ae5f074e1f8f50e91a906914` | Identical bytes and mode in staging |
| A | `scripts/elnox_macengine/macho.py` | source/config | `b84f3816ffaedfb08c4ccd162b257b7d9f949dc1` → `b84f3816ffaedfb08c4ccd162b257b7d9f949dc1` | Identical bytes and mode in staging |
| A | `scripts/elnox_macengine/native.py` | source/config | `863f8f3e19e003c91bcc554c6ccfa2d1fc7e9edd` → `863f8f3e19e003c91bcc554c6ccfa2d1fc7e9edd` | Identical bytes and mode in staging |
| A | `scripts/elnox_macengine/runtime.py` | source/config | `1643ba1bf1cdfb14f92f7fe51890e6197a8b071a` → `1643ba1bf1cdfb14f92f7fe51890e6197a8b071a` | Identical bytes and mode in staging |
| A | `scripts/elnox_macos_engine.py` | source/config | `8213cf13b22fed6556e5a4f0a4aa6cd8d3415620` → `8213cf13b22fed6556e5a4f0a4aa6cd8d3415620` | Identical bytes and mode in staging |
| A | `scripts/elnox_runtime_distribution.py` | source/config | `ecda599ccfce4177ae6c6debb0b57fd382f45e13` → `ecda599ccfce4177ae6c6debb0b57fd382f45e13` | Identical bytes and mode in staging |
| A | `scripts/elnox_runtime_rehearsal.py` | source/config | `7a46d1c5eac759caaafa339b3908a1f8f8c3191f` → `7a46d1c5eac759caaafa339b3908a1f8f8c3191f` | Identical bytes and mode in staging |
| A | `scripts/elnox_sqlite_candidate.py` | source/config | `6128cd82f8772f2665feba49c7627a790b54a110` → `6128cd82f8772f2665feba49c7627a790b54a110` | Identical bytes and mode in staging |
| A | `scripts/elnox_sqlite_pe.py` | source/config | `95397e79482ff8649e37088f538d2e50360d155d` → `95397e79482ff8649e37088f538d2e50360d155d` | Identical bytes and mode in staging |
| A | `scripts/elnox_windows_engine.py` | source/config | `79e6caa7d5c4e5338f53ee0ddb334920a41d809c` → `79e6caa7d5c4e5338f53ee0ddb334920a41d809c` | Identical bytes and mode in staging |
| A | `scripts/elnox_winengine/acceptance.py` | source/config | `e8e9d7bee44d5f2b1db68fd8dda0cf3299b633fe` → `e8e9d7bee44d5f2b1db68fd8dda0cf3299b633fe` | Identical bytes and mode in staging |
| A | `scripts/elnox_winengine/fixture.json` | source/config | `cbbc912ebca9ea1f4107299c468a08942507e85d` → `cbbc912ebca9ea1f4107299c468a08942507e85d` | Identical bytes and mode in staging |
| A | `scripts/elnox_winengine/lane.py` | source/config | `f407174a154f0136486217594d2d5d1c61e2c059` → `f407174a154f0136486217594d2d5d1c61e2c059` | Identical bytes and mode in staging |
| A | `scripts/elnox_winengine/plugins.py` | source/config | `e25d41b92b1a475f2d5965c042fd3a37ddaf9748` → `e25d41b92b1a475f2d5965c042fd3a37ddaf9748` | Identical bytes and mode in staging |
| A | `scripts/elnox_winengine/runtime.py` | source/config | `a6c29a4a7025fc1be1238f01ba92e29388dfd2fd` → `a6c29a4a7025fc1be1238f01ba92e29388dfd2fd` | Identical bytes and mode in staging |
| A | `scripts/elnox_winengine/wheels.json` | source/config | `fbc8977a6e7ae679fbd8d45c745c08c1efa36dde` → `fbc8977a6e7ae679fbd8d45c745c08c1efa36dde` | Identical bytes and mode in staging |
| M | `scripts/install-elnox` | source/config | `2412ba3d78cdb8db37d945b01fe8738d65a1d7b9` → `2412ba3d78cdb8db37d945b01fe8738d65a1d7b9` | Identical bytes and mode in staging |
| A | `scripts/install-elnox.cmd` | source/config | `67aa32dea48b08193ef95a722181aa3789148be3` → `67aa32dea48b08193ef95a722181aa3789148be3` | Identical bytes and mode in staging |
| A | `scripts/install-elnox.ps1` | source/config | `2edde4d15d15f6416843f8b793a3ad2e15c6549d` → `2edde4d15d15f6416843f8b793a3ad2e15c6549d` | Identical bytes and mode in staging |
| M | `scripts/install.cmd` | source/config | `2bc205d35bf52c4b094405004ca1225839c31e22` → `2bc205d35bf52c4b094405004ca1225839c31e22` | Identical bytes and mode in staging |
| M | `scripts/install.ps1` | source/config | `24a70e76d0be719d49c0b448a7510ce63dbd4e1d` → `24a70e76d0be719d49c0b448a7510ce63dbd4e1d` | Identical bytes and mode in staging |
| M | `scripts/install.sh` | source/config | `1a072292af736ae6775ceb0a584af59aeae412ed` → `1a072292af736ae6775ceb0a584af59aeae412ed` | Identical bytes and mode in staging |
| M | `scripts/release.py` | source/config | `2168ccd7f303489cd35120a8f8827e3c916d0464` → `2168ccd7f303489cd35120a8f8827e3c916d0464` | Identical bytes and mode in staging |
| M | `scripts/releases/channel_build.py` | source/config | `1bcbb850041175dbee23d9374fa6b2b5ff72103d` → `1bcbb850041175dbee23d9374fa6b2b5ff72103d` | Identical bytes and mode in staging |
| M | `scripts/releases/channel_publish.py` | source/config | `14f2f2b1d620b9236d2db9db42497301433be9f8` → `14f2f2b1d620b9236d2db9db42497301433be9f8` | Identical bytes and mode in staging |
| A | `scripts/releases/distribution_product.py` | source/config | `82b91743842c6c74bb2143085810fc722d22cc8e` → `82b91743842c6c74bb2143085810fc722d22cc8e` | Identical bytes and mode in staging |
| M | `scripts/releases/r2.py` | source/config | `d55a6439d7400df1b6a37eca238e57becd10c5a8` → `d55a6439d7400df1b6a37eca238e57becd10c5a8` | Identical bytes and mode in staging |
| M | `scripts/releases/r2_scope.py` | source/config | `8831ff0c110a1ed43cb1df7e5769e647cf665c68` → `8831ff0c110a1ed43cb1df7e5769e647cf665c68` | Identical bytes and mode in staging |
| M | `tests/agent/test_system_prompt.py` | test/fixture | `2420b2c459f12cd13b0ec38ed5966fe32f0c7ed1` → `2420b2c459f12cd13b0ec38ed5966fe32f0c7ed1` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/cli-code.claude.txt` | test/fixture | `5eb62139ce8402b8d363a45c79773d1746afddff` → `5eb62139ce8402b8d363a45c79773d1746afddff` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/cli.claude.txt` | test/fixture | `d402c51c049bd0da9a263a260d2beae5629a4d0b` → `d402c51c049bd0da9a263a260d2beae5629a4d0b` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/cli.gemini.txt` | test/fixture | `bf3ea81dbf33a167e890c2e00422156bca8b1306` → `bf3ea81dbf33a167e890c2e00422156bca8b1306` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/cli.gpt.txt` | test/fixture | `bd5860d460f762cb62f519a9d5774d70384fa262` → `bd5860d460f762cb62f519a9d5774d70384fa262` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/cli.hermes.txt` | test/fixture | `93b804288985094ec398bbabf1a7ddecee3999ed` → `93b804288985094ec398bbabf1a7ddecee3999ed` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/desktop.claude.txt` | test/fixture | `9ff31eb3dff1de732304dcd59aa12476a7f2ae62` → `9ff31eb3dff1de732304dcd59aa12476a7f2ae62` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/discord.claude.txt` | test/fixture | `4aeaba20b475392592a2e9308049c7f0267aaabc` → `4aeaba20b475392592a2e9308049c7f0267aaabc` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/prompts/telegram.claude.txt` | test/fixture | `48c7448c01a495624346793727aa092aa141eef7` → `48c7448c01a495624346793727aa092aa141eef7` | Identical bytes and mode in staging |
| M | `tests/fixtures/prompt_surface/surfaces.json` | test/fixture | `b79d2f483fa61927f24f13091091b7c119ac1c45` → `b79d2f483fa61927f24f13091091b7c119ac1c45` | Identical bytes and mode in staging |
| A | `tests/gateway/test_admitted_gateway_construction.py` | test/fixture | `3a8329acc8b8c6054db44aa0b4927de01c187af6` → `3a8329acc8b8c6054db44aa0b4927de01c187af6` | Identical bytes and mode in staging |
| M | `tests/gateway/test_runtime_bootstrap.py` | test/fixture | `845754be856009862e738e75935cac3ec69f8d9d` → `845754be856009862e738e75935cac3ec69f8d9d` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_cmd_update_docker.py` | test/fixture | `8771078b02a556c6cd23e7bad41e49ef89b4f953` → `8771078b02a556c6cd23e7bad41e49ef89b4f953` | Identical bytes and mode in staging |
| A | `tests/hermes_cli/test_elnox_help_copy.py` | test/fixture | `99954b46d4d305826d12d7c499684d4695604b1c` → `99954b46d4d305826d12d7c499684d4695604b1c` | Identical bytes and mode in staging |
| A | `tests/hermes_cli/test_elnox_update_admission.py` | test/fixture | `719ce33c4894f8bec299024e3f377e988d21a738` → `719ce33c4894f8bec299024e3f377e988d21a738` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_plugins_catalog_requires_hermes.py` | test/fixture | `8519c21f6ad5387a51e2ee199448f4acb6f4756e` → `8519c21f6ad5387a51e2ee199448f4acb6f4756e` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_shared_metrics_update_stop_reasons.py` | test/fixture | `880b06ae054a87dbdaac20df818ba05b675a7409` → `880b06ae054a87dbdaac20df818ba05b675a7409` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_unsupervised_pid1_warning.py` | test/fixture | `83b283d0781a2a5126fe1e355da043a0511daf92` → `83b283d0781a2a5126fe1e355da043a0511daf92` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_update_list_venv_holders.py` | test/fixture | `300e144ace671f44cd664d48e34b6866898095b5` → `300e144ace671f44cd664d48e34b6866898095b5` | Identical bytes and mode in staging |
| M | `tests/hermes_cli/test_update_receipt.py` | test/fixture | `d488966f0bf5a5148459f8f244ea9cdcbdf34e8d` → `d488966f0bf5a5148459f8f244ea9cdcbdf34e8d` | Identical bytes and mode in staging |
| A | `tests/persistence_sqlite/admin/test_windows_maintenance_fts.py` | test/fixture | `09f2f5cf180facc209c83cca4124be5fedbb1ff8` → `09f2f5cf180facc209c83cca4124be5fedbb1ff8` | Identical bytes and mode in staging |
| M | `tests/persistence_sqlite/core/test_assembly.py` | test/fixture | `4f1deb2ebcbb2fa378b5d39573b0a5c93a3a3798` → `4f1deb2ebcbb2fa378b5d39573b0a5c93a3a3798` | Identical bytes and mode in staging |
| M | `tests/scripts/test_bundle_payload.py` | test/fixture | `2a7c911a45eba9641a842374c82454d0479858e7` → `2a7c911a45eba9641a842374c82454d0479858e7` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_desktop_asset_review.py` | test/fixture | `ad8c0244a04776a7bf1761080effad8b651fb560` → `ad8c0244a04776a7bf1761080effad8b651fb560` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_desktop_distribution.py` | test/fixture | `e4f47fc6c23f95791b271b3752452a4e5dd498ed` → `e4f47fc6c23f95791b271b3752452a4e5dd498ed` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_desktop_layout.py` | test/fixture | `878d6332b0ef0dedbe21c0b870dfbf90c264407d` → `878d6332b0ef0dedbe21c0b870dfbf90c264407d` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_distribution.py` | test/fixture | `ba3949b52060236c9046c40d6a90e252a9e533b2` → `ba3949b52060236c9046c40d6a90e252a9e533b2` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_engine_payload.py` | test/fixture | `72650c906572598875e98d44ef6bcce15e12f963` → `72650c906572598875e98d44ef6bcce15e12f963` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_engine_stamp.py` | test/fixture | `3c4177325e7c57ba31957e06242f7f68b4e1f938` → `3c4177325e7c57ba31957e06242f7f68b4e1f938` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_first_release_inspection.py` | test/fixture | `fe4456a5b0bb90a631952b14acb05c79a75cd743` → `fe4456a5b0bb90a631952b14acb05c79a75cd743` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_macos_engine.py` | test/fixture | `ba6dce2ef53b9845cc76c7773ad4cf71ab86db42` → `ba6dce2ef53b9845cc76c7773ad4cf71ab86db42` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_release_identity.py` | test/fixture | `a58c86fca9ac60f0402da17986cccf226b33ec5a` → `a58c86fca9ac60f0402da17986cccf226b33ec5a` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_runtime_distribution.py` | test/fixture | `3a4a661c5d57c0bb3473cd1131ef4f0ce919a2ea` → `3a4a661c5d57c0bb3473cd1131ef4f0ce919a2ea` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_source_package.py` | test/fixture | `185d78923aa0ed700f9f3e9b15ecdaafc408b7fc` → `185d78923aa0ed700f9f3e9b15ecdaafc408b7fc` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_sqlite_candidate.py` | test/fixture | `19379b8b0fac2417cbd9feffc090eb7499725c65` → `19379b8b0fac2417cbd9feffc090eb7499725c65` | Identical bytes and mode in staging |
| A | `tests/scripts/test_elnox_windows_engine.py` | test/fixture | `324c508035a7d770b58e6f2359a85fad7b77ecf0` → `324c508035a7d770b58e6f2359a85fad7b77ecf0` | Identical bytes and mode in staging |
| M | `tests/scripts/test_release_channel_build.py` | test/fixture | `909352386290c9dfbbba65f7abbfad91191f7da1` → `909352386290c9dfbbba65f7abbfad91191f7da1` | Identical bytes and mode in staging |
| M | `tests/scripts/test_release_r2.py` | test/fixture | `cbadcf1057d9f370241abfd11011a5c05ca41781` → `cbadcf1057d9f370241abfd11011a5c05ca41781` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_diagnostic_socket.py` | test/fixture | `5fff20d8edf4b948346aa754be7b7c3e3f7f0331` → `5fff20d8edf4b948346aa754be7b7c3e3f7f0331` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_epoch.py` | test/fixture | `126445df392bbd24bd5f7494a9e56a6ef27dd8d5` → `126445df392bbd24bd5f7494a9e56a6ef27dd8d5` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_gateway.py` | test/fixture | `89af78ee05bb5cc129ad23f0daff473dd477a8af` → `89af78ee05bb5cc129ad23f0daff473dd477a8af` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_listener_offer.py` | test/fixture | `741a12ce548a8286aef2c066d823a39ab2a2f5c6` → `741a12ce548a8286aef2c066d823a39ab2a2f5c6` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_network_evidence.py` | test/fixture | `17801321174f1e8998e11a143ca272724425bb09` → `17801321174f1e8998e11a143ca272724425bb09` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_provider.py` | test/fixture | `b06741d4fec2e9067d74ac67f76b13a594af8ddf` → `b06741d4fec2e9067d74ac67f76b13a594af8ddf` | Identical bytes and mode in staging |
| A | `tests/test_elnox_windows_sessions.py` | test/fixture | `a43324099bdb9dec88b95e289f6335e3107f4a29` → `a43324099bdb9dec88b95e289f6335e3107f4a29` | Identical bytes and mode in staging |
| M | `tests/tui_gateway/test_hud_surface_note.py` | test/fixture | `a8ec62d4f1a037a3e1796f65dfa8fe22546b5508` → `a8ec62d4f1a037a3e1796f65dfa8fe22546b5508` | Identical bytes and mode in staging |
| M | `ui-tui/src/__tests__/userMessages.test.ts` | test/fixture | `7bf35755eaa3ba4235e75f0cf2a1048b5c2f8c84` → `7bf35755eaa3ba4235e75f0cf2a1048b5c2f8c84` | Identical bytes and mode in staging |
| M | `ui-tui/src/__tests__/userMessagesUnavailableMethod.test.ts` | test/fixture | `7a34921baff4b1768996075104c6b9303853396e` → `7a34921baff4b1768996075104c6b9303853396e` | Identical bytes and mode in staging |
| M | `ui-tui/src/i18n/en/userMessages.ts` | source/config | `03b848b52bbd2fb9558efc576f3e53886bc8d756` → `03b848b52bbd2fb9558efc576f3e53886bc8d756` | Identical bytes and mode in staging |
| A | `web/src/components/SharedMetricsConsentBanner.test.tsx` | test/fixture | `36cfcf5afaaf3ecb67c7fc62375147028fa99a0e` → `36cfcf5afaaf3ecb67c7fc62375147028fa99a0e` | Identical bytes and mode in staging |
| M | `web/src/components/SharedMetricsConsentBanner.tsx` | source/config | `6ea0c4482edb28b6e947f7e1bd5afbff5e9d412c` → `6ea0c4482edb28b6e947f7e1bd5afbff5e9d412c` | Identical bytes and mode in staging |
| M | `web/src/i18n/af.ts` | source/config | `b3dfdb15c2eebab57266c8b8ebf42fc1a1cde95c` → `b3dfdb15c2eebab57266c8b8ebf42fc1a1cde95c` | Identical bytes and mode in staging |
| M | `web/src/i18n/ar.ts` | source/config | `5423a5218399d1c498ec149bb0cba5e488977d80` → `5423a5218399d1c498ec149bb0cba5e488977d80` | Identical bytes and mode in staging |
| M | `web/src/i18n/de.ts` | source/config | `d659def521c2cef87c44f3d2ade7274247ded255` → `d659def521c2cef87c44f3d2ade7274247ded255` | Identical bytes and mode in staging |
| M | `web/src/i18n/en.ts` | source/config | `29a09b8d316f4963aed753017bea560f6e0e2445` → `29a09b8d316f4963aed753017bea560f6e0e2445` | Identical bytes and mode in staging |
| M | `web/src/i18n/es.ts` | source/config | `f826ee146ccfd693cdc67ac5b6a01dcb8a0021ee` → `f826ee146ccfd693cdc67ac5b6a01dcb8a0021ee` | Identical bytes and mode in staging |
| M | `web/src/i18n/fr.ts` | source/config | `497f293819d814af9cc96795252d1b7c38406c3c` → `497f293819d814af9cc96795252d1b7c38406c3c` | Identical bytes and mode in staging |
| M | `web/src/i18n/ga.ts` | source/config | `5d4f2806cbb5df3656d519321b5653a47b45b4dd` → `5d4f2806cbb5df3656d519321b5653a47b45b4dd` | Identical bytes and mode in staging |
| M | `web/src/i18n/hu.ts` | source/config | `369c9307937946f6adb4e763a47118779672fcdb` → `369c9307937946f6adb4e763a47118779672fcdb` | Identical bytes and mode in staging |
| M | `web/src/i18n/it.ts` | source/config | `0c302613c652d3a25d8568250e67808b814588ee` → `0c302613c652d3a25d8568250e67808b814588ee` | Identical bytes and mode in staging |
| M | `web/src/i18n/ja.ts` | source/config | `04b97b9c45a52b49c8ed43c25dc90959150d44d6` → `04b97b9c45a52b49c8ed43c25dc90959150d44d6` | Identical bytes and mode in staging |
| M | `web/src/i18n/ko.ts` | source/config | `526854836684f6314e2ac55e2998ddd9b907dbf7` → `526854836684f6314e2ac55e2998ddd9b907dbf7` | Identical bytes and mode in staging |
| M | `web/src/i18n/pt.ts` | source/config | `58e02272a098e6d399c8ccf49c4c94eb78eec0bf` → `58e02272a098e6d399c8ccf49c4c94eb78eec0bf` | Identical bytes and mode in staging |
| M | `web/src/i18n/ru.ts` | source/config | `5a988b5b6d2380e8554d19df4b1ad246daa46fb7` → `5a988b5b6d2380e8554d19df4b1ad246daa46fb7` | Identical bytes and mode in staging |
| M | `web/src/i18n/tr.ts` | source/config | `d6c7a9144f57c86829f0aeef7c45903223f5dc50` → `d6c7a9144f57c86829f0aeef7c45903223f5dc50` | Identical bytes and mode in staging |
| M | `web/src/i18n/uk.ts` | source/config | `a4c65588b5ae9dec63f5b1040ccdf63062127040` → `a4c65588b5ae9dec63f5b1040ccdf63062127040` | Identical bytes and mode in staging |
| M | `web/src/i18n/zh-hant.ts` | source/config | `e8782a4c7b46c4a806e9ae301794f49e3b4b3f66` → `e8782a4c7b46c4a806e9ae301794f49e3b4b3f66` | Identical bytes and mode in staging |
| M | `web/src/i18n/zh.ts` | source/config | `ec553ef8f81b301fdf7886bf4cd2db94781b487f` → `ec553ef8f81b301fdf7886bf4cd2db94781b487f` | Identical bytes and mode in staging |
| M | `web/src/themes/presets.test.ts` | test/fixture | `c8e0b9bfbb0d94bc80d48c36ba1804e215e8ea59` → `c8e0b9bfbb0d94bc80d48c36ba1804e215e8ea59` | Identical bytes and mode in staging |
| M | `web/src/themes/presets.ts` | source/config | `f75a916c48349241f195d1fc952f0805e16688dc` → `f75a916c48349241f195d1fc952f0805e16688dc` | Identical bytes and mode in staging |

</details>

### `main`

- Annotated tag `archive/2026-12-08/main` at tag object `5e7102a899026ba1a77e6696853d294f0408bf7d` targets `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`.
- Merge bases with main, development and consolidation in that order are `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`, `ab23a91c94db9036ee23adf9c9d1e0f4b465730d` and `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`.
- Branch-local path inventory starts at `ab23a91c94db9036ee23adf9c9d1e0f4b465730d`. It contains 0 changed paths.
- Keep original tag. Review later file changes listed below.
