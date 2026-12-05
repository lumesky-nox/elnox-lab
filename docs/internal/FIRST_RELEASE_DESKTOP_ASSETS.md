# First-release Desktop asset review

The reviewed Linux x64 build used source commit
`2fb8154cb828a75e9bfdfe3125fc570ac00ef04c`, tree
`2d6609bf013723e1317eff5c9a89e77ef5457c2b`. The existing inspection ASAR
verified all 1,137 members, including its unpacked binding. The asset
ledger is canonical JSON with SHA-256
`e8c60f9b5c65f3afa71e479d34f47bf6b79a5d996ac74b70b328c0caaf20a3a1`.
Each ledger entry records the bytes, matched origin and version, author
where established, license evidence, notice requirements and release
eligibility. The review reused the original ASAR and replayed only the
Vite renderer in memory to trace the emitted CSS.
[File-level ledger](FIRST_RELEASE_DESKTOP_ASSETS.json)

## Coverage and license evidence

| Observed input | Evidence and required notice |
| --- | --- |
| KaTeX 0.19.0, 59 standalone font files and one CSS-embedded font | The fonts match the lock-pinned npm tarball. Font name records identify Design Science and Khan Academy, OFL 1.1 and the applicable Reserved Font Names. Ship the OFL text and recorded font attribution. Retain the separate MIT notice for the KaTeX code. |
| JetBrains Mono 2.305, three WOFF2 files | All three match upstream bytes at `19371302b95d218af43299bce79ddbddd0bc364d` and embed the JetBrains Mono authors' OFL 1.1 notice. Ship the exact upstream OFL and retained font attribution. The archived OFL copy decodes to the untouched upstream text. The Apache-2.0 comment in `src/styles.css:95` is incorrect for these bytes. |
| Codicon 0.0.45, one WOFF2 file | The font matches the lock-pinned npm tarball. Preserve Microsoft / VS Code Codicons attribution and CC BY 4.0 for the font, with the package's separate MIT code notice. The archived notice copies decode to the original CRLF bytes. |
| Lucide React 0.577.0 | Both the Lucide icon factory and the Puzzle glyph's exact upstream SVG path are present in `dist/assets/thread-BfSUeHm4.js`. Preserve the package's exact ISC notice and included MIT attribution. The ledger pins the glyph path and its compiled chunk. |
| Electron 44.10.2 and Chromium | Preserve `LICENSE` and `LICENSES.chromium.html` from the exact pinned Linux x64 Electron ZIP. The ledger records both upstream locations and byte hashes. |
| Hermes-derived source | Preserve the exact root `LICENSE` and `docs/internal/UPSTREAM.md` from the built revision. Source licensing and asset redistribution require distinct evidence. |

The 94 physical renderer assets comprise 63 fonts, 23 images including
one SVG, and eight compiled stylesheets. The stylesheet
`dist/assets/thread-CInMK04g.css` also contains the byte-identical
`KaTeX_Size3-Regular.woff2` data URL. No standalone audio or video was
present. The 75 tracked packaging-side artwork inputs include the DMG
background found in this review, 62 AppX variants and the Icon Composer
recipe. The owner still needs to select authorized platform icons.
[Exact notices and font attributions](first-release-notices/)
[JetBrains Mono upstream](https://github.com/JetBrains/JetBrainsMono/tree/19371302b95d218af43299bce79ddbddd0bc364d)

## Compiled stylesheet attribution

All eight final CSS outputs reproduced byte for byte. The original output
contains no CSS source maps. The Vite replay records the modules supplied
to each CSS emitter and the stylesheets Tailwind resolves as dependencies.
The ledger records the ordered direct modules, original Vite manifest
hash, compiled SHA-256 and each source member's hash. The original CSS
was also checked against the 1,137-member inspection ASAR. The isolated
comparison that omits only the `@tailwindcss/typography` directive changed
the thread stylesheet and left the other seven CSS outputs byte-identical.
There are zero unresolved stylesheet source contributors at this scope.

| Emitted CSS under `dist/assets/` | Direct source and package inputs |
| --- | --- |
| `capabilities-yvkYnyCi.css` | Capabilities page, masonry, cards and catalog discovery. References the wing SVG. |
| `glyph-spinner-DL5QKO4M.css` | `components/ui/glyph-spinner.css`. |
| `main-cKOFpYun.css` | Kanban, first-run copy, chat status stack and drawer, tips, butterbar, and `@xterm/xterm` 6.0.0. |
| `thread-CInMK04g.css` | `src/styles.css` and thread timeline. Tailwind CSS 4.3.3, Tailwind Typography 0.5.20, tw-shimmer 0.4.13, KaTeX 0.19.0 and Codicons 0.0.45 contribute. References the 63 standalone fonts and wing SVG, and embeds the extra KaTeX font. |
| `tooltip-BNbTfSqe.css` | `components/ui/tooltip.css`. |
| `tour-D1DXKwZ-.css` | `lib/tour/app-tour.css` and Driver.js 1.9.0. The separately imported raw preview CSS uses the same package notice. |
| `use-pet-zoom-gesture-BSUmG2fU.css` | `components/particles/particle-field.css`. |
| `wake-indicator-root-DH8JPTry.css` | `app/wake-indicator/wake-indicator.css`. |

New exact MIT notice files cover xterm.js, Driver.js, tw-shimmer and the
byte-identical notices of Tailwind CSS and Tailwind Typography. Reuse the
existing KaTeX code and Codicons code notices for their CSS, along with
the separate font license files and the source `LICENSE` and `UPSTREAM.md`.
The package rows bind the selected archives to lockfile SHA-512 values and
hash the actual input members. The wing SVG's artwork rights remain open.
[Exact notices](first-release-notices/)

Replay with Node 26.12.1 and the frozen pnpm install at the inspected source
revision. Supply the matching repo and preserved Vite output directory to
the evidence script. Append `--without-typography` to reproduce the isolated
comparison. The script outputs member evidence and leaves the preserved
compiled output unchanged. [Stylesheet trace script](trace-first-release-stylesheets.mjs)

```sh
node docs/internal/trace-first-release-stylesheets.mjs "$reviewed_source" "$original_dist"
```

## Artwork decisions

| Class | Count | First-release dependency |
| --- | ---: | --- |
| A. Required renderer assets | 4 | Apple-touch/window fallback, both light and dark shared brand marks, and the wing SVG used by the startup failure screen and catalog. Preserve the uses with authorized bytes. |
| B. Optional renderer assets | 9 | Four curated catalog illustrations, four billing thumbnails, and the preference-controlled chat backdrop. Keep the inherited features and obtain authorized bytes for their visual assets. |
| C. Packaging-selected inputs | 71 | 62 Windows AppX assets, four macOS Icon Composer inputs including its recipe, the PNG/ICO/ICNS platform icon candidates and two DMG assets. The Windows ICO also has a packaged window-icon fallback. |
| D. Unreferenced or uncertain | 14 | Ten public Hermes images copied by Vite, three standalone dark icon variants with generation or diagnostic references, and one dev-only macOS Dock icon. |

The 98 paths lead to 81 clearance decisions. Sixteen exact-digest groups
contain 33 paths. Each group carries its source paths, practical uses and
available owner actions. For example, the Apple-touch asset and Linux
icon share one digest, as do matching AppX base and light-unplated files.
The `artwork_clearance` entries remain blocked pending rights, a replacement
or an approved exclusion. An exclusion for one packaging path does not
clear a matching required renderer asset. [Owner decision data](FIRST_RELEASE_DESKTOP_ASSETS.json)

### Exclusion candidates

- A Linux-only offline package can omit AppX, Icon Composer, ICNS, ICO and
  DMG resources. The Linux renderer's Apple-touch copy still needs clearance.
- A macOS ZIP-only artifact can omit the DMG volume icon and TIFF background.
  An ICNS-only target can omit the Composer set once the owner chooses that
  compatibility profile. Keep the legacy ICNS where the build consumes it.
- An installed macOS build can omit `assets/icon-mac.png`. The Dock override
  is guarded to unpackaged runs. The three standalone dark icons are
  exclusion candidates once the reviewed package whitelist and side-by-side
  verification account for the retained Icon Composer appearance layers.
- The eight public frames, `hermes-sprite.png` and `hermes.png` have no
  located renderer, CSS or main filename references. The pet uses gateway
  sprites. Keep these copied files blocked until the Desktop owner confirms
  that the selected entry points and dynamic callers permit exclusion.

### Replacement contract

The Desktop source owner submits an immutable source revision, output paths
and target variants, rights holder and authorization evidence, required
notices, and an expected digest for each replacement. For exclusions,
specify the target packaging recipe, all affected paths and the inherited
surfaces to verify. The release owner records the decision against each
digest group and approves platform icon and installer format selection.

Seal the authorized replacement using the existing application manifest.
The reviewer checks the emitted bytes, CSS references and notices against
the evidence and issues a fresh independent asset-review pin. Recreate the
trust record with both new pins and verify the staged inventory. A local
replacement fixture confirmed that the old application pin, old asset
bytes and old review pin each fail. The inspected ledger retains
`status: blocked` and has no selected platform icon.

## Targeted Desktop source handoff

Paths below are relative to `apps/desktop/` at the inspected revision.

| Classification | Source and context | Owner action |
| --- | --- | --- |
| Product-facing | `src/main.tsx:67` sets the document title for the dedicated HUD window. The string `Hermes HUD` is in compiled `main-DuZckchQ.js`. | Use `elnox desktop HUD` in elnox mode. Coordinate the title with the native HUD and window-selection behavior and preserve stock Hermes behavior. |
| Product-facing | `src/app/session/hooks/use-prompt-actions/browser-manage-refusal.ts:8` shows Webapp users the instruction to run the browser action from `Hermes Desktop or the CLI` on the host. The text is in compiled `thread-BfSUeHm4.js`. | Use `elnox desktop` and `elnox CLI` in elnox mode, including the reference to the host agent in that message. |
| Product-facing | `src/app/gateway/hooks/use-gateway-boot.ts:1207` returns a JSON-RPC fallback reading `Hermes Desktop cannot answer …` in compiled `main-DuZckchQ.js`. | Brand this diagnostic for the selected product and retain its protocol behavior. |
| Product-facing | `src/components/brand-mark.tsx:18` displays the light or dark Nous mark. `electron/main.ts:1410–1413` derives the application and HUD names and falls back to `Hermes`. | Use owner-approved logo bytes and ensure approved elnox startup selects the correct identity. `index.html:11` already names `elnox`. |
| Technical compatibility | `electron/main.ts:1796` uses `com.nousresearch.hermes` as the legacy fallback. IPC bridge names such as `window.hermesDesktop`, profile storage and protocol identifiers are technical interfaces. | Preserve inherited compatibility and select separate approved elnox platform IDs through the startup and packaging contracts. |
| License and attribution | Root `LICENSE`, `docs/internal/UPSTREAM.md` and the upstream notices contain valid Hermes and third-party names. | Preserve verbatim. Update the JetBrains Mono CSS comment to reflect the verified font license. |
| Historical documentation | Existing Hermes history and compatibility references document earlier behavior. | Keep historical context and review individual strings before retitling them. |

The approved product spelling is `elnox desktop`. The remaining product
labels are `elnox`, `elnox agent`, `elnox CLI`, `elnox ACP` and
`elnox-acp`. The release keeps the inherited interface and the existing
**Fenko → scout → echo → null** roster. [Desktop source](https://github.com/lumesky-nox/elnox-lab/tree/2fb8154cb828a75e9bfdfe3125fc570ac00ef04c/apps/desktop)
