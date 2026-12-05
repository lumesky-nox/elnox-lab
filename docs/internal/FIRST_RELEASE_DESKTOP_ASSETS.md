# First-release Desktop asset review

The reviewed Linux x64 build used source commit
`2fb8154cb828a75e9bfdfe3125fc570ac00ef04c`, tree
`2d6609bf013723e1317eff5c9a89e77ef5457c2b`. The existing inspection ASAR
verified all 1,137 members, including its unpacked binding. The asset
ledger is canonical JSON with SHA-256
`2b157966892d193abbe8f908eee2cfcb1bd12a2d55d214647cffda473e404514`.
Each ledger entry records the bytes, matched origin and version, author
where established, license evidence, notice requirements and release
eligibility. This review reused the compiled outputs and performed no
build, installation or gateway startup.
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
present. The 74 tracked Electron artwork records cover application icons,
AppX variants, macOS icon sources and the DMG volume icon. The source
artwork records identify possible packaging inputs. The release platform
icon is still unselected.
[Exact notices and font attributions](first-release-notices/)
[JetBrains Mono upstream](https://github.com/JetBrains/JetBrainsMono/tree/19371302b95d218af43299bce79ddbddd0bc364d)

## Redistribution blockers

- The 23 renderer images match tracked bytes. Release needs asset-specific
  rights for the catalog illustrations (including
  `website/static/img/catalog/official-art.jpg` and related cards and
  feature art), the wing SVG, `public/ds-assets/filler-bg0.jpg`, the
  Hermes sprites and frames, the Nous marks and `dist/apple-touch-icon.png`.
  The ledger identifies every emitted path, matching source path and
  blocker.
- All eight generated CSS files need a complete source/package notice map
  for the aggregate stylesheets. The review identifies their Vite links,
  relative references and the verified inline KaTeX font.
- The 74 packaging artwork inputs need reviewed rights and the owner's
  platform icon selection. Provide authorization for the exact bytes, or
  have the Desktop owner supply existing authorized replacements and
  regenerate the affected assets with their notice map. The inspected
  Linux icon `apps/desktop/assets/icon.png` is an unapproved input.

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
