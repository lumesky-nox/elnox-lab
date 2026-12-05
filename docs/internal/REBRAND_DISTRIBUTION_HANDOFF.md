# elnox installer, updater and distribution handoff

## Windows x64 application runtime

The pinned application at `3e0db16ef73f236fb03ca2595e5f1f4dea0de0ca`
and the `elnox-application-runtime-v1` Windows x64 pairing qualified on
native Windows under a standard user. The runtime uses CPython 3.14.9
(`cp314`), 85 reviewed core wheels and SQLite 3.54.1. The stock Hermes
fixture verifies plugin/profile isolation. Installed plugin dispatch,
receipt admission, WFP and Desktop approval remain separate gates.

| Artifact | ZIP SHA-256 | Manifest SHA-256 |
| --- | --- | --- |
| Application | `7cac542de88efb6a03a4c15666d36c4dddc37470c9c24d8fdee90e2d9c808f32` | `8ead47b94a871c892d09238afee60d4b6819317f51b4a0618f8b7c04b98a69cc` |
| Windows runtime | `1d00c099db769bc6bc83393fdb456d900ad1f491672c8616a54b74c0c20c516b` | `57a820c5eba717d577d7e8af84519df82e829aeab2ab4e6ce76bd82436eaf7f7` |

[Windows qualification, rebuild instructions and integration contract](ELNOX_WINDOWS_ENGINE.md)

## macOS application runtime

Apple Silicon qualified the same pinned application in a complete
`elnox-application-runtime-v1` pairing. Native macOS ran CPython 3.14.9
(`cp314`), all 75 locked wheels, built-in SQLite 3.53.1 and the inherited plugin
CLI. Fenko and Scout stayed isolated and the separate stock Hermes application
and profile retained their file bytes. [ARM64 native job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47541524522/job/145740627670)

| ARM64 runtime identity | SHA-256 |
| --- | --- |
| ZIP | `a4cccef08e251ae6f2791fccd33976e1e886deec1bb0c46a22d87fa83180d27c` |
| Manifest | `d635ec49af27738c61d6b27f54e0748e91d84a350f12ed812cfd4da03509c574` |

Intel qualified the interpreter, its native libraries and SQLite. The offline
resolver confirmed that the exact application lock lacks a macOS x86_64 wheel
for `cryptography==50.0.2`. Intel remains at interpreter preflight until a
compatible dependency input and its pins receive separate review. Main owns
installed-launcher admission and receipt binding. Signing, notarization,
bundle registration and production activation require separate authorization.
[macOS pins, evidence and launcher contract](ELNOX_MACOS_ENGINE.md)

## Complete Python application payload

Distribution started at `e81f6649831048a2a5f612348c1b2449a063075c`.
The new `elnox-engine-payload-v1` packages the inherited application and
full plugin catalog from reviewed source
`3e0db16ef73f236fb03ca2595e5f1f4dea0de0ca` with engine baseline
`0.23.6`. The observed integration head advanced to
`630193229c8ec80c6f0b4e875ea34a6d27164050` during verification. The
artifact retains the specified source pin.

Two builds produced identical ZIP SHA-256
`7cac542de88efb6a03a4c15666d36c4dddc37470c9c24d8fdee90e2d9c808f32`
and manifest SHA-256
`8ead47b94a871c892d09238afee60d4b6819317f51b4a0618f8b7c04b98a69cc`.
Linux x64 CPython 3.14.9 and 75 hash-verified core wheels ran the
inherited plugin CLI outside the checkout. The local lifecycle covered
bundled discovery, exact catalog pins, approval, update, retained
data, default policy, profile isolation and security refusals. Focused
tests passed 211 cases with zero failures. The historical formats
verified and Desktop still reports `missing-required-artifact`.

Alt 1 owns admitted launcher dispatch and generation binding. Intel macOS
dependency completion, native admission, Desktop build approval, signing and
publication remain separate gates.
[Exact package, Linux evidence and integration contract](ELNOX_ENGINE_PAYLOAD.md)

## Plugin distribution and first-install verification

Distribution started at `b170b008e454fd1a949ec3acd95b21938eb6efca`; the
read-only source snapshot used `053d0fbb68449f422c12b9cc450d3824add672cb`.
The installed source preview still exposes a limited launcher and refuses
`elnox plugins`. The pinned diagnostic runtime still verifies as an
interpreter and wheel payload. The partial Desktop candidate remains
`missing-required-artifact`.

The verified sealed-source snapshot retains the plugin loader, bundled
manifests, catalog and removed list. In disposable elnox profile homes,
the inherited manager loaded a bundled plugin, installed an exact catalog
subdirectory pin, required explicit enabling, registered its tool and
applied a reviewed repin. Disable and removal kept the profile database.
Both installation orders and repeat setup preserved independent stock
Hermes file bytes. The isolated Desktop and Webapp installers staged
mixed and official Desktop-only fixtures. [Architecture and exact evidence](ELNOX_PLUGIN_DISTRIBUTION.md)

`stage-engine-stamp` supplies the reviewed Hermes engine `0.23.6` through
the inherited stamp and `requires_hermes` reader. It binds the elnox source
commit, reviewed upstream import and external update stewardship without
changing the current package formats. Stage this input when the approved
full application and startup contract are available. Alt 1 owns the
installed CLI/backend admission and first-run policy route. The Desktop
source owner owns end-to-end plugin UI and bridge acceptance and the
official fixture's upstream root notice preservation. [Integration requirements](ELNOX_PLUGIN_DISTRIBUTION.md#remaining-acceptance-and-ownership)

## Distribution integration compatibility and release gates

This rehearsal used distribution tip
`c000f5f767f3750654d3ba51666bdfaaea97ae25`. The initial read-only integration
base was `9ad390c845157fd5ff17ff8caf6df00468a25950`. The remote advanced during
verification, so the rehearsal was repeated on
`3532c2281e94f91db1cccd8b05f09b53d2bbeedd`. The three missing commits applied
in order to a detached, disposable worktree on both bases. The final rehearsal
tip was `ac209d3cfc19a703d83f435e8deed06ee07fad90`. Git reported zero conflicts.
The resulting file bytes and stable patch IDs matched each original change.

| Distribution commit | Integration status and scope |
| --- | --- |
| `0b440de7970e3cebb28bdb7c8c15bb7a48af0874` | Patch-equivalent to `fc64c8e9` on integration. The original compiled-component inspector and tests are present. |
| `d0831334e27bc1e62a82db960fc8587e9a7ff2ac` | Patch-equivalent to `647e6531` on integration. The first-release packaging blockers are present. |
| `9857bb62d353de5d91e3a62d247fa874a754fadd` | Missing. Adds independent asset-review validation and trust input, optional portable inspection output, tests and asset evidence. |
| `3d3081d2b357dbc4ad6013194354ce1f239fbeab` | Missing. Records compiled Lucide glyph provenance and earlier CI results. |
| `c000f5f767f3750654d3ba51666bdfaaea97ae25` | Missing. Enforces stylesheet contributors, hashes, notice bytes, references and inline assets. Adds the stylesheet trace, notices and clearance records. |

The 22 changed files are exactly the output of
`git diff --name-status d0831334..c000f5f7`. Implementation is confined to
`scripts/elnox_desktop_dist/{application,asset_review,candidate}.py`,
`scripts/elnox_desktop_distribution.py` and `scripts/elnox_first_release_inspection.py`.
The changed tests are `tests/scripts/test_elnox_desktop_asset_review.py`
and `tests/scripts/test_elnox_first_release_inspection.py`. The remaining
files are the internal handoff, asset ledger, review, trace helper and exact notices.
No new Python test or production dependencies are required. The optional
trace helper uses the existing pinned Node and Vite toolchain.

The existing v1 application, trust and candidate formats remain compatible
with the historical partial package. Complete assembly adds an independently
retained `asset_review_sha256` to the trust record and binds the packaged
`asset-review.json` to source revision, tree, platform and selected icon.
The CLI uses `trust-from-git --asset-review-pin` and
`prepare --asset-review`. The app manifest retains its existing shape.
The asset-review validator checks CSS contributors, notice bytes and local
references through the existing verifier. The optional portable inspection
record has its own format. Original raw inspection pins still verify.

### Combined verification and evidence lifetime

134 focused tests passed, zero failed and seven skipped across the seven
asset, source, Desktop, runtime, layout and updater suites. Ruff, undefined
names, Node syntax, whitespace and repository health, blob-size, shim and
line-ending checks passed. The real package's manifest, inventory and
24-component SBOM regenerated byte-identically. The SBOM also validated
against the official CycloneDX 1.5 schema. The Linux x64 node-pty digest
is `98723a6abdfedae1520187404cb59f807b0b087d3d055370d77e7f7c9458b90f`.
No new CI run was needed for this local rehearsal.

| Independently pinned input or result | SHA-256 |
| --- | --- |
| Historical source manifest | `3a3be47fd7c83b5107acb932933af1799b3d6f246c8380638ec7932455f77b0b` |
| Historical Linux x64 runtime manifest | `459d0973b0afe52487f75194e36b1cb5191ea0a4cfc3a6dc417396377e14450c` |
| Historical Desktop trust record | `1e75e666dc5f75e102fc0af5e4923e2b2a878c3bb521af3bc1cc0993e01a6e8d` |
| Historical partial Desktop manifest | `bfe5380664fd663125580c88e24a2babf15e9b8dbe8631d3c8475d114743c959` |
| Historical partial Desktop ZIP | `ba5cfff5884ace98d1269670bdd640b2beaff93dfb0a0ba214cfb8f0f028e65c` |
| Historical raw inspection ASAR | `3d4601298a325fe52b867c84c12b7b8d7bd0fd2597e94214ab8bcca327daee3b` |
| Raw inspection record | `e9c6ecc8a5600a046384e9fe60e1f1069076641f0a397a7f141f7d71f9ea7392` |
| Portable inspection with ASAR evidence | `73f177da571c543dfb61be33281eda20cde070bb01f6851691f7133b57a2d1c6` |
| Existing blocked asset review | `e8c60f9b5c65f3afa71e479d34f47bf6b79a5d996ac74b70b328c0caaf20a3a1` |
| Refreshed integration source-only preview manifest | `eb82f10b86e4bec2934dd1015ec0c0dd024537e38bfb3ce355a95283b5f877e6` |

- The tracked Desktop and shared workspaces, catalog assets, root artwork,
  build tools, lockfiles and package declarations are byte-identical from
  `2fb8154cb828a75e9bfdfe3125fc570ac00ef04c` to the integration base. The
  actual Desktop build-input hash matches the preserved build record
  `d62daa8bfaa0d1bd46c7013bd6bb34fa1faeada404f6ff2d5a7483332247ab4e`.
  The combined verifier checked all eight stylesheet mappings against the
  ASAR, locked upstream inputs and attribution notices. The original build
  remains evidence for its pinned source and tree. Attempting to reuse its
  stamp for the combined revision failed. A future approved application
  needs its own source, build, runtime, receipt and review pins.
- `elnox_windows_store.py` is the only changed curated source ZIP member.
  Both source-only previews verified with their own pins, and the refreshed
  preview refused the historical pin. The refreshed
  store SHA-256 is `f8c2f0a7e9eec847ae9c3ffd87b7f6338ca603d8be033068eace5e954d50510b`.
  The new store's backup path imports
  `persistence.sqlite.admin._backup.copy_wal_snapshot` lazily. The curated
  bootstrap ZIP excludes that module. For future installed Windows backup,
  Alt 1 must identify the reviewed runtime payload that supplies the backup
  dependency and qualify it with the storage and receipt contract. The
  offline integration and source-only preview confer no backup authority.

The historical Desktop package still reports `missing-required-artifact`,
`activation: unavailable` and `signing: unsigned`. Layout and sealing
refused without the approved application, the actual blocked artwork ledger
was refused, and the focused tests checked modified asset and notice pins,
production builder refusal, publication guards and the stock Hermes updater.
The reviewed patch touches no SessionAuthority, GatewayRunner, AppContainer,
SQLite lifecycle, canonical WebSocket, provider broker, credentials or
receipt implementation. Both existing disposable fixture receipts retained
their checksums. Production receipts and native startup were outside the
rehearsal.

### Reviewed integration sequence for Alt 1

On Alt 1's authorized integration checkout, confirm the base is
`3532c2281e94f91db1cccd8b05f09b53d2bbeedd`. If it advanced, repeat the
patch-equivalence and disposable checks. When cleared to integrate, apply
only the three missing commits from this rehearsal in order:

```sh
git cherry-pick -x 9857bb62d353de5d91e3a62d247fa874a754fadd \
  3d3081d2b357dbc4ad6013194354ce1f239fbeab \
  c000f5f767f3750654d3ba51666bdfaaea97ae25
git diff --check 3532c2281e94f91db1cccd8b05f09b53d2bbeedd..HEAD
scripts/run_tests.sh tests/scripts/test_elnox_desktop_asset_review.py \
  tests/scripts/test_elnox_first_release_inspection.py \
  tests/scripts/test_elnox_desktop_layout.py tests/scripts/test_elnox_desktop_distribution.py \
  tests/scripts/test_elnox_runtime_distribution.py tests/scripts/test_elnox_distribution.py \
  tests/hermes_cli/test_elnox_update_admission.py
```

Run `elnox_distribution.py verify` and `elnox_desktop_distribution.py verify`,
`inventory` and `sbom` with trusted `python -I -S -B`, the historical source
and Desktop ZIPs, and their pins above. Expect the partial status, matching
inventory and 24-component SBOM. Keep the full build gated until the source
owner provides rights or authorized replacement bytes for the Apple-touch
icon, both brand marks, wing SVG, catalog and billing artwork and chat
backdrop. The release owner must select platform artwork and record rights
or exclusions for the relevant digest groups. Alt 1 owns the approved
runtime and build enrollment boundary. [Owner decisions](FIRST_RELEASE_DESKTOP_ASSETS.md#artwork-decisions)

## First-release stylesheet attribution and artwork clearance

Distribution started at `3d3081d2b357dbc4ad6013194354ce1f239fbeab`.
The refreshed read-only integration head was
`36479ecdbdc41f5624107f03ae04d76c9e1575ab`. The inspected Linux x64 build
remains at `2fb8154cb828a75e9bfdfe3125fc570ac00ef04c` and its original ASAR
pin is `3d4601298a325fe52b867c84c12b7b8d7bd0fd2597e94214ab8bcca327daee3b`.
All eight stylesheets reproduced exactly in a renderer-only Vite trace.
That replay and the frozen npm tarballs resolve every observed stylesheet
source contributor. Four new exact MIT files cover five package notices
because Tailwind CSS and Tailwind Typography share the same license bytes.
The completed source mapping retains the referenced wing SVG's open rights
decision. [Stylesheet evidence and commands](FIRST_RELEASE_DESKTOP_ASSETS.md#compiled-stylesheet-attribution)

The ledger pin is
`e8c60f9b5c65f3afa71e479d34f47bf6b79a5d996ac74b70b328c0caaf20a3a1`.
Its 23 renderer images classify as four required, nine optional and ten
with no confirmed production reference. The 75 packaging-side inputs
include 71 selected by platform or packaging recipe and four development
or uncertain inputs. This includes the previously unlisted
`apps/desktop/packaging/nous-dmg-2b.tiff`. The 98 paths collapse to 81
digest groups, including 16 duplicate groups covering 33 paths. The
ledger remains blocked with no selected application icon.
[Artwork and owner decision records](FIRST_RELEASE_DESKTOP_ASSETS.json)

The existing asset review now requires complete CSS source attribution,
hashed inputs, exact component/version and notice matches, and reviewed
local CSS reference targets. The application manifest and the independently
pinned asset-review contract remain v1. Synthetic replacement tests refused
the stale application pin, stale asset digest and stale review pin, then
verified the new bytes with independent refreshed pins. Focused local
verification passed 134 tests with seven skips and zero failures. The
unchanged Linux x64 partial package still verifies as
`missing-required-artifact`. This change uses platform-independent
verification, so the native matrix was skipped.

- **Desktop source owner.** Supply rights evidence or authorized replacements
  for the core Apple-touch/brand assets and wing SVG, the catalog and billing
  illustrations, and the optional chat backdrop. Confirm whether the ten
  unreferenced public Hermes files can be excluded. Preserve the inherited
  first-release surfaces and regenerate affected asset and CSS records when
  a source revision or output changes.
- **Release owner.** Select platform icon and installer recipes and record
  each digest group's decision. A Linux-only package can omit Windows and
  macOS artwork. A macOS ZIP can omit both DMG resources. Approve source
  ownership and layer rights for Composer inputs if selecting that target.
  See the review for the installed Dock and dark-variant exclusion scope.
- **Alt 1.** The future authorized build still needs the native startup and
  installed admission contract that binds the source, runtime, application
  and native bytes to the installation receipt. Distribution can qualify
  the replacement inputs against new independent pins once that build and
  the recorded owner decisions are available.

## First-release asset provenance and build integrity

Distribution started at `d0831334e27bc1e62a82db960fc8587e9a7ff2ac`.
The read-only `integration/rebrand-candidate` reference was
`95291efaab7c4aa9e2392b8959e75e7d60a03d29` at review. The already compiled
Linux x64 source remains `2fb8154cb828a75e9bfdfe3125fc570ac00ef04c`, tree
`2d6609bf013723e1317eff5c9a89e77ef5457c2b`. The source comparison found no
changes in Desktop renderer, Electron source, assets, package declaration or
the workspace lock between those integration revisions. The inspection
reused both existing inherited output trees and the restricted bundles.

The pinned ledger records 94 physical renderer assets, one CSS-embedded
font, 74 tracked packaging artwork inputs and exact source, Electron and
third-party notices. KaTeX's 60 font payloads and JetBrains Mono's three
fonts carry OFL 1.1. KaTeX code carries MIT. Codicon's font carries CC BY
4.0 with a separate MIT code notice. Lucide retains ISC and MIT attribution.
That checkpoint recorded blockers on all 23 renderer images, eight
aggregate stylesheets and 74 packaging artwork inputs. The earlier ledger
is `blocked` and its independent pin
`2b157966892d193abbe8f908eee2cfcb1bd12a2d55d214647cffda473e404514`
identifies that evidence only. [Asset review and source-owner corrections](FIRST_RELEASE_DESKTOP_ASSETS.md)

### Portable inspection evidence

Upstream `buildInputs` resolves prepared input paths for the local builder,
and `productCurrent` uses those locations to rehash prepared files for
freshness checks. The compiled main consumes baked stamp content, and the
distribution manifests use artifact hashes and source identity. The raw
inspection also binds `hermes-build.json` and its enclosing ASAR. Preserve
the original build record for local rebuilds and preserve the raw inspection
for byte-level archive verification.

`elnox_first_release_inspection.py --portable-record` emits
`elnox-desktop-portable-inspection-v1`. It verifies the observed raw builder
record and then removes the `path` field from the `icons`, `nativeDeps` and
`stamp` entries in `inputs.prepared`. It preserves those input hashes, the
output and source hashes, source commit/tree, environment, toolchain and
baked stamp clock. The optional normalized ASAR view keeps member count
and unpacked hashes. The raw archive SHA-256 belongs to the original view.
Use the same inspection options on both sides of a comparison.

| Existing Linux x64 input | Inspection SHA-256 |
| --- | --- |
| Original inspection with verified ASAR and original pin | `e9c6ecc8a5600a046384e9fe60e1f1069076641f0a397a7f141f7d71f9ea7392` |
| Normalized record, first and second inherited outputs, same receipt | `3d7a37a11365fe12f3a853dcae8db6c8bda362d79c8c067ceb13908cfb2f616a` |
| Normalized record with a different compiled restricted receipt | `d5db1199bc0c5a3dbad271db18fe6a5a99714692968f915592dd76439b53a568` |
| Normalized view with the original ASAR verified | `73f177da571c543dfb61be33281eda20cde070bb01f6851691f7133b57a2d1c6` |

The two comparable reports were byte-identical. The raw inspection ASAR
still verifies at `3d4601298a325fe52b867c84c12b7b8d7bd0fd2597e94214ab8bcca327daee3b`.
Absolute prepared paths stay in the raw record; toolchain, environment,
stamp clock and embedded installation identities can change the normalized
result. This comparison covers the existing Linux x64 build pair with the
same prepared inputs and compiler setup.

### Application owner and distribution acceptance

1. **Desktop source owner.** Review the HUD title, browser refusal copy,
   gateway diagnostic and fallback branding in the asset review. Supply
   exact authorized artwork and per-target icons or existing approved
   replacements, plus a refreshed notice map for outputs affected by those changes.
   Keep the inherited UI, the `elnox desktop` label and the approved
   roster. The selected source's renderer entry, inherited and restricted
   main/preload hashes, and Linux x64 node-pty digest are listed below.
2. **Alt 1.** Supply the versioned native startup and restricted preload
   contract that opens the inherited interface under installed admission.
   Bind the source and runtime manifest digests, ASAR/main/preload and native
   bytes to the installation identity and receipt generation. Demonstrate
   the admitted launch and canonical gateway through that contract on each
   approved target. The current receipt-bound diagnostic launcher and its
   Fenko-only renderer selection remain diagnostic inputs.
3. **Application owner.** Provide an approved target build with
   `app.asar`, declared `app.asar.unpacked/` files and `desktop-build.json`.
   The ASAR contains a rehearsal-only root `package.json`,
   `dist/index.html` and local renderer entry, `dist/electron-main.mjs`,
   `dist/electron-elnox-chat-preload.cjs`, the platform icon and exact
   notices under `notices/`. Declare source notices and native modules
   including the selected node-pty binding; put native binaries in the
   unpacked tree. `desktop-build.json` uses `schema`, `product`, `target`,
   `source_commit`, `source_tree`, `pnpm_lock_sha256`,
   `desktop_package_sha256`, `electron`, `build_id`, `native`,
   `components` and `platform_icon`. The `native` map gives component,
   origin and SHA-256. Component rows give name, version, origin,
   license, notice path and covered member paths.
4. **Distribution.** Use `seal-app` for the existing v1 structural input
   and independently pin its manifest. Bind an evidence-complete asset
   ledger through `trust-from-git --app-pin … --asset-review-pin …` and
   supply `prepare --app … --asset-review …`. Qualification compares exact
   asset and decoded CSS-inline inventories, member hashes, component
   versions, selected icon and notice bytes against that separate pin.
   Existing v1 package formats and historical partial verification stay
   compatible. Verification evidence leaves owner approval, signing and
   activation gated.
5. **Release owner.** Approve the application revision, asset rights and
   icons, platform/package and publisher identities, version, distribution
   channel, update feed and signing/notarization. The next distribution
   milestone is offline Linux x64 assembly, layout verification and
   installation acceptance after the corresponding build, authorization
   and runtime contract are delivered. Full application assembly remains
   blocked on those handoff inputs.

Focused verification passed 121 tests with seven skips and zero failures,
including 17 independent asset-review checks and the existing layout,
Desktop, source, runtime, updater and release-gate tests. The exact existing
Linux x64 partial package still verifies as `missing-required-artifact`
against its original manifest and trust pins. The production Electron
refusal, stock Hermes publication safeguards and installer/updater behavior
remain covered by the focused suites.

The push-triggered Desktop packaging rehearsal at
`9857bb62d353de5d91e3a62d247fa874a754fadd` passed all five native targets
(Linux x64 and ARM64, Windows x64, macOS x64 and ARM64). Those jobs cover
the existing partial-input qualification and Linux x64 candidate ZIP repeatability.
The focused local tests cover the complete-build asset review using
fixtures. The subsequent handoff update changes only documentation.
[Packaging rehearsal](https://github.com/lumesky-nox/elnox-lab/actions/runs/47512718158)

## First-release source build and packaging readiness

Distribution started at `09b5b83ee9bf16a2a5ad838a21d0ab875906eed2`.
The build used a disposable detached checkout of `integration/rebrand-candidate`
at `2fb8154cb828a75e9bfdfe3125fc570ac00ef04c`, tree
`2d6609bf013723e1317eff5c9a89e77ef5457c2b`. The selected build scope is the
original Hermes-derived interface with elnox branding. The compile used the
tracked Desktop source, tracked icons, Node 26.12.1, pnpm 12.15.0, the frozen
workspace lock and Vite 8.3.4. The lock SHA-256 is
`67c0a15c2eaa014d13ceb3f670ace32bd50604e410d0af4d40969463941bab00` and the
Desktop package declaration SHA-256 is
`9152e0ded53951180a9cfa8ed575c0f730f1f14ea0c97ac6b65d5804165a87c1`.
pnpm checked its supply-chain policy and reused the 1,119 locked packages
with install scripts disabled. The source-development tool compiled normally.
Native staging reported a degraded optional X11 HUD monitor because the
Linux build host lacks `libx11-dev` and `libxi-dev` headers.
[Selected integration ledger](https://github.com/lumesky-nox/elnox-lab/blob/2fb8154cb828a75e9bfdfe3125fc570ac00ef04c/docs/internal/INTEGRATION_READINESS.md)

### Genuine compiled components

The real renderer compiled through the repository's Vite pipeline. Its
manifest links the entry to both `src/main.tsx` and the owned
`src/app/chat/elnox-chat-root.tsx`. Inherited navigation, settings, profile
operations and other original chunks are present in the compiled inventory.
This establishes compilation. Window, settings and profile navigation
acceptance requires the startup contract below.

| Linux x64 output | SHA-256 |
| --- | --- |
| Inherited `dist/index.html` | `c8a11e8296e6e1b65c203b740f6662deeec8e660e664d2bd7a1cb550e6780152` |
| Renderer entry `assets/index-CoD9UXxV.js` | `2d85b1a23f4fe9a84fceba80f2be56f7413a6e28646add30838858a5d67f2421` |
| Inherited `electron-main.mjs` | `57fa0554edbc8f5b053ca28fd9d1aac0843cba2e150ae0a3f1bd9a1ce7fec39c` |
| Inherited `electron-preload.js` | `c433da42d0362976e2b5909d5426805bd9101986d963b6cd249df039c84e80a4` |
| Receipt-bound `electron-main.mjs` | `5bfea57df4178b6244f6e8c46041394688e7be528fafb600d037b99b90cdb1e1` |
| Restricted `electron-elnox-chat-preload.cjs` | `a877288160d954d45132408a58140f0a2fe62a286372131086bab751cd27e6ba` |
| Unpacked `node-pty` binding | `98723a6abdfedae1520187404cb59f807b0b087d3d055370d77e7f7c9458b90f` |
| Tracked Linux icon, `apps/desktop/assets/icon.png` | `2e69dd9a8a1d3f9e3f627efc37102aed416f703e22f599e31c5d86b212a4d6de` |

The admitted compiler used a disposable source-install receipt and its exact
interpreter. It emitted the restricted main, preload and launcher. Checking
those compiled files did not start an installed gateway or alter any live
receipt. The two builds using that same receipt were byte-identical. Using
a second disposable receipt changed the restricted main and launcher because
they embed the prefix, installation ID and receipt digest. The restricted
preload stayed byte-identical.

The inherited build repeated in another output directory using an identical
stamp and native inputs. Both output digests were
`4b9957ef62642b45bc4f3c6598f5366e6687dd461d20b839f468e64d69d805eb`.
All 1,133 payload files and their modes matched. The separate builder record
`hermes-build.json` differed only in the absolute path of the identical input
stamp. No cross-platform or portable release reproducibility is implied.

### Independent inspection and the partial candidate

`python -I -S -B scripts/elnox_first_release_inspection.py` takes `--repo`,
`--commit`, `--stamp`, `--dist`, `--admission` and optional `--inspection-asar`.
It reports `elnox-desktop-source-inspection-v1`. Retain the canonical JSON
SHA-256 independently and rerun with `--pin` to detect changed bytes. The
inspection ASAR created with locked `@electron/asar` 4.1.1 has separate
`inherited/` and `restricted/` trees, 1,137 verified members, and one unpacked
binding. Its SHA-256 is
`3d4601298a325fe52b867c84c12b7b8d7bd0fd2597e94214ab8bcca327daee3b`.
The verified inspection report SHA-256 is
`e9c6ecc8a5600a046384e9fe60e1f1069076641f0a397a7f141f7d71f9ea7392`.
The inspection archive has no launchable application package at its root.

`trust-from-git`, partial `prepare`, independent `verify`, `inventory` and
`sbom` passed for exact Linux x64 inputs. Full `prepare` and `stage-layout`
refused without the approved Desktop build. `seal-app` refused the
inspection tree as it lacked an application `app.asar` and
`desktop-build.json`. This source has no application layout to submit to
`verify-layout`. The existing installation and production build gates stay
in effect. All 62 focused tests passed with zero failures or skips.

| Partial candidate evidence | SHA-256 |
| --- | --- |
| Source manifest | `3a3be47fd7c83b5107acb932933af1799b3d6f246c8380638ec7932455f77b0b` |
| CPython 3.14.9 runtime manifest | `459d0973b0afe52487f75194e36b1cb5191ea0a4cfc3a6dc417396377e14450c` |
| Independent trust record | `1e75e666dc5f75e102fc0af5e4923e2b2a878c3bb521af3bc1cc0993e01a6e8d` |
| Partial Desktop manifest | `bfe5380664fd663125580c88e24a2babf15e9b8dbe8631d3c8475d114743c959` |
| Partial Desktop ZIP | `ba5cfff5884ace98d1269670bdd640b2beaff93dfb0a0ba214cfb8f0f028e65c` |

The 24-component CycloneDX report covers the partial candidate. It verified
source attribution, Python and npm notices, and the Electron and Chromium
notices. The later byte-level review resolves the font notices and records
the outstanding redistribution blockers. [Compiled asset review](FIRST_RELEASE_DESKTOP_ASSETS.md)

### Startup, ownership and release gates

The local Linux x64 smoke used pinned Electron 44.10.2 in Node mode. Node
24.22.2, module ABI 149, N-API 10 and the selected node-pty binding loaded.
The host rejected an isolated window preflight because `/proc/self/uid_map`
is read-only. No local window or installed chat smoke was accepted. The
existing combined-source Linux Desktop job passed its visible restricted
chat fixture and retained follow-up. Both macOS receipt jobs passed. The
Windows receipt job failed its standard-user acceptance step. Windows
x64, Linux ARM64 and both macOS targets still require their own application
artifact. [Integrated native jobs](https://github.com/lumesky-nox/elnox-lab/actions/runs/47499187717) · [Windows receipt job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47499187673)

- Desktop source ownership needs to connect the inherited navigation to an
  approved elnox startup and restricted preload. `src/entry.ts` selects the
  Fenko-only renderer when the restricted `window.elnoxChat` bridge is
  present. `electron/elnox-entry.ts` is a receipt-bound diagnostic launcher,
  and the ordinary `electron/main.ts` still defaults to Hermes identity and
  startup behavior. Copying the restricted preload into the inherited build
  would change the exposed UI and leave the activation contract unresolved.
- Branding review should correct the rendered `Hermes HUD` title from
  `src/main.tsx` and the user-visible `Hermes Desktop` wording in
  `browser-manage-refusal.ts`. The compiled HTML title is already `elnox`,
  and the owned window uses `elnox desktop`. Technical IPC and provider IDs
  stay under their existing compatibility contracts.
- Alt 1 owns the versioned receipt and runtime handshake for an eventual
  portable application. The handoff must independently bind source, runtime,
  ASAR/main/preload, native module digests, installation identity and receipt
  generation before installed smoke. Current Windows approval also depends
  on the native acceptance and trusted SQLite lifecycle review.
- Release ownership covers public version, authorized icons and notices,
  Windows package/publisher identity, macOS bundle identity and notarization,
  Linux application identity, artifact hosting, channel, signing and a
  dedicated update feed. Installer, upgrade and uninstall checks belong to
  the approved artifact. No publisher or signing identity was selected.

## Desktop packaging and portable layout rehearsal

This milestone started at `0d32690dc602685fdc5b6ed0b945e8c7ce38a038`.
The native packaging code checkpoint is `497092cd9df17dba035a21e5b75298a4d4b7c4fd`.
The production Electron builder still refuses elnox without approved identity
and feed configuration. This branch adds an isolated offline entry point
with a fixed rehearsal identity, a null feed, publisher, package family,
protocol and signing identity, and `activation: unavailable` on every plan.
The workflow uploads short-lived verification JSON from the private lab.

### Artifact and trust contracts

Use trusted `python -I -S -B scripts/elnox_desktop_distribution.py`.

| Command | Inputs and result |
| --- | --- |
| `acquire` | `--target` and a new `--inputs` directory. Retrieves exact Electron and npm artifacts using the official pinned SHA-256 and npm SRI values. Windows selects a separately pinned get-windows binding archive. |
| `verify-electron` and `native-check` | `--target --electron ZIP` for portable inspection or `--target --inputs DIR` for native smoke. Linux can also bind an exact `--linux-pty` and `--linux-pty-pin`. The native test runs Electron's Node mode and loads only selected native bindings in disposable scratch. |
| `seal-app` | Unaliased `--app` directory with Main's `app.asar`, `app.asar.unpacked/` and `desktop-build.json`, plus a new `--output`. Prints a manifest pin for review. |
| `trust-from-git` | Full `--commit`, `--repo`, `--target`, existing `--source-pin` and `--runtime-pin`, and new `--output`. `--app-pin`, `--asset-review-pin`, `--evidence-pin` and `--linux-pty-pin` bind independently reviewed input hashes. Keep the printed trust record pin separately. |
| `prepare`, `verify`, `inventory`, `sbom` | `prepare` accepts `--trust --trust-pin --source-package --runtime-package --inputs --output`, optional `--evidence --linux-pty` and the independently pinned `--app` and `--asset-review` for a new full candidate. `--inputs-only` explicitly produces the partial diagnostic artifact. Subsequent commands use `--package --pin --trust --trust-pin`. |
| `stage-layout` and `verify-layout` | `stage-layout --package --pin --trust --trust-pin --output ZIP` requires a complete application input. `verify-layout --package ZIP --pin SHA256` checks the separate layout manifest, member bytes, permissions and supported framework links. |
| `fixture-feed` and `plan-feed` | The local fixture binds exactly one archive and separate manifest/trust pins to a ref, expiry and rehearsal channel. `plan-feed` accepts this `--feed --feed-pin`, the offline `--repo`, `--package --trust --trust-pin` and a separate `--installed-package --installed-pin --installed-trust --installed-trust-pin`. The installed inputs are supplied baseline artifacts. |

`elnox-desktop-trust-v1` binds the Git commit and tree, package declaration and
pnpm lock, independently pinned source and Python runtime manifests, Electron
archive, optional Main build, native ABI evidence and Linux node-pty binary.
`elnox-desktop-build-v1` records all ASAR and unpacked member hashes, main,
preload and renderer identities, platform icon, native files, components and
notice evidence. `elnox-desktop-candidate-v1` binds those inputs together.
Verification recomputes the records instead of accepting archive assertions.
Portable `elnox-desktop-layout-v1` stages a Windows development directory,
macOS `.app` tree or Linux application directory with `.desktop` and icon
metadata. The output keeps the verified Python and source ZIPs in the
application resources. Framework symlinks are checked against real internal
destinations. Signing and installation remain unavailable.

The hosted diagnostics deliberately use `--inputs-only`. All required native
inputs are checked, then assembly without Main's renderer, main and preload
refuses. Each verified input candidate reports `missing-required-artifact`.
The result also records withheld signing, owner authorization and installed
runtime admission. There are no produced installers, MSIX files, notarized
apps or AppImages. The layout writer has a separate static ASAR rehearsal.

### Verified dependency and notice scope

Electron is `44.10.2`. The pinned binaries contain Node `24.22.2` with module
ABI `149` and N-API `10`. The input verifier inspects PE, architecture-specific
Mach-O and ELF images, and records native dependencies. Linux rebuilds
node-pty `1.1.0` using locked Node `26.12.1` build headers, node-addon-api
`7.1.1` and the runner's C++ toolchain. This is a separate N-API artifact
from the embedded Node runtime. Windows uses pinned ConPTY, WinPTY and
get-windows `9.3.0` binaries. macOS uses the exact target node-pty prebuild
and verifies the universal get-windows helper's slices and imports. The
helper is inspected without querying windows. Linux selects no native
get-windows payload.

The Desktop SBOM verifies Electron and Chromium notice bytes, the selected
MIT npm notices, WinPTY's additional notice on Windows, the Linux
node-addon-api notice, the CPython and locked-wheel notices, and the exact
Hermes-derived MIT source and upstream attribution. A supplied application
must reconcile its actual asset bytes with the Main-approved origin, license,
notice and file inventory. The branding review provides candidate platform
icons and records Geist 1.7.0 under OFL 1.1 and Lucide 0.577.0 with ISC/MIT
attribution. That review pack supplies design inputs. Main still selects and
builds the actual assets before the full inventory can be verified. [Brand asset review](https://github.com/lumesky-nox/elnox-lab/blob/f38cb0a6e661fd5702d7c708c0f0642fbfa09e12/branding/handoff/asset-inventory.md)

### Verification results and digests

All five hosted jobs passed on their matching native runners. Each verified
the source, CPython 3.14.9 runtime and locked Python wheels before checking
the Desktop input candidate and local plan. The Windows lane loaded the three
node-pty bindings and get-windows from the staged paths. All four Unix lanes
loaded their target node-pty binding. All five evidence ZIP hashes matched
the GitHub artifact records. The 23-component SBOMs for Windows and macOS
and the 24-component SBOMs for Linux describe verified inputs. The native
ABI runs start Electron in Node mode without launching the application.
[Desktop verification](https://github.com/lumesky-nox/elnox-lab/actions/runs/47496421823)

| Target | Candidate manifest SHA-256 | Electron executable SHA-256 |
| --- | --- | --- |
| [Windows x64](https://github.com/lumesky-nox/elnox-lab/actions/runs/47496421823/job/145600456591) | `d588a924a7e5ec50b1c85942aca742b960660ecf78348403c7be18518538bdf0` | `05e472fd3b2159c8965e7113cbea05ef3c1ca3419f779ea3af4e2da8e40f13be` |
| [Linux x64](https://github.com/lumesky-nox/elnox-lab/actions/runs/47496421823/job/145600456741) | `aefb1b94512dbc42bd4af0577b2f1b4bbb8287d5fcde41ee5c5a63509f6ccffa` | `8a411f05cbc67ce8bc9a9ffaf9840c81cba28d6ea0565ebd507419dad6cbc5fe` |
| [Linux ARM64](https://github.com/lumesky-nox/elnox-lab/actions/runs/47496421823/job/145600456816) | `8bdbb509f8da0ad5d6a55bb45bf287f9c5d60b7c8c6ec2d8d33a9a85c6f65df4` | `aa7fd250741b317254b165d6cb6857d4dd378b4aa214d7f1cb227e9a7f6d2d58` |
| [macOS Intel](https://github.com/lumesky-nox/elnox-lab/actions/runs/47496421823/job/145600456930) | `ba1981f2e0f132451be2b8cd6dd5534d781c4afecc033641c3a4854be9d1de0a` | `c127610ea807c14edeaf2546e786d3bbab5422aabfeb2e44ecc424191c4c6419` |
| [macOS Apple Silicon](https://github.com/lumesky-nox/elnox-lab/actions/runs/47496421823/job/145600456908) | `de200201f2fe06c97748cb8d6964a2e9dd8e5e97ae6630150b280f91a3a9eb27` | `2db5dceea5bb6510d5f77caec2d49739e2567db4edae642e3691a161ecb2811e` |

The shared source manifest SHA-256 was
`366b9b6ee38e541f054dbe107f59a400f8e8303ff1033d9a7082576bdf7f25fb`.
Two Linux x64 assemblies of the same inputs produced byte-identical ZIPs
with SHA-256 `6a0bba29068b2f6d3f321a255cd28667342eae7336473c85b997452ffa1c3a97`.
The rebuilt Linux x64 and ARM64 node-pty SHA-256 values were respectively
`4b8df99c439c93fb078d432e6cc671f765c4bcdd887f9a1a91b7557491ab503a` and
`033d2c98c90acb46f70792ed9bb5d493434b8bee9fb2d8d1fd73a960a088c36f`.
Two independent local x64 rebuilds using Debian C++ 14.2.0 both produced
`98723a6abdfedae1520187404cb59f807b0b087d3d055370d77e7f7c9458b90f`.
The hosted Linux binary hashes above came from Ubuntu C++ 13.3.0.
The retrieved reports retain the complete manifest pins, loader inventories,
notice digests and compiler invocation for each lane. The first hosted run
identified a Linux header notice filename mismatch and macOS `otool` failures
on Electron helpers. The successful run used the pinned `LICENSE.md` and
inspected Mach-O load commands directly before native startup.
[Initial run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47495936001)

The final local regression set passed 207 tests with zero failures and eight
platform-specific skips. Desktop tests covered ASAR corruption, missing
renderer resources and notices, altered bindings and native architectures,
unexpected identity, publisher and signing metadata, stale/revoked feeds,
parallel read-only checks, interrupted writes and stale output paths. The
source and native runtime regressions also passed on their hosted matrices.
[Source CI](https://github.com/lumesky-nox/elnox-lab/actions/runs/47495935976) · [Python runtime CI](https://github.com/lumesky-nox/elnox-lab/actions/runs/47495935929)

Local layout fixtures generated with the pinned `@electron/asar` 4.1.1
writer joined synthetic app resources to real pinned Electron, source and
Python runtime artifacts. Independent inspection passed for the Linux x64
portable directory and for the Windows and macOS layouts inspected from
Linux. The checks covered the ASAR, unpacked native modules, application
metadata, macOS framework links and read-only update plan. The fixture main
and preload files were never executed.

| Static layout fixture | Layout manifest SHA-256 | Members |
| --- | --- | --- |
| Linux x64 | `57668bebcc16a16e56011a8bb88f61b627f280b1ab85c7ac55bed795f4d28387` | 77 |
| Windows x64 | `d50d6f52b092d30e3d8b2cc46efcf14325b6960b78f3a2bbb4eae94bc3a04aab` | 85 |
| macOS Intel | `8361c27cab3bd13d862a3a63c58bc53b0501989faf4f1a0162746c84d6d61b5f` | 280 |
| macOS Apple Silicon | `959a50f5cbf3c3d7b3b210e53fc9bb782881638ec941a283cc36bd68fbad91eb` | 280 |

#### Linux x64 portable layout repeatability

At `c94e0f3c27c66c7f49b40ab245ee32fcbd538ea6`, the existing Linux x64
candidate with manifest pin
`1bc7fe7b385247b6240533896b1cb0ab870987d8a0a50729040254c6d9f0ecfd`
was reverified. The candidate contains the synthetic application fixture
described above. Two `stage-layout` invocations used independent temporary
directories with umasks `077` and `022` and time zones UTC and Asia/Kolkata.
Both ZIPs were byte-identical with SHA-256
`76e30d465997d769fd977e7d8a1dae685eb962b1f9ae511cc8796ea4190f598b`.
Their extracted 77-file `elnox-layout.json` manifests matched byte for byte
and both passed `verify-layout` with the manifest pin in the table above.

The existing generator produced deterministic output for these inputs. The
new local regressions check complete ZIP repeatability and refusal of a
repacked payload under the original manifest pin. The focused suites passed
27 tests. The archive comparison used Python 3.12.14 and zlib 1.3.2 on Linux
x64. Cross-toolchain byte identity and approved Main application input remain
unverified for this run.

### Integration and remaining release work

Main should produce an exact elnox-targeted ASAR and unpacked sibling for
each selected target from a reviewed source tree. `desktop-build.json`
binds `source_commit`, `source_tree`, `pnpm_lock_sha256`,
`desktop_package_sha256`, `target`, `electron`, `build_id`, `platform_icon`,
the native component map and the notice inventory. The record uses `schema`
1 and `product` `elnox`. The `native` map keys are ASAR-relative unpacked
paths, with `component`, `origin` and `sha256` per entry. Each `components`
entry has `name`, `version`, `origin`, `license`, `notice` and explicit
`files`. The `platform_icon` names the bundled `.ico`, `.icns` or `.png`.
Place source notices under `notices/source/` and the selected npm notices
under `notices/npm/<package>/` with their names intact. ASAR `package.json`
names `elnox-desktop-rehearsal`, `elnox Desktop Rehearsal` and
`dist/electron-main.mjs`, with an explicit `-rehearsal` version. It must
contain `dist/index.html`, its local renderer entry, and
`dist/electron-elnox-chat-preload.cjs`. Main also owns the Desktop's local
runtime handoff and settings presentation. The versioned planner exposes
the existing verification, architecture, restart, missing component and
upgrade fields plus `changes` with shutdown, receipt and approval needs.

Alt 1 owns the independently verified installation receipt transition,
exclusive shutdown, runtime admission and crash recovery. The proposed
receipt data binds the candidate, target identity, Electron/native/ASAR
digests and the exact source and Python runtime manifests to the native
installation ID and receipt generation. The existing SQLite 3.54.1 Windows
ABI evidence applies to the packaging CPython pin. Alt 1's actual canonical
worker still needs selected SQLite, mapping, creation and cleanup acceptance.
The packaging rehearsal launches no installed gateway and gives no receipt
authority. [Alt 1 Windows lifecycle review](https://github.com/lumesky-nox/elnox-lab/blob/1e912f495502888b276ee0bb82c0ece828110fb9/docs/internal/WINDOWS_CANONICAL_WORKER_REVIEW.md#sqlite-artifact-and-file-lifecycle)

The next milestone is the approved Main build handoff on one native host,
followed by portable layout assembly and artifact inspection on all selected
targets. Installed UI smoke requires the approved Alt 1 admission path.
The owner must approve icon and asset redistribution, platform identities,
package formats, destinations, channel, feed, publisher and signing before
installer generation and receiver tests. macOS needs Developer ID and
notarization, Windows needs approved package/publisher metadata and signing,
and Linux needs owner-approved install integration and update metadata.

## Native runtime and candidate rehearsal

This milestone started at `19e094126e234ed112e83ba4c40a946c62c4e498`. The
reviewed Alt 1 runtime branch was `01f64a390749fe84ffea535355d62a6fad883b05`.
Its Windows diagnostics used CPython 3.13.17, a narrow pure HTTP graph from
`uv.lock`, and diagnostic SQLite 3.50.4. Alt 1 subsequently documented a pinned
upstream SQLite 3.54.1 x64 candidate at
`9d3a776333fff739ab919e95d851aab8c0fd4356`. Trusted-store qualification
still depends on native file-lifecycle acceptance. [Alt 1 baseline blockers](https://github.com/lumesky-nox/elnox-lab/blob/01f64a390749fe84ffea535355d62a6fad883b05/docs/internal/BLOCKERS.md) · [Alt 1 SQLite review](https://github.com/lumesky-nox/elnox-lab/blob/9d3a776333fff739ab919e95d851aab8c0fd4356/docs/internal/WINDOWS_CANONICAL_WORKER_REVIEW.md#sqlite-artifact-and-file-lifecycle)

### Formats and commands

The runtime rehearsal uses the CPython 3.14.9+20261021 install-only build
pinned per target in the selected Git commit's `pm/lock.json`. It also uses
the 18 pure HTTP diagnostic wheels selected from that commit's `uv.lock`.
Their exact versions, URLs, artifact hashes and inspected notices are in the
runtime manifest. The runtime's interpreter selection is a packaging
diagnostic. Qualification of an installed canonical worker needs a separate
reviewed runtime input and enrollment decision.

Use `python -I -S -B scripts/elnox_runtime_distribution.py` with these
subcommands. Keep artifacts and inputs outside the checkout when running the
clean-Git feed planner.

| Step | Required inputs and output |
| --- | --- |
| `acquire` | `--repo`, full `--commit`, `--target` and new `--inputs` directory. Fetches only immutable, locked CPython and pure-wheel endpoints. Partial downloads cannot pass the input inventory and digest checks. |
| `prepare` | Same Git and target inputs, `--source-package`, `--source-pin` and new `--output`. Assembles offline and prints a separate manifest SHA-256. |
| `verify` and `native-check` | `--package` and independently retained `--pin`. Verification is portable. Native check requires the declared host, inspects native loaders and starts the staged interpreter with isolated flags in private scratch. Capture its JSON as rehearsal evidence. |
| `prepare-candidate` | `--source-package`, `--runtime-package`, `--runtime-pin`, native `--evidence` and new `--output`. Prints the candidate manifest pin. |
| `verify-candidate` | `--package` and separately retained `--pin`. Checks the candidate, source, runtime, component notices and evidence offline. |
| `sbom` | `--package` and separately retained `--pin`. Exports a CycloneDX inventory from the verified candidate. |
| `fixture-feed` | Verified candidate `--package` and `--pin`, local `--ref`, UTC `--expires`, new `--feed` directory and separate `--trust` file. Prints the synthetic trust record pin. |
| `plan-feed` | Local `--feed`, separately pinned `--trust` and `--trust-pin`, clean `--repo`, `--installed-package`, `--installed-pin`, and `--target`. Optionally observe the actual native `--prefix` with its exact `--installation-id`. |

`elnox-runtime-v1` and `elnox-native-candidate-v1` extend the source
package's versioned canonical JSON and deterministic ZIP conventions. Runtime
metadata pins the Git commit and tree, original source ZIP and manifest,
committed locks, locked interpreter and wheels, native images and roles,
loader roots, toolchain, file sizes and hashes. The candidate includes the
original source ZIP, runtime ZIP, native evidence, component inventory and a
diagnostic product identity. Published staging names are created only after
complete atomic file preparation. Interpreter and dependencies are assembled
from pinned upstream binaries. A byte-identical assembly test addresses
packaging reproducibility.

The inventory describes files actually staged. It preserves the CPython
license, wheel notices and Hermes-derived MIT notice and upstream
attribution. The source and runtime archives must carry matching source
notices. The native SQLite/OpenSSL observations are part of the component
report. Remaining binary redistribution review covers the upstream
interpreter's compiled-in and linked dependencies and any separately
selected Desktop assets. This slice excludes Electron/Chromium, Node and
node-pty, bundled plugins, fonts, visual assets and model weights. The
eventual Desktop package must retain Electron's LICENSE and Chromium
third-party notices and audit the staged node-pty and other native modules
against their selected versions. [Desktop staging evidence](DISTRIBUTION.md#desktop-notice-staging-at-the-baseline)

### Native evidence and limits

The five-target runtime code checkpoint was `cbff75a9555b96912ad716b8677ba17033b58f3c`.
The native workflow completed the source, runtime, loader, candidate and
local-feed checks on all five declared targets. Windows ran the loader check
as a standard user and confirmed the diagnostic SQLite DLL location.
Both Linux lanes checked ELF loader paths and glibc requirements. Both
macOS lanes checked architecture-specific Mach-O images and dylib paths.

| Hosted target | Outcome |
| --- | --- |
| Windows x64 | Passed. [Job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47489760249/job/145579562514) |
| Linux x64 | Passed, including byte-identical repeat assembly. [Job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47489760249/job/145579562822) |
| Linux ARM64 | Passed on a native ARM64 runner. [Job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47489760249/job/145579562754) |
| macOS Intel | Passed. [Job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47489760249/job/145579562732) |
| macOS Apple Silicon | Passed. [Job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47489760249/job/145579562838) |

The first runtime run passed both Linux lanes. The macOS jobs stopped on an
empty array under Bash 3.2 with nounset enabled. Windows correctly rejected
elevated staging. The final run uses portable argument handling and runs the
Windows check under its own standard user. Each successful job uploaded
JSON evidence with three-day retention. All five retrieved evidence ZIPs
matched the published artifact SHA-256 values. Their candidate and local plan
records verified the selected target and reported `activation: unavailable`.
Each candidate SBOM contained 21 components. [First runtime run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47489159166) · [Final runtime evidence](https://github.com/lumesky-nox/elnox-lab/actions/runs/47489760249)

The final Linux-hosted regression matrix passed 182 tests with zero failures
and eight platform-specific skips. The source acceptance workflow also
passed its four native lanes on the runtime code checkpoint. Tests covered
lock substitutions, altered source and runtime inputs, tampered notices and
native images, cross-architecture selection, stale or revoked feed metadata,
concurrent verification and atomic publication. The disk-capacity case
injects `ENOSPC` and verifies cleanup. A partial archive fixture remains
unaccepted and intact. The source acceptance lanes retain synthetic Hermes
survivor checks. [Source acceptance](https://github.com/lumesky-nox/elnox-lab/actions/runs/47489760259)

All five native reports recorded CPython 3.14.9, SQLite 3.53.1 and OpenSSL
3.5.9. SQLite came from a pinned staged DLL on Windows and was built into
CPython on macOS and Linux. The local Linux x64 interpreter requires glibc 2.17.
All native lanes verified the Python pin and the installed wheel import
locations. The pinned wheel set is anyio 4.15.1, certifi 2026.10.19,
click 8.5.0, colorama 0.4.6, h11 0.16.0, httpcore 1.0.9, httpx 0.28.1,
idna 3.20, markdown-it-py 4.2.0, mdurl 0.1.2, pygments 2.21.0,
python-dotenv 1.2.4, rich 14.3.4, ruamel-yaml 0.18.16, starlette 1.9.0,
typing-extensions 4.16.0, tzdata 2025.3 and uvicorn 0.54.0.

Two local Linux x64 builds from the tested code commit emitted identical
runtime archives with SHA-256
`d77606cf3b830c57719839461bb7595d240ed6d7de94e3bce64394b9f09baf81`
and runtime manifest pin
`eb73ce349bdb04517ec61ab9624b52aca2f400b89ce9873a581d376afa7eaabb`.
The independently verified candidate ZIP had SHA-256
`196260473f1d134667e8a1265934990540b2ad2816c04ab76c669e62151b9494`.
The candidate combines the verified source ZIP, runtime ZIP, diagnostic
identity, component inventory and pinned native observation. Its runtime
and SQLite carry diagnostic scope.

Desktop dependency bytes were inspected separately from these archives.
The locally staged Electron 44.10.2 Linux distribution has
`dist/LICENSE` SHA-256
`5154e165bd6c2cc0cfbcd8916498c7abab0497923bafcd5cb07673fe8480087d`
and `dist/LICENSES.chromium.html` SHA-256
`3375e2a9bd7bc631738fde10be6548a76efe8cf5e4b8826b8140ba8b0c4d6353`.
Local node-pty 1.1.0 and get-windows 9.3.0 carry license records and
platform-specific prebuilt `.node` files. These observations describe
cached inputs. Final Desktop archives need platform-by-platform notice
and copied-member inspection, including selected adapted code, assets and
fonts.

### Windows SQLite ABI candidate

`elnox-sqlite-abi-candidate-v1` stages the SQLite project's upstream Windows
x64 SQLite 3.54.1 DLL, export definition and public-domain notice. SQLite's
upstream release includes the WAL-reset fix. The published archive provides a
prebuilt DLL. The packager verifies its architecture, full export definition,
ordinary imported DLL names and pinned payload hashes. This artifact has an
unresolved trusted-store digest and a separate diagnostic format. [Upstream binary](https://sqlite.org/2026/sqlite-dll-win-x64-3540100.zip) · [WAL-reset fix](https://sqlite.org/wal.html#the_wal_reset_bug) · [SQLite copyright](https://sqlite.org/copyright.html)

| Verified input or output | Digest |
| --- | --- |
| Upstream ZIP SHA-256 | `f436f53ad8f965af43f3817b42c99c0689e6787f6b7ace208fe38dab7ffc4971` |
| Upstream ZIP SHA3-256 | `c2d09c8babb9399277055c057c97a53f1ffd7c5f11d0c1f2118ffdfa39f2daa4` |
| Imported `sqlite3.dll` SHA-256 | `4b59d3cded9dc1608544160f3b4b10ac974c6ac0d6ffc23064e5f4c8dbd05aea` |
| Upstream `sqlite3.def` SHA-256 | `4fd9c79ce52498bc69a2c588680888ece2dff33d47a949416da34148c660b6b5` |
| Locally repeated candidate ZIP SHA-256 | `5713081251daa91905faa79bc1fb8129461ec14e8963ededdd02ba4317d30aef` |
| Candidate manifest SHA-256 | `61647ec4c2645680bd97c37d7bb61ce0e327c4b12b111c166f4db5aff5af02bb` |

Use `python -I -S -B scripts/elnox_sqlite_candidate.py acquire --output FILE`
to retrieve the pinned upstream ZIP. Use `prepare --input FILE --output ZIP`
offline and retain the printed manifest pin separately. `verify --package ZIP
--pin SHA256` verifies the bundle. `compare` adds `--runtime ZIP --runtime-pin
SHA256` and checks whether the DLL supplies the CPython extension's imported
symbols. `native-check` takes the same arguments on Windows x64 under a
standard user and loads the candidate only in a disposable copy of the verified
runtime. It records the actual DLL hash and loaded extension path identity,
SQLite version, source ID, compiler options and test capabilities.

The local comparison found all 87 required `_sqlite3.pyd` imports among the
379 upstream exports. Independent manifest repinning cannot authorize a
substituted DLL. The focused runtime and SQLite suite passed 34 tests,
including altered upstream bytes, substituted binaries, missing notices and
truncated PE data.

The Windows x64 job passed under a standard user at
`9a8d56f506dcf6291725b0a678db5e393249a47d`. The loaded DLL and extension were
`python/DLLs/sqlite3.dll` and `python/DLLs/_sqlite3.pyd`. CPython 3.14.9
reported SQLite 3.54.1, `COMPILER=msvc-1951`, `THREADSAFE=1`, `ENABLE_FTS5`
and source ID `2026-10-16 14:45:20 555e07ef33f69a0957d24d8e555b702464a131d6f1607f4c3c1e4551e8e6ca76`.
FTS5, JSON, WAL, checkpoint and backup checks passed against disposable
databases. The job records the full observed compile options. Its evidence
ZIP matched the published digest
`a4632b6f32a8690ede3559530d66b81408806d744de9906a6d3487190368f40e`.
The first job rejected a comparison of the reported CPython version with
the full upstream build tag. The corrected comparison uses the reported
version and verifies the exact build archive and binary digests separately.
[First ABI job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47493568268/job/145591511997) · [Passing ABI job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47493782381/job/145592183737)

Alt 1 still needs to qualify the selected DLL with its canonical worker
interpreter and verify restricted file creation, mapping, cleanup and crash
recovery. The official prebuilt archive and ABI evidence leave the complete
upstream compiler invocation and the elnox native file-lifecycle approval
unresolved.

### Integration boundaries

The proposed `elnox-native-artifact-enrollment-v1` request has the following
required fields. These names describe the reviewed interface dependency.

| Field | Required binding |
| --- | --- |
| `product`, `installation_id`, `target` | `elnox`, the exact receipt-bound installation and declared native target. |
| `expected_receipt_generation` | Current durable generation read for this installation. |
| `source_commit`, `source_tree`, `source_manifest_sha256` | Full approved Git object IDs and independently pinned source manifest. |
| `runtime_manifest_sha256`, `interpreter_sha256` | Independently approved runtime manifest and exact installed interpreter bytes. |
| `native_dependencies` | Each approved installation-relative path, role, target and SHA-256. |
| `trusted_sqlite` | Required for persistent Windows stores. Bind candidate manifest, approved DLL SHA-256, source release, patch and build provenance, and native lifecycle approval reference. |

All SHA-256 values use lowercase 64-character hexadecimal digits. The
diagnostic manifest represents the trusted SQLite artifact as unresolved.
Alt 1 independently revalidates the source, installed directory identity,
all artifact bytes and loader paths at use time, then serializes an atomic
receipt transition under the exclusive native lease. Generation changes
must refuse stale requests. An interrupted transition needs the native
recovery protocol and durable previous-generation evidence. No transition
can be inferred from a candidate verification report.

Main can display the versioned `plan-feed` JSON. Success reports
`installed_version`, `candidate_version`, `candidate_verified`,
`architecture_supported`, `target`, `channel`, `requires_restart`,
`missing_component`, blockers and availability. Failures report
`result: refused`, the selected target and a reason, including unapproved
channels, revoked artifacts, incompatible targets or missing components.
Every result reports `activation: unavailable`. Optional prefix
verification is read-only and reuses the receipt-bound source planner.

1. Alt 2 and Alt 1 review the exact canonical source/runtime inventory and
   agree on the worker interpreter and SQLite candidate pins. Alt 1 runs the
   native lifecycle and recovery checks on that combination.
2. Alt 1 owns the receipt-generation transition in a reviewed integration
   commit after validating the artifact pins and native rollback behavior.
3. Main reviews the versioned read-only plan JSON against the settings and
   update surfaces in its own branch. Diagnostic candidates remain
   unavailable for installed activation.
4. The release owner approves the platform payloads and redistribution
   inventory before selecting actual channel/ref, publisher, signing
   identities and feed. The rehearsal lanes emit evidence only.

Workstream Alt 2. Branch `engineering/rebrand-distribution` started from verified
`origin/elnox-development` at `1527b04536eaa252f440ee302a81bc7f6ce59211`.
The owned distribution milestone series resumed at `9ab11305ef02963c8e5cafbc8501ea91893478c7`.

## Offline source package and native entry points

Use a trusted checkout of the distribution tools and a separate, explicit local
elnox lab Git checkout for package inputs. Supply the full trusted commit SHA.
The packager reads only the allowed Git blobs from that commit, with lazy fetch
disabled. Output is a deterministic, uncompressed ZIP with canonical
`elnox-manifest.json` first, followed by the sorted file inventory. It records
product, Git provenance, SHA-256 and size per file, target tuples, standard
library Python requirements, notices, and excluded payloads.

```sh
python3 -I -S -B scripts/elnox_distribution.py prepare \
  --repo /absolute/source --commit "$commit" --output /absolute/staging/elnox.zip
python3 -I -S -B scripts/elnox_distribution.py verify \
  --package /absolute/staging/elnox.zip --manifest-sha256 "$manifest_sha256"
scripts/install-elnox --package /absolute/staging/elnox.zip \
  --manifest-sha256 "$manifest_sha256" --prefix "/absolute/private elnox"
```

Keep the printed manifest SHA-256 in the trusted build record. The receiving
verifier takes that expected digest as a separate input. The ZIP carries its
payload manifest and the licensed native source installer files. Run the
wrappers from the trusted distribution tools checkout.

On Windows x64, use PowerShell with the absolute trusted Python path or set
`ELNOX_PYTHON` to that path before invoking CMD.

```powershell
.\scripts\install-elnox.ps1 -Python C:\Tools\Python\python.exe -Package $package `
  -ManifestSha256 $manifestSha256 -Prefix $prefix
```

```bat
scripts\install-elnox.cmd --package "%PACKAGE%" --manifest-sha256 "%MANIFEST_SHA256%" --prefix "%PREFIX%"
```

The POSIX entry point covers Linux x64/ARM64 and macOS Intel/Apple Silicon.
Each wrapper passes verified files from a temporary account-owned staging
directory to the existing native installer. Native ownership, receipt,
repeat-install, protected roster and foreign-root checks govern prefix
publication. POSIX and CMD accept repeated `--foreign-root`. PowerShell
accepts `-ForeignRoot` as an array. The package contains no runtime binaries or
production distribution metadata.

## Read-only update preparation

Run `python3 -I -S -B scripts/elnox_distribution.py plan` with the installed
absolute `--prefix`, the receipt's exact `--installation-id`, and a clean local
`--repo`. Supply the previously recorded `--installed-package` and
`--installed-manifest-sha256`, then the candidate `--package` and
`--manifest-sha256`. Use `--json` for the versioned plan or refusal. Use
`--rehearse` to exercise disposable candidate staging. Repeat `--other-prefix`
for additional known elnox installations to check for duplicate IDs.

The planner matches the baseline to native receipt-bound file digests and
checks both packages against local Git objects. Plans require a descendant
commit on the compatible offline source format and host architecture. Plans
list changed files, installed files affected, and future lease and restart
requirements. The native receipt does not currently attest a Git commit.
Unchanged installed bytes can match several commits, so preserve the initial
verified package and its digest in the deployment record. The plan records
this association and rechecks installed evidence at the end.

Preparation proceeds through package verification, native observation,
baseline and ancestry checks, optional staging, and a final native
observation. Any refusal ends the attempt. An interrupted package fails
verification and must be supplied again. A new rehearsal creates a new private
stage. Plans and refusals report `activation: unavailable` and leave the
installation untouched.

The Desktop may display `result`, `message` on refusal, and the candidate
commit, file changes and restart requirements on a successful plan. Alt 1
owns any future checked API to return the native installation ID, principal,
target, canonical directories and identities, a receipt generation, the
enrolled source commit and package digest, and the native payload/runtime
digest inventory. Runtime enrollment should accept verified artifact
descriptors bound to that installation, target and expected receipt
generation. Applying an upgrade requires a fresh check of the generation,
an exclusive native runtime lease, atomic receipt mutation, and recovery
across interrupted replacement. The planner currently reuses the retained
native verifier for read-only observations.

## Binary release identity input

The [identity template](../../scripts/elnox_dist/identity.template.json) leaves
owner decisions unset. The offline validator accepts a separately pinned
configuration and an explicit target.

```sh
python3 -I -S -B scripts/elnox_distribution.py validate-identity \
  --config /absolute/staging/release-identity.json \
  --config-sha256 "$approved_config_sha256" --target linux-x64
```

A selected package needs its format, artifact filename, platform package ID,
publisher, signing method and signing identity reference. The configuration
also requires one shared elnox app ID and executable, the elnox source
repository and permitted full refs, a canonical independent HTTPS feed,
and the required upstream and license records. The result is a typed
configuration serialized as JSON for review. It performs no network fetch,
packaging or signing. Integration with a shipping packager requires review
after the owner approves a real config.

Temporary staging resolves the candidate location before creating files.
It applies the existing native peer-root checks to the new stage, including
inherited Hermes environment roots and the destination. The rehearsal stage
is transient. Interrupted ZIPs must be supplied again as complete verified
packages. Orphan staging evidence from another invocation is preserved.

## Source installation and updates

- Install from a verified, local elnox source snapshot with `scripts/install-elnox --prefix PATH`
  on Linux or macOS. On Windows the retained source entry point is a trusted
  Python running `-I -S -B scripts/install_elnox.py --prefix PATH`. Choose an
  unused, owner-controlled absolute prefix, with `--foreign-root PATH` for known
  Hermes installations. The source installer stages an independent prefix and
  publishes the elnox launcher. The existing protection, interrupted-install
  recovery, license payload and native receipt checks remain with the installer.
- Bash and PowerShell retain their upstream Hermes origin, stable/main
  selection, conventional Hermes root and executable, manifest and stage
  protocol. They refuse an explicit elnox repository or distribution, known
  elnox checkout, and prefixes carrying elnox source or receipt markers. The
  repository check precedes Git fetch, reset and interrupted-checkout recovery.
  A fresh clone through a local mirror or an unrecognized origin also checks
  the staged source for elnox markers before publishing the checkout.
  A full invocation with a recognized destination refuses before the
  prerequisites or install receipt. The CMD wrapper refuses in an elnox source
  tree or explicit elnox distribution context before requesting the hosted
  Hermes PowerShell script. Its standalone Hermes route remains available.
- The inherited `hermes update` apply, check and channel commands refuse
  elnox before retargeting to the interpreter's owning checkout or performing a
  Git update. The source status probe returns
  `reason: elnox-channel-unapproved`, `supported: false` and, at its CLI
  boundary, `channelSelectable: false`. It leaves the home, branch selection
  and status cache untouched. Source markers, a present receipt, an explicit
  build stamp or a recognized Git origin are evidence for refusal. None
  authorizes mutation. The origin probe reads local config without a remote
  request or URL rewrite. Hermes source and managed-install update behavior
  continue through the inherited admission path.
- There is no approved elnox in-place update source. Even a clean elnox
  checkout pointing to a development repository must refuse. Dirty,
  divergent and interrupted fixtures verify the same decision and preserve
  their original checkout and Git configuration. No elnox update path in this
  workstream fetches, merges, stages or pushes upstream code.

## Distribution inventory and gates

| Surface | Existing identity and destination | elnox disposition |
| --- | --- | --- |
| Local elnox source | Independent prefix, `elnox` launcher and owner-bound state | Retained offline entry point. A release repository/ref and a hosted bootstrap require approval. |
| Electron full, light, bundled and Store | `com.nousresearch.hermes*` application IDs, `hermes` protocol, Hermes executable and artifact names, Nous Research Store identity | The packaging entry refuses in the lab, in an explicit `ELNOX_DISTRIBUTION` context, or in local elnox source without explicit Hermes compatibility selection. Validate-only still checks prepared inputs. A deliberate local Hermes compatibility build may set `GITHUB_REPOSITORY=NousResearch/hermes-agent`. The wrapper uses `--publish never`. |
| Electron channel, canary, commit and platform feeds | GitHub Releases, generic R2 HTTPS feeds, macOS and AppImage paths, Windows App Installer or Store. Variant and commit name rules remain available to legacy builds. | Offline fixtures cover the existing full/light/bundled/Store identities and refusal for elnox. No elnox package ID, artifact name, scheme, publisher, feed or signing identity has been assigned. |
| Tauri Hermes Setup | `com.nousresearch.hermes.setup`, Hermes installer and update tool with local/bundled/raw GitHub script resolution | Release jobs require the Hermes repository. The legacy local tool stays Hermes-only. A later elnox setup application requires an approved identity and an explicit call into the owner-approved source or packaged installer. |
| Docker, Termux, Nix and Python/npm surfaces | Inherited Docker tags/registry, Termux APT transport, Nix flake/store and upstream package names | Docker publication and protected Termux artifact jobs require Hermes repository ownership. Ordinary Docker build tests and Termux contracts/TUI checks remain available. Independent package or registry ownership is pending for any selected distribution channel. |
| GitHub Release, R2 and site publishing | Inherited registries, protected release environments, scheduled Canary tagging, R2 archiving and Vercel/Pages | Repository admission gates precede inherited credentials, signed builds, release claims and external publication. Local elnox release and R2 write commands refuse. Explicit elnox channel-feed resolution refuses even with a legacy URL supplied. |

The lab is a development source. The recognized reserved `lumesky-nox/elnox`
name is also grounds to refuse inherited defaults. Neither is a release
destination by inference. Source provenance and third-party product names
remain as recorded in [UPSTREAM.md](UPSTREAM.md).

## Integration

1. Review the legacy script, Python updater and workflow changes together.
   The possible shared touch points are the owning-install dispatch in
   `hermes_cli/update_owning_install.py`, the Desktop source probe in
   `hermes_cli/source_check.py`, and the Electron packaging wrapper/config.
   No renderer or native runtime files are involved in this branch.
2. Main Codex can keep the elnox update affordance disabled or display the
   source probe's existing status fields. If adding an elnox update UI, consume
   `supported`, `reason`, `message` and `channelSelectable`. A refusal must
   terminate the flow without starting the legacy download/apply fallback.
   The Electron runtime updater and bootstrap handoff are Main's integration
   dependency.
3. A future native in-place updater depends on Alt 1's receipt verification
   and quiescent runtime admission. The proposed interface should give the
   updater a verified product and installation identity, the exact writable
   code root, and an exclusive upgrade window. Resolve these through the
   native verifier at apply time. The marker checks in the legacy updater
   are refusal evidence only. Alt 1 owns `scripts/install_elnox.py`,
   `scripts/install_elnox_windows.py`, `elnox_bootstrap.py` and the native
   receipt/lease interfaces.
4. Obtain owner approval for the shipping repository and allowed source
   refs or channels, the HTTPS artifact and feed hosts, app/package identity
   and publisher, platform signing and runner access, and final artifact
   notices. Then review a separate integration commit with the approved
   values, native upgrade and rollback tests and verification against a stock
   Hermes survivor. Use [OWNER_ACTIONS.md](OWNER_ACTIONS.md) for the existing
   decision list. Integrate through the maintainer's reviewed branch workflow.

## Verification

### Owned source distribution milestones

| Coverage | Result and boundary |
| --- | --- |
| Local Linux x64 | Native unprivileged installation, repeated setup, launcher status/version, both coexistence orders with a synthetic Hermes survivor, overlap and damaged receipt refusal, interrupted package refusal, stale staging and concurrent setup. |
| Hosted Ubuntu x64, macOS Intel and Apple Silicon, Windows x64 | All four native source lanes passed at `be0651faea1ade22597e7da350670ce0d473f7c4`. The fixture checks the retained receipt-admission entry on macOS and Windows and asserts the existing product-command gate. Windows exercises PowerShell and CMD under a standard user. [Native CI](https://github.com/lumesky-nox/elnox-lab/actions/runs/47486700027) |
| Earlier hosted attempt | Ubuntu passed. Both macOS jobs exposed the existing product-command gate. The Windows fixture inherited the administrator's profile paths. The next run exercised the supported native admission route and corrected the Windows account environment. [First native CI](https://github.com/lumesky-nox/elnox-lab/actions/runs/47485860810) |
| Offline fixtures | Deterministic ZIPs from immutable Git objects, changed bytes and missing notices, unsupported targets, independent config validation, checkout ancestry and rollback refusal, concurrent read-only plans, and preserved installation evidence. |
| Pending native capabilities | Linux ARM64 runner evidence, a killed process during Windows or macOS native prefix publication, real Hermes services and installed runtime ownership, ordinary packaged macOS/Windows product commands, and signed upgrades. The tested survivors use synthetic configuration, credentials and runtime markers. |

The final focused Linux suite passed 158 tests with zero failures and one
Windows-only legacy staged-Git case skipped. It covered the source package,
package identity, existing installers and upstream separation. Ruff, staged
repository checks, Bash syntax and actionlint passed.

Two independent preparations of the tested code commit produced the same
ZIP SHA-256 `c5cc8416def4aa423212b30c5f5d99cc6846222e0b026ebe01d05aa84bab8473`.
Its manifest independently verified against
`b9eaf8cf7a4ad2c519efe0c12965da1b8491710b6c6f9cc4617ea74faf03ab5c`.

The touched surfaces are the three `scripts/install-elnox*` wrappers,
`scripts/elnox_distribution.py`, `scripts/elnox_dist/`, the native rehearsal
driver and workflow, and the source-package and release-identity test files.
Adopt the offline verifier first, then have Desktop display the read-only
plan result. The next integration is Alt 1's stable installed-build
observation and source revision enrollment. Owner-selected identities and
native signed receiver verification precede a binary adapter.
In the reviewed integration change, add the agreed integration branch to the
source workflow triggers so it can continue exercising the same test matrix.

On environments with an unmapped or shared-writable system temporary
directory, set `TMPDIR` to an existing account-owned directory outside
installed roots. Native source setup also checks its own prefix, roster and
receipt. The ZIP and config pins identify bytes from an independent trusted
record. Rehearsal sources do not carry production signatures.

### Inherited distribution guard baseline

- The broad focused Python run passed 494 tests across 25 files. It skipped
  15 Windows-only cases on Linux. The final follow-up passed 283 tests across
  13 files after the owning-install and explicit channel authority changes.
  The follow-up included 10 update admission fixtures and 37 distribution
  fixtures. The Python runs overlap.
- Five Electron suites passed 25 tests, including prepared packaging, product
  identity and channel configuration. PowerShell 7.5.4 executed the installer
  refusal and local staging fixtures on Linux. CMD was checked statically.
  Native Windows execution and signed receiver upgrades remain unverified.
- Ruff, ESLint, Bash syntax, PowerShell parsing, the staged code-health and
  blob/line-ending/shim checks, and Git whitespace checks passed. Actionlint
  passed with the inherited Blacksmith `cache-mode` keys excluded. The keys
  were compared with the base and were unchanged.
- Verification used disposable local Git repositories, isolated homes and
  offline package identity probes. Release publication, signing and deployment
  were outside the test runs.
