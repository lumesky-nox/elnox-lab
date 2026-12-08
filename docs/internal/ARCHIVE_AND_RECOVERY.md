# Archive and recovery

## Restore points

The [branch ledger](BRANCH_INTEGRATION_LEDGER.md) lists the original 19 branch tips and their exact annotated `archive/2026-12-08/<branch>` tag objects. Matching GitHub's tag and peeled targets verified each pushed ref. Keep the tags even after any separately authorized retirement. No tag protection policy was verified.

The original-ref mirror held 19 heads and 10 pull request refs, including five synthetic merge refs. The bundle includes those 29 refs and 19 annotated tags. `git bundle verify` reported complete history. A separate mirror clone had the identical ref names and object IDs, passed `git fsck --full`, and restored the original main, development and consolidation trees. The bundle is 121,710,965 bytes and has SHA-256 `cc2a92daa2f4110605862dfdd6692072727d499465d8d33646ca6bc451a21d39`.

Use a new directory for recovery.

```sh
sha256sum -c SHA256SUMS --ignore-missing
git clone --mirror elnox-preservation.bundle elnox-restored.git
git -C elnox-restored.git fsck --full
git -C elnox-restored.git rev-parse 'archive/2026-12-08/main^{commit}'
git -C elnox-restored.git rev-parse 'archive/2026-12-08/elnox-development^{commit}'
git -C elnox-restored.git rev-parse 'archive/2026-12-08/integration/rebrand-consolidation^{commit}'
```

Expected original trees, in that order, are `328e29af05601239be877d54ff68f6be6296910c`, `e791e0c6411b75da197ca1d01da1a638c3f2d1fb` and `84230f072a0c8f46d29b8b9526aa7b64980545ac`.

## Archive index

| Evidence | Original revision | Files or recovery path |
| --- | --- | --- |
| Consolidation and engineering records | `588e8df14fef9122bb0ac6b976a2ada3e3c951b7` and the branch tags in the ledger | The original `docs/internal/` contents remain available in this archive and their exact versions by tag. |
| Initial chat surface audit | `6a0ed3332679f8bd5e53531ac6b0c847d6c3cbf2` | Tag `archive/2026-12-08/audit/chat-response-surface`. |
| Chat verification and compatibility | `0b6050b5c82e729690260901959fb89b4af83048` | `CHAT_RESPONSE_SURFACE_AUDIT.md`, `CHAT_RESPONSE_AUDIT_VERIFICATION.md`, `CHAT_UI_COMPATIBILITY_REQUIREMENTS.md`, and the compressed inventory. The tag preserves the original Python fixture-to-inventory checks, renderer test and fixture README exactly. |
| Desktop feature visibility | `a2e392cf5934186c780fc0a1fc556c3c498d2957` | `desktop-ui-audit/` is byte-identical to its branch. It includes the 168-feature inventory, settings reference, state coverage, showcase fixture, two screenshots and adoption plan. |
| Proposed visual system | `f38cb0a6e661fd5702d7c708c0f0642fbfa09e12` | The original `branding/` tree, assets, design previews and review ZIP are recoverable at `archive/2026-12-08/branding/elnox-visual-system`. |

The compressed chat response inventory reconstructs 2,925,088 bytes with SHA-256 `efdea258f466642d5034c893afd30fed6a4a494142a54ea3369bb917b7171ed4`. It matches the original Git blob byte for byte. The reconstructed inventory also passed uniqueness and fixture joins for all 58 fixtures and 108 inventory rows.

```sh
gzip -dc docs/internal/CHAT_RESPONSE_SURFACE_INVENTORY.json.gz > CHAT_RESPONSE_SURFACE_INVENTORY.json
sha256sum CHAT_RESPONSE_SURFACE_INVENTORY.json
git show archive/2026-12-08/audit/chat-response-verification:docs/internal/CHAT_RESPONSE_SURFACE_INVENTORY.json | cmp - CHAT_RESPONSE_SURFACE_INVENTORY.json
```

## Scope and storage

The owner-only workspace download contains verified copies pending transfer to the owner's private durable storage. No external copy was verified during this session. The Git bundle contains Git objects and refs. GitHub conversations, CI artifacts, inaccessible worktrees, secrets and external services require separate recovery. The five Dependabot PR descriptions, issue comments, inline review comments and reviews were exported as 20 JSON records alongside the downloads. The accessible Cloud workspace began without a repository or linked engineer worktrees. The owner and other sessions' local worktrees and unpushed work are unverified.

## Verified hosted evidence downloads

The fifteen ZIPs below matched their GitHub Actions byte counts and SHA-256 digests and passed decompression integrity checks. Their copies are in the owner-only workspace download. The macOS ZIPs also contain identical application bytes at the reviewed pin `3e0db16ef73f236fb03ca2595e5f1f4dea0de0ca`. The nested application archive matched `7cac542de88efb6a03a4c15666d36c4dddc37470c9c24d8fdee90e2d9c808f32` in both downloads. Intel native evidence reports the pinned `cryptography==50.0.2` wheel absent.

| Owner download file | Artifact | Actions run | Run head SHA | Bytes | SHA-256 |
| --- | ---: | --- | --- | ---: | --- |
| `fenko-native.zip` | 15857992265 | [Run 47368817424](https://github.com/lumesky-nox/elnox-lab/actions/runs/47368817424) | `b46839a236d2d3807393f5bf1c4b0ddc9cb573b3` | 37176 | `5f1f43700ce1ca9666a799bf12dfd4d8af886729287f58cffce177ea6dd598d7` |
| `macos-intel.zip` | 15942175857 | [Run 47541524522](https://github.com/lumesky-nox/elnox-lab/actions/runs/47541524522) | `34fcdd21c99944c94addc173cb2ded99d0140555` | 33000196 | `e4d5d90766b0aacdbb16d595b1c9bae304b7a3afae621c1208280fa576fc0171` |
| `macos-arm64.zip` | 15942030795 | [Run 47541524522](https://github.com/lumesky-nox/elnox-lab/actions/runs/47541524522) | `34fcdd21c99944c94addc173cb2ded99d0140555` | 115465509 | `9cf4770e2a6013a1badb56cead5390374302a89ddb60f8010a4171147e148ced` |
| `qualification/15921084810-elnox-sqlite-abi-evidence.zip` | 15921084810 | [Run 47493782381](https://github.com/lumesky-nox/elnox-lab/actions/runs/47493782381) | `9a8d56f506dcf6291725b0a678db5e393249a47d` | 1837 | `a4632b6f32a8690ede3559530d66b81408806d744de9906a6d3487190368f40e` |
| `qualification/15922477920-elnox-runtime-evidence-darwin-x64.zip` | 15922477920 | [Run 47495935929](https://github.com/lumesky-nox/elnox-lab/actions/runs/47495935929) | `e97b172b4172e833ee91ae02f4a40bab882320a8` | 5469 | `330d318dffcc75782f2c9c5d7374362a4bf96f3f84f472b2800635e2f9a63fdb` |
| `qualification/15922642358-elnox-runtime-evidence-win32-x64.zip` | 15922642358 | [Run 47495935929](https://github.com/lumesky-nox/elnox-lab/actions/runs/47495935929) | `e97b172b4172e833ee91ae02f4a40bab882320a8` | 5951 | `ed6ecb0f2c28dbaf8bceba830e43c86c80a2c186fec1232f966aed0de742fcbb` |
| `qualification/15922893322-sandboxed-fenko-chat.zip` | 15922893322 | [Run 47497516430](https://github.com/lumesky-nox/elnox-lab/actions/runs/47497516430) | `ad74dec9855fc0dbc09034a6e96ffb1631dbc5aa` | 39202 | `97ce6ae17320d5f9c3d482f3a1c9879d91d644a0d5e2d0de3ed9a1cc9775f707` |
| `qualification/15922926795-elnox-runtime-evidence-linux-x64.zip` | 15922926795 | [Run 47495935929](https://github.com/lumesky-nox/elnox-lab/actions/runs/47495935929) | `e97b172b4172e833ee91ae02f4a40bab882320a8` | 5464 | `9ddd39b20294c8ba5cde19d2348cc8a1b74bce4778c813f04ef3e77e76039529` |
| `qualification/15923120486-elnox-runtime-evidence-darwin-arm64.zip` | 15923120486 | [Run 47495935929](https://github.com/lumesky-nox/elnox-lab/actions/runs/47495935929) | `e97b172b4172e833ee91ae02f4a40bab882320a8` | 5469 | `4730938dd761715cdf30407bc56325abe413c3f6b2bad36f896e959a71036cad` |
| `qualification/15923165161-elnox-runtime-evidence-linux-arm64.zip` | 15923165161 | [Run 47495935929](https://github.com/lumesky-nox/elnox-lab/actions/runs/47495935929) | `e97b172b4172e833ee91ae02f4a40bab882320a8` | 5465 | `b109ee753e3d7654174b9de865848d836191f021564bc4333f3f33445f4819ce` |
| `qualification/15928569988-elnox-desktop-evidence-linux-x64.zip` | 15928569988 | [Run 47512718158](https://github.com/lumesky-nox/elnox-lab/actions/runs/47512718158) | `9857bb62d353de5d91e3a62d247fa874a754fadd` | 5309 | `22d338c64eb663812856a6103c8633618020158988f60304feb2f81cbeed5b87` |
| `qualification/15929446309-elnox-desktop-evidence-win32-x64.zip` | 15929446309 | [Run 47512718158](https://github.com/lumesky-nox/elnox-lab/actions/runs/47512718158) | `9857bb62d353de5d91e3a62d247fa874a754fadd` | 6092 | `64b3ea5fcba1b0b75ed33cc7d3c2033eac675f98b7660596886e59a716f3d9c5` |
| `qualification/15929451332-elnox-desktop-evidence-darwin-arm64.zip` | 15929451332 | [Run 47512718158](https://github.com/lumesky-nox/elnox-lab/actions/runs/47512718158) | `9857bb62d353de5d91e3a62d247fa874a754fadd` | 6632 | `c41312889ad761ceef1fe5073c1aec909921097a54c58151c6e6de6f7f5bab9a` |
| `qualification/15929716179-elnox-desktop-evidence-darwin-x64.zip` | 15929716179 | [Run 47512718158](https://github.com/lumesky-nox/elnox-lab/actions/runs/47512718158) | `9857bb62d353de5d91e3a62d247fa874a754fadd` | 6640 | `27e25a21a7964972710b3a8449f22629ea956a74d589fe039ea6948c89b9ce99` |
| `qualification/15929760577-elnox-desktop-evidence-linux-arm64.zip` | 15929760577 | [Run 47512718158](https://github.com/lumesky-nox/elnox-lab/actions/runs/47512718158) | `9857bb62d353de5d91e3a62d247fa874a754fadd` | 5310 | `4ef8b6df904e051597a2daff8a6f57b3cfb1e81c30285558dc58fc8f2abf6670` |

The historical Windows x64 engine and the two Windows receipt runs exposed no downloadable artifacts. Their job outcomes remain linked in the consolidation report. The downloaded evidence covers the selected priority and recent qualification runs. Older redundant or expired artifacts remain outside this backup.

## Continuation recovery check

The continuation checked the mounted workspace and its shared download directory.
The original preservation bundle, the previous session's download collection,
and the PR exports were unavailable there. Two diagnostic ZIPs from the earlier
macOS engineering session were present. Both matched the recorded ARM64 and
Intel digests above. The owner still needs a private durable copy of the complete
bundle, the 15 artifact ZIPs and the PR exports. The existing GitHub archive and
annotated tags provide Git recovery independently of that transfer.

All 19 annotated tags and their peeled commit targets remained available. Each
of the 32 narratives removed from staging had the same Git blob in the archive
as in the original consolidation. The compressed chat inventory reproduced the
recorded SHA-256, and the Desktop audit directory matched its reserved tag.
