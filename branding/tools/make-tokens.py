"""Export the proposed semantic tokens as JSON and scoped CSS."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1] / "design-system" / "tokens"
DARK = {
    "app": "#171A18", "sidebar": "#131613", "surface": "#1C201D", "elevated": "#222722",
    "hover": "#262C27", "active": "#303831", "selected": "#29352D",
    "text": "#EEF2ED", "secondary": "#C0CAC1", "muted": "#A0ADA2",
    "accent": "#B8DEC3", "accent-hover": "#C9EAD2", "accent-active": "#A3D1AF", "on-accent": "#15261A",
    "border": "#353E36", "control-border": "#6D7D6E", "focus": "#C1EDCD",
    "error": "#FFB7AD", "warning": "#F3CE88", "success": "#ABDFB7", "info": "#ABCDE7",
    "disabled": "#7D8A7E", "disabled-bg": "#222722", "scrim": "#080B09B3"
}
LIGHT = {
    "app": "#F8F9F6", "sidebar": "#EFF2ED", "surface": "#FFFFFF", "elevated": "#FFFFFF",
    "hover": "#E9EEE8", "active": "#D9E3DA", "selected": "#E0EBE1",
    "text": "#171D18", "secondary": "#414E43", "muted": "#526154",
    "accent": "#24563D", "accent-hover": "#19452F", "accent-active": "#103522", "on-accent": "#FFFFFF",
    "border": "#CCD6CC", "control-border": "#7A8A7B", "focus": "#206E46",
    "error": "#9A2925", "warning": "#775007", "success": "#246442", "info": "#255E83",
    "disabled": "#788479", "disabled-bg": "#E9EEE8", "scrim": "#19241D66"
}
SCALE = {
    "space": {str(px): f"{px}px" for px in (0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 48, 56, 64, 72)},
    "radius": {"small": "4px", "control": "8px", "panel": "12px", "round": "999px"},
    "border": {"hairline": "1px", "focus": "2px", "focus-offset": "2px"},
    "layout": {"sidebar": "248px", "rail": "56px", "transcript": "704px", "toolbar": "56px",
               "control": "36px", "control-compact": "32px", "target-min": "24px", "page-gutter": "32px"},
    "font": {"ui": 'Geist, system-ui, "Segoe UI", sans-serif',
             "mono": '"Geist Mono", ui-monospace, Consolas, monospace'},
    "type": {
        "wordmark": {"size": "22px", "line": "28px", "weight": 600, "tracking": "-0.045em"},
        "page": {"size": "28px", "line": "36px", "weight": 600, "tracking": "-0.035em"},
        "section": {"size": "18px", "line": "26px", "weight": 600, "tracking": "-0.02em"},
        "panel": {"size": "15px", "line": "22px", "weight": 600, "tracking": "0"},
        "body": {"size": "14px", "line": "22px", "weight": 400, "tracking": "0"},
        "transcript": {"size": "15px", "line": "25px", "weight": 400, "tracking": "0"},
        "label": {"size": "13px", "line": "20px", "weight": 500, "tracking": "0"},
        "meta": {"size": "12px", "line": "18px", "weight": 400, "tracking": "0"},
        "mono": {"size": "13px", "line": "21px", "weight": 400, "tracking": "0"}
    },
    "motion": {"hover": "100ms", "panel": "160ms", "dialog": "140ms", "progress": "180ms",
               "ease": "cubic-bezier(.2, .7, .2, 1)", "reduced": "0ms"},
    "icon": {"inline": "16px", "control": "18px", "navigation": "18px", "empty": "24px", "stroke": 1.75}
}
SHADOW = {"dark": {"overlay": "0 8px 24px #00000059"}, "light": {"overlay": "0 8px 24px #14261B1A"}}
DATA = {
    "status": "owner-review",
    "selection": "Mineral",
    "color": {"dark": DARK, "light": LIGHT},
    "shadow": SHADOW,
    **SCALE,
    "interaction": {
        "hover": "color.hover", "active": "color.active", "selected": "color.selected",
        "focus": "color.focus", "disabled-text": "color.disabled", "disabled-fill": "color.disabled-bg",
        "loading": "retain width, expose busy state and prevent duplicate submit"
    },
    "palette-proposals": {
        "Mineral": {"dark": ["#171A18", "#222722", "#B8DEC3", "#EEF2ED"], "light": ["#F8F9F6", "#EFF2ED", "#24563D", "#171D18"]},
        "Slate": {"dark": ["#171B21", "#252D37", "#B4CBEE", "#EFF3F8"], "light": ["#F7F9FC", "#EAF0F6", "#335680", "#172130"]},
        "Parchment": {"dark": ["#1C1A18", "#2C2823", "#DEC29E", "#F5F0E7"], "light": ["#FBF8F3", "#F2ECE4", "#684D2E", "#231C16"]}
    }
}

def flatten(name, values):
    for key, value in values.items():
        path = f"{name}-{key}" if name else key
        if isinstance(value, dict):
            yield from flatten(path, value)
        else:
            yield f"  --elnox-{path}: {value};"

def block(selector, variables, base=""):
    return f"{selector} {{\n{base}" + "\n".join(flatten("", variables)) + "\n}\n"

ROOT.mkdir(parents=True, exist_ok=True)
(ROOT / "elnox.tokens.json").write_text(json.dumps(DATA, indent=2) + "\n")
dark = {"color": DARK, "shadow": SHADOW["dark"], **SCALE}
light = {"color": LIGHT, "shadow": SHADOW["light"]}
css = "/* Generated from tools/make-tokens.py. All names are scoped to elnox. */\n"
css += block("[data-elnox-theme]", dark, "  color-scheme: dark;\n")
css += block('[data-elnox-theme="light"]', light, "  color-scheme: light;\n")
css += '@media (prefers-color-scheme: light) {\n' + block('  [data-elnox-theme="system"]', light, "  color-scheme: light;\n") + '}\n'
css += '@media (prefers-reduced-motion: reduce) {\n' + block('  [data-elnox-theme]', {"motion": {key: "0ms" for key in ("hover", "panel", "dialog", "progress")}}) + '}\n'
(ROOT / "elnox.tokens.css").write_text(css)
