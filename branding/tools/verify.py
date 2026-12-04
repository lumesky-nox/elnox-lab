"""Validate generated branding files. Requires Pillow."""
from io import BytesIO
from pathlib import Path
import json
import re
import struct
import xml.etree.ElementTree as ET
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ICONS = ROOT / "icons/candidate"
TOKENS = ROOT / "design-system/tokens"

def rgba(filename, size):
    with Image.open(filename) as original:
        original.load()
        assert original.size == (size, size), (filename, original.size)
        assert "A" in original.getbands(), (filename, original.mode)
        assert original.getchannel("A").getextrema() == (0, 255), filename
        assert all(original.getpixel(point)[3] <= 2 for point in
                   ((0, 0), (size - 1, 0), (0, size - 1), (size - 1, size - 1))), filename
        return original.copy()

def check_ico(path, sizes):
    data = path.read_bytes()
    assert struct.unpack_from("<3H", data) == (0, 1, len(sizes)), path
    with Image.open(path) as container:
        assert container.ico.sizes() == {(size, size) for size in sizes}, path
        for index in range(len(sizes)):
            w, h, _, reserved, planes, bits, length, offset = struct.unpack_from("<4B2H2I", data, 6 + index * 16)
            size = w or 256
            assert size == (h or 256) and reserved == 0 and planes in (0, 1) and bits == 32, path
            assert offset >= 6 + 16 * len(sizes) and offset + length <= len(data), path
            frame = container.ico.getimage((size, size)).convert("RGBA")
            expected = rgba(ICONS / "png" / f"{size}.png", size)
            assert frame.tobytes() == expected.tobytes(), (path, size)

def check_icns(path):
    data = path.read_bytes()
    assert struct.unpack_from(">4sI", data) == (b"icns", len(data)), path
    size_by_code = {b"ic07": 128, b"ic08": 256, b"ic09": 512, b"ic10": 1024,
                    b"ic11": 32, b"ic12": 64, b"ic13": 256, b"ic14": 512}
    legacy = {b"is32", b"s8mk", b"il32", b"l8mk"}
    seen = set()
    offset = 8
    while offset < len(data):
        code, length = struct.unpack_from(">4sI", data, offset)
        assert length > 8 and offset + length <= len(data) and code not in seen, code
        payload = data[offset + 8:offset + length]
        if code in size_by_code:
            frame = rgba(BytesIO(payload), size_by_code[code])
            if code == b"ic10":
                assert frame.tobytes() == rgba(ICONS / "macos/elnox-candidate-1024.png", 1024).tobytes()
        else:
            assert code in legacy and (code != b"s8mk" or len(payload) == 16 ** 2), code
        seen.add(code)
        offset += length
    assert seen == set(size_by_code) | legacy, seen
    return [16, 32, 64, 128, 256, 512, 1024]

def luminance(color):
    def linear(channel):
        return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
    rgb = [linear(int(color[i:i+2], 16) / 255) for i in (1, 3, 5)]
    return sum(channel * weight for channel, weight in zip(rgb, (0.2126, 0.7152, 0.0722)))

def contrast(first, second):
    dark, light = sorted([luminance(first), luminance(second)])
    return (light + 0.05) / (dark + 0.05)

def verify_tokens():
    token = json.loads((TOKENS / "elnox.tokens.json").read_text())
    css = (TOKENS / "elnox.tokens.css").read_text()
    assert set(token["color"]["dark"]) == set(token["color"]["light"])
    def check_css(prefix, values):
        for name, value in values.items():
            variable = f"{prefix}-{name}"
            if isinstance(value, dict):
                check_css(variable, value)
            else:
                assert f"  --elnox-{variable}: {value};" in css, variable
    for name in ("space", "radius", "border", "layout", "font", "type", "motion", "icon"):
        check_css(name, token[name])
    base = ["app", "sidebar", "surface", "elevated", "hover", "selected", "active"]
    print("| Theme | Text min | Muted min | Accent button min | Status min | Field boundary min | Focus min |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for mode, color in token["color"].items():
        check_css("color", color)
        check_css("shadow", token["shadow"][mode])
        for value in color.values():
            assert re.fullmatch(r"#[0-9A-F]{6}([0-9A-F]{2})?", value), value
        tests = [
            ((foreground, background) for foreground in ("text", "secondary") for background in base),
            (("muted", background) for background in base),
            (("on-accent", background) for background in ("accent", "accent-hover", "accent-active")),
            ((foreground, background) for foreground in ("success", "info", "warning", "error") for background in ("app", "surface", "elevated")),
            (("control-border", background) for background in ("app", "sidebar", "surface", "elevated")),
            (("focus", background) for background in base),
        ]
        scores = [min(contrast(color[a], color[b]) for a, b in pairs) for pairs in tests]
        assert all(score >= minimum for score, minimum in zip(scores, (4.5, 4.5, 4.5, 4.5, 3, 3))), (mode, scores)
        print(f'| {mode.title()} | ' + " | ".join(f"{score:.2f}:1" for score in scores) + " |")
    for name, modes in token["palette-proposals"].items():
        scores = [contrast(colors[0], colors[3]) for colors in modes.values()]
        assert all(score >= 4.5 for score in scores), (name, scores)
        print(f"{name} proposal text on app, dark/light: " + " / ".join(f"{score:.2f}:1" for score in scores))

def verify_images():
    for master in (ROOT / "source/candidates").glob("*-1024.png"):
        rgba(master, 1024)
        for size in (16, 24, 32):
            sample = ROOT / "previews/icon-samples" / master.name.replace("1024", str(size))
            rgba(sample, size)
    assert len(list((ROOT / "source/candidates").glob("*-1024.png"))) == 5
    for image in (ICONS / "png").glob("*.png"):
        rgba(image, int(image.stem))
    for platform in ("linux", "web"):
        for image in (ICONS / platform).glob("*.png"):
            size = int(re.search(r"\d+$", image.stem).group())
            assert image.read_bytes() == (ICONS / "png" / f"{size}.png").read_bytes(), image

    selected = json.loads((ICONS / "candidate.json").read_text())["candidate"]
    assert rgba(ICONS / "png/1024.png", 1024).tobytes() == rgba(ROOT / "source/candidates" / f"{selected}-1024.png", 1024).tobytes()
    check_ico(ICONS / "windows/elnox-candidate.ico", [16, 24, 32, 48, 64, 128, 256])
    check_ico(ICONS / "web/favicon.ico", [16, 32, 48])
    mac = check_icns(ICONS / "macos/elnox-candidate.icns")
    print(f"ICNS verified sizes: {mac}")
    expected = {
        "assets/github/readme-banner.png": (1440, 400), "assets/github/social-preview.png": (1280, 640),
        "assets/web/open-graph.png": (1200, 630), "assets/documentation/header.png": (1280, 280),
        "assets/documentation/elnox-small.png": (220, 72),
        **{f"previews/{theme}/{screen}.png": (2160, 1350) for theme in ("dark", "light")
           for screen in ("chat", "settings", "setup", "agents")},
        "previews/states/compact-window.png": (1320, 1050),
        **{f"previews/states/{name}.png": (1680, 1230) for name in ("chat-empty", "chat-error", "chat-streaming", "provider-error")},
    }
    for path, size in expected.items():
        with Image.open(ROOT / path) as image:
            image.verify()
            assert image.size == size, path

for folder in ("source", "assets", "design-system"):
    for svg in (ROOT / folder).rglob("*.svg"):
        assert ET.parse(svg).getroot().tag == "{http://www.w3.org/2000/svg}svg", svg
verify_images()
verify_tokens()
print("Candidate PNGs, SVGs, platform containers, marketing dimensions and tokens passed.")
