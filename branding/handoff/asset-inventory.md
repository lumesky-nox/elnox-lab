# Asset inventory

All rendered artwork in this delivery is for owner review.

| Asset | Location and use |
|---|---|
| Five candidate masters | [SVG source and 1024 px transparent PNG](../source/candidates/). Meridian, Circuit, Rake, Press and Facet each have a distinct vector letterform. |
| Review-size samples | [16, 24 and 32 px](../previews/icon-samples/) paired on light and dark surfaces in the [comparison sheet](../previews/logos.png). |
| Cross-platform candidate master and resizes | [PNG source set](../icons/candidate/png/). 16, 24, 32, 48, 64, 128, 180, 192, 256, 512 and 1024 px. |
| Windows candidate | [Multi-resolution ICO](../icons/candidate/windows/elnox-candidate.ico). 16, 24, 32, 48, 64, 128 and 256 px. |
| macOS candidate | [ICNS](../icons/candidate/macos/elnox-candidate.icns) and [padded 1024 px PNG](../icons/candidate/macos/elnox-candidate-1024.png). The rounded tile occupies about 83% of the canvas width, using uniform scaling of the mark. |
| Linux candidate | [Transparent PNGs](../icons/candidate/linux/) at 16, 24, 32, 48, 64, 128, 256 and 512 px. |
| Web candidate | [Favicon and app icons](../icons/candidate/web/). ICO at 16, 32 and 48 px. PNG favicons at 16, 32 and 48 px, 180 px Apple touch art, plus 192 and 512 px general app icons. Use these as `purpose: any` icons where a web manifest is needed. |
| Wordmark | [Outlined wordmark SVGs](../source/wordmark/) in light-surface, dark-surface, pure black, and pure white treatments. |
| Lockups | [Outlined SVGs](../assets/lockups/) in horizontal and compact forms with matching wordmark inks. Keep original tile colors. Use at least 8 px clear space at standard sizes. Use standalone logo at smaller icon-only positions. |
| GitHub, web and docs | [README and social](../assets/github/), [Open Graph](../assets/web/), [documentation header and small transparent lockup](../assets/documentation/). |
| Design assets | [Tokens](../design-system/tokens/), [Geist fonts](../design-system/fonts/), and [Lucide sprite](../design-system/icons/). |
| Desktop previews | [Dark](../previews/dark/) and [light](../previews/light/) shell/chat, settings, provider setup and agents. [State previews](../previews/states/) cover empty, streaming, disconnect/retry, provider error and compact width. |
| Design review | [Contact sheet](../previews/contact.png), [palette sheet](../previews/palettes.png), and [HTML source](../previews/index.html). |

## Candidate assessment

| Direction | Small-size result | Tradeoff |
|---|---|---|
| **Meridian** | Wide opening and a readable horizontal bar at 16 px. | Closest in spirit to the described monochrome reference. The squared crossbar and asymmetric terminal give the custom drawing a controlled profile. |
| Circuit | Rounded rectangular counter stays legible. | The extended lower return reads more like a technical wordmark. |
| Rake | Large stroke remains visible with an angled bar. | Diagonal antialiasing softens the counter, and the light carrier separates less from a light launcher. |
| Press | Letterform reads well at 24 and 32 px. | Its finer shoulder and heavier stem become uneven at 16 px. |
| Facet | Strong silhouette and clear straight bar at small sizes. | The corners give it a harder visual character than the surrounding desktop system. |
| Original reference | Source unavailable. | A visual comparison requires the authoritative PNG. |

## Production tools and licenses

- **npm-icon-gen 6.0.0** produced the ICO, ICNS and favicon container, and sharp 0.35.6 rendered and sampled vectors. The exact versions are pinned in the dedicated tooling lockfile. [npm-icon-gen](https://github.com/akabekobeko/npm-icon-gen)
- **Bjango Templates** supplied platform specifications for common Windows frames, macOS ICNS sizing and alpha, and favicon sizes. The macOS padding is a review choice for these candidates, and platform-specific native design files were unnecessary for this pack. [Icon sizes](https://github.com/bjango/Bjango-Templates/blob/main/Help/Icon%20Sizes.md) · [Bjango BSD license](https://github.com/bjango/Bjango-Templates/blob/main/Help/License.md)
- **Geist 1.7.0** is redistributed under the SIL Open Font License 1.1 with its original notice. [Bundled OFL](../design-system/fonts/OFL.txt) · [Geist](https://github.com/vercel/geist-font)
- **Lucide 0.577.0** paths in the preview sprite are distributed with their ISC / MIT notices. [Bundled notice](../design-system/icons/LICENSE.txt) · [Lucide](https://lucide.dev/license)
- **DesignHub** returned 404 at the supplied URL. The connected GitHub installation had no matching repository. Export modules, browser workflows, and a native backup could not be verified. The SVG, raster, JSON, CSS and source folders provide a portable package. [Supplied DesignHub URL](https://github.com/yakew7/DesignHub)
