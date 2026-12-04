# Verification

## Export checks

- Parsed all SVG masters, wordmarks, lockups, and the Lucide sprite as XML.
- Decoded the transparent PNGs and verified dimensions and edge alpha. At 16 px, Lanczos antialiasing leaves at most very low alpha in a corner pixel. Source masters and platform artwork retain the same letterform.
- Parsed Windows and favicon ICO directories and decoded every embedded frame. Frame RGBA pixels matched the corresponding exported PNGs.
- Parsed the ICNS header and chunk table, decoded the PNG frames, and checked the legacy 16/32 px RGB and alpha chunk pairs. The 1024 px chunk matched the padded macOS master.
- Visually reviewed the five original candidates on dark and light surfaces at 16, 24 and 32 px. Compared outlines at presentation size and reviewed the screenshots, artwork and small documentation lockup.
- Checked the artwork dimensions, typography assets, same-role theme keys, CSS-to-JSON values, and the relative imports used by the rendered pages.

## Desktop mockup checks

Headless Chromium exercised keyboard entry and skip-to-content, compact sidebar expansion, reconnect with draft retention, streaming and stop, tool details, and provider visibility and validation states. All four screens passed the horizontal-overflow check at 720, 880, 1280 and 1440 CSS px with reduced motion enabled. The main dark and light screenshots were captured at 1440 × 900 CSS px and exported at 2160 × 1350.

## Contrast measured in sRGB

Ratios are minima across the tested surface pairs. Accent button includes hover and active fills. Field boundary uses the dedicated control border. The hairline border serves decorative separation.

| Theme | Text | Muted | Accent button | Status | Field boundary | Focus |
|---|---:|---:|---:|---:|---:|---:|
| Dark | 7.18:1 | 5.18:1 | 9.29:1 | 9.13:1 | 3.48:1 | 9.37:1 |
| Light | 6.66:1 | 4.99:1 | 8.49:1 | 6.61:1 | 3.23:1 | 4.72:1 |

The first-pass palette boards use app text pairs of 15.50 / 16.22 for Mineral, 15.51 / 15.36 for Slate, and 15.29 / 15.87 for Parchment, dark then light. Only Mineral was developed into a full semantic system.

## Review limitations

The original PNG was unavailable, so visual fidelity, overlays and differences against the reference remain open. The native operating-system shell checks and integration accessibility tests require an approved build. The provider and chat states in the browser are simulated examples. No native DesignHub backup was produced because the supplied project endpoint was unavailable.
