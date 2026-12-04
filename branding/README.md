# elnox brand and desktop design review

**Recommendation** — Meridian app icon, Mineral palette, Geist typography. The logo, wordmark, lockups, palette and UI direction are proposals for owner review. Fenko is the permanent primary assistant. The letter F shown for Fenko is a temporary text identifier.

| Review | Deliverable |
|---|---|
| App icon concepts | [Comparison sheet](previews/logos.png) · [Five SVGs and 1024 px PNGs](source/candidates/) |
| Platform exports | [Windows, macOS, Linux and web](icons/candidate/) · [Asset contact sheet](previews/contact.png) |
| Visual system | [Three palette directions](previews/palettes.png) · [CSS and JSON tokens](design-system/tokens/) |
| Desktop mockups | [Dark](previews/dark/) · [Light](previews/light/) · [Interaction states and compact window](previews/states/) |
| Product branding | [Outlined wordmarks](source/wordmark/) · [Lockups](assets/lockups/) · [GitHub](assets/github/) · [Web](assets/web/) · [Documentation](assets/documentation/) |
| Alt 2 handoff | [UI specification](handoff/ui-guidelines.md) · [Integration guide](handoff/integration-guide.md) · [Asset inventory](handoff/asset-inventory.md) · [Verification](handoff/verification.md) |

The original `elnox-app-logo-approved.png` was unavailable. Its slot in the comparison sheet records the description from the brief. The three icon files currently used in the desktop repository show inherited artwork and are distinct from that description. Direct comparison, original image cleanup, and vector-fidelity measurements require the original file.

## Open the interactive mockups

From the repository root, serve the branding folder with `python -m http.server 3000 --bind 127.0.0.1 --directory branding` and open `http://127.0.0.1:3000/previews/` locally. The preview uses local assets and sample data. Its provider form simulates verification, and the chat controls preview sample UI states.

## Reproduce the exports

Use Node.js 24, Chromium, and Python with Pillow and fontTools. The Node tools in `tools/` have a dedicated lockfile.

```sh
npm ci --prefix tools
python tools/make-tokens.py
python tools/make-marks.py
node tools/make-icons.mjs
node tools/render.mjs
python tools/verify.py
```

Run these commands from `branding/`. Set `ELNOX_CHROMIUM` to the executable path if Chromium is installed outside `/usr/bin/chromium`. Pass one of the source file stems to `make-icons.mjs` to regenerate the platform containers for that candidate. The screenshots, website art and lockups use Meridian explicitly as the recommendation for this review. Update those references together after selection.

The exact DesignHub repository in the brief returned HTTP 404 and the connected repository search found no installed match. The source, tokens and export scripts in this branch are the portable fallback.
