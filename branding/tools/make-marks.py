"""Generate outlined logo candidates and typeset wordmarks. Requires fontTools."""
from pathlib import Path
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = {
    "01-meridian": ("Meridian", "#101211", "#F8F9F6",
        '<path fill-rule="evenodd" d="M64 32C83 32 97 46 97 65V69H46C48 80 55 86 66 86C74 86 81 83 86 77L95 85C88 93 78 97 65 97C44 97 31 83 31 65C31 46 45 32 64 32ZM46 58H83C81 48 74 43 64 43C55 43 48 49 46 58Z"/>'),
    "02-circuit": ("Circuit", "#161A1C", "#EEF1F2",
        '<path d="M39 65H89V56C89 46 82 40 73 40H54C44 40 38 46 38 56V72C38 81 44 88 54 88H84" fill="none" stroke="#EEF1F2" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'),
    "03-rake": ("Rake", "#DCE9E0", "#192921",
        '<path d="M37 71L88 53C83 43 74 38 63 39C49 39 38 51 38 65C38 79 49 90 64 90C74 90 83 86 89 80" fill="none" stroke="#192921" stroke-width="13" stroke-linecap="square" stroke-linejoin="round"/>'),
    "04-press": ("Press", "#22201E", "#F7ECDB",
        '<path fill-rule="evenodd" d="M93 61L91 67H49C50 79 56 87 69 87C78 87 84 84 90 78L94 82C87 92 77 97 63 97C43 97 30 84 30 67C30 48 46 32 66 32C83 32 93 42 93 61ZM49 60H76C77 46 72 39 64 39C56 39 51 46 49 60Z"/>'),
    "05-facet": ("Facet", "#101619", "#DCE7EB",
        '<path fill-rule="evenodd" d="M48 35H82L97 50V70H46V76L53 83H88V95H48L32 79V51L48 35ZM53 47L46 54V58H83V54L76 47H53Z"/>'),
}

for slug, (name, tile, ink, shape) in CANDIDATES.items():
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="1024" height="1024" role="img">
  <title>elnox — {name} app icon candidate</title>
  <rect x="4" y="4" width="120" height="120" rx="26" fill="{tile}"/>
  <g fill="{ink}">{shape}</g>
</svg>
'''
    (ROOT / "source/candidates" / f"{slug}.svg").write_text(svg)

font = TTFont(ROOT / "tools/node_modules/geist/dist/fonts/geist-sans/Geist-SemiBold.ttf")
glyphs = font.getGlyphSet()
cmap = font.getBestCmap()
cursor = 0
paths = []
extents = []
for letter in "elnox":
    glyph = glyphs[cmap[ord(letter)]]
    pen = SVGPathPen(glyphs)
    bounds = BoundsPen(glyphs)
    glyph.draw(pen)
    glyph.draw(bounds)
    left, bottom, right, top = bounds.bounds
    extents.append((cursor + left, -top, cursor + right, -bottom))
    paths.append(f'<path transform="translate({cursor} 0) scale(1 -1)" d="{pen.getCommands()}"/>')
    cursor += glyph.width - 45

x = min(b[0] for b in extents)
y = min(b[1] for b in extents)
width = max(b[2] for b in extents) - x
height = max(b[3] for b in extents) - y
for theme, ink in {"light": "#141915", "dark": "#F0F2EE", "black": "#000000", "white": "#FFFFFF"}.items():
    outline = "\n  ".join(paths)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {width} {height}" width="{width}" height="{height}" role="img">
  <title>elnox wordmark proposal</title>
  <g fill="{ink}">
  {outline}
  </g>
</svg>
'''
    (ROOT / "source/wordmark" / f"elnox-{theme}.svg").write_text(svg)

def inner_svg(filename):
    source = filename.read_text()
    return source[source.index(">") + 1:source.rfind("</svg>")]

output = ROOT / "assets" / "lockups"
output.mkdir(parents=True, exist_ok=True)
mark = inner_svg(ROOT / "source" / "candidates" / "01-meridian.svg")
for theme in ("light", "dark", "black", "white"):
    word_path = ROOT / "source" / "wordmark" / f"elnox-{theme}.svg"
    word = inner_svg(word_path)
    for scale, word_start in (("horizontal", 76), ("compact", 69)):
        width_svg = word_start + 132 + 8
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width_svg} 64" width="{width_svg}" height="64" role="img">
  <title>elnox {scale} lockup proposal</title>
  <svg x="0" y="0" width="64" height="64" viewBox="0 0 128 128">{mark}</svg>
  <svg x="{word_start}" y="10" width="132" height="44" viewBox="{x} {y} {width} {height}">{word}</svg>
</svg>
'''
        (output / f"{scale}-{theme}.svg").write_text(svg)
