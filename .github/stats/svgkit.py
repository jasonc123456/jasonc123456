import base64
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "..", "assets")

with open(os.path.join(HERE, "widths.json")) as f:
    WIDTHS = json.load(f)

THEMES = {
    "dark": {
        "bg": "#0b0d12", "card": "#12151d", "line": "#262b38", "ink": "#e8eaed",
        "muted": "#9aa1ad", "dim": "#8a92a0", "a1": "#6366f1", "a2": "#22d3ee",
        "chip": "#181c26", "live": "#34d399", "track": "#1d2230",
    },
    "light": {
        "bg": "#f7f8fa", "card": "#ffffff", "line": "#dfe3ea", "ink": "#1a1d24",
        "muted": "#525a68", "dim": "#626b7a", "a1": "#4f46e5", "a2": "#0e7490",
        "chip": "#f2f4f7", "live": "#047857", "track": "#e9ecf1",
    },
}

FONTS = {
    "i4": ("Inter", 400, "inter-latin-400-normal"),
    "i6": ("Inter", 600, "inter-latin-600-normal"),
    "i8": ("Inter", 800, "inter-latin-800-normal"),
    "m4": ("JetBrains Mono", 400, "jetbrains-mono-latin-400-normal"),
    "m5": ("JetBrains Mono", 500, "jetbrains-mono-latin-500-normal"),
}


def esc(s):
    return html.escape(str(s), quote=True)


def text_width(text, font, size):
    table = WIDTHS[FONTS[font][2]]
    return sum(table.get(ch, 0.6) for ch in text) * size * 1.03


def wrap(text, font, size, max_width):
    lines, line = [], ""
    for word in text.split():
        trial = word if not line else line + " " + word
        if text_width(trial, font, size) <= max_width:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def font_css(keys):
    out = []
    for key in keys:
        family, weight, name = FONTS[key]
        with open(os.path.join(HERE, "fonts", name + ".woff2"), "rb") as f:
            data = base64.b64encode(f.read()).decode()
        out.append(
            "@font-face{font-family:'%s';font-weight:%d;src:url(data:font/woff2;base64,%s) format('woff2')}"
            % (family, weight, data)
        )
        out.append(
            ".%s{font-family:'%s',%s;font-weight:%d}"
            % (key, family, "ui-monospace,monospace" if key[0] == "m" else "system-ui,sans-serif", weight)
        )
    return "".join(out)


def document(width, height, title, body, fonts, css=""):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s">'
        "<title>%s</title><style>%s%s"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>%s</svg>"
        % (width, height, width, height, esc(title), esc(title), font_css(fonts), css, body)
    )


def gradient(id_, t, x2=1, y2=0):
    return (
        '<linearGradient id="%s" x1="0" y1="0" x2="%s" y2="%s">'
        '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
        % (id_, x2, y2, t["a1"], t["a2"])
    )


def card(width, height, t, radius=16):
    return '<rect x="0.5" y="0.5" width="%g" height="%g" rx="%d" fill="%s" stroke="%s"/>' % (
        width - 1, height - 1, radius, t["card"], t["line"])


def save(name, svg):
    os.makedirs(ASSETS, exist_ok=True)
    with open(os.path.join(ASSETS, name), "w") as f:
        f.write(svg)
