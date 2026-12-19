import json
import os

from svgkit import HERE, THEMES, card, document, esc, gradient, save, text_width, wrap

with open(os.path.join(HERE, "icons.json")) as f:
    ICONS = json.load(f)

PHRASES = [
    "builds full-stack web apps",
    "runs the servers behind them",
    "has done IT support since 2014",
]

STATUS = [
    ("getsumfolio.com", "live"),
    ("studypetplus.app", "live"),
    ("diygeeks.io", "live"),
    ("containers", "30+ up"),
]

PROJECTS = [
    {
        "file": "sumfolio",
        "name": "Sumfolio",
        "pill": "Live, public beta",
        "live": True,
        "text": "Personal finance app for web and Android. Turns receipt photos into rows in your own "
                "spreadsheet, matches them to bank charges, and follows spending and net worth.",
        "tags": ["TypeScript", "Next.js", "Drizzle", "PostgreSQL"],
        "foot": "getsumfolio.com · source private",
    },
    {
        "file": "secdash",
        "name": "SecDash for Synology",
        "pill": "v0.1.7",
        "live": False,
        "text": "Security dashboard packaged for Synology DSM 7. Maps where blocked IPs come from, flags "
                "failed and new-country sign-ins, and drafts abuse reports. It never runs as root.",
        "tags": ["Python", "JavaScript", "SQLite", "Synology DSM"],
        "foot": "jasonc123456/syno-secdash",
    },
    {
        "file": "studypet",
        "name": "StudyPet+",
        "pill": "Live, team project",
        "live": True,
        "text": "AI study planner. Makes flashcards and quizzes from your notes and PDFs, pulls Canvas and "
                "ICS calendars into one schedule, and levels up a pet as you study.",
        "tags": ["TypeScript", "Next.js", "Prisma", "PostgreSQL"],
        "foot": "studypetplus.app · code on GitHub",
    },
    {
        "file": "inventory",
        "name": "Inventory Manager",
        "pill": "In progress",
        "live": False,
        "text": "Self-hosted stock sync between eBay and WooCommerce. One append-only ledger is the source "
                "of truth, so a retried update is never applied twice.",
        "tags": ["TypeScript", "Next.js", "PostgreSQL", "Docker"],
        "foot": "jasonc123456/eCommerce-Inventory-Manager",
    },
]

STACK = [
    ("Build", ["TypeScript", "JavaScript", "Python", "Bash", "React", "Next.js", "Prisma", "Drizzle",
               "PostgreSQL", "SQLite"]),
    ("Run", ["Linux", "Ubuntu", "Docker", "Nginx", "Cloudflare", "GitHub Actions", "Git", "Synology DSM",
             "WordPress"]),
    ("Support", ["Microsoft 365", "Entra ID", "Intune", "Google Workspace", "Active Directory", "Windows",
                 "macOS", "Windows Server"]),
]


def banner(mode):
    t = THEMES[mode]
    w, h = 1200, 360
    mono = 30
    cw = 0.6 * mono
    x0 = 104
    period = 15.0
    slot = period / len(PHRASES)
    css = []
    defs = [gradient("name", t), gradient("rule", t)]
    defs.append(
        '<radialGradient id="glow1" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="%s" stop-opacity="0.28"/>'
        '<stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (t["a1"], t["a1"]))
    defs.append(
        '<radialGradient id="glow2" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="%s" stop-opacity="0.22"/>'
        '<stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (t["a2"], t["a2"]))
    defs.append(
        '<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">'
        '<circle cx="2" cy="2" r="1.2" fill="%s"/></pattern>' % t["line"])
    defs.append(
        '<linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0.35" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="1"/></linearGradient>'
        '<mask id="dotmask"><rect width="%d" height="%d" fill="url(#fade)"/></mask>' % (w, h))
    defs.append('<clipPath id="frame"><rect x="1" y="1" width="%d" height="%d" rx="22"/></clipPath>' % (w - 2, h - 2))

    phrase_svg = []
    for i, phrase in enumerate(PHRASES):
        n = len(phrase)
        length = n * cw
        start = i * slot
        typed = start + min(2.2, 0.075 * n)
        hold = start + slot - 0.35

        def pct(s):
            return "%.3f%%" % (100 * s / period)

        rest = "translateX(%.1fpx)" % (length if i == 0 else 0)
        frames = []
        if start > 0:
            frames.append("0%%{transform:translateX(0);opacity:0}")
            frames.append("%s{transform:translateX(0);opacity:0}" % pct(start - 0.02))
        frames.append("%s{transform:translateX(0);opacity:1;animation-timing-function:steps(%d,end)}" % (pct(start), n))
        frames.append("%s{transform:translateX(%.1fpx);opacity:1}" % (pct(typed), length))
        frames.append("%s{transform:translateX(%.1fpx);opacity:1}" % (pct(hold), length))
        frames.append("%s{transform:translateX(0);opacity:0}" % pct(hold + 0.02))
        frames.append("100%{transform:translateX(0);opacity:0}")
        css.append("@keyframes p%d{%s}" % (i, "".join(frames)))
        css.append(".r%d{transform:%s;opacity:%d;animation:p%d %.1fs linear infinite}" % (
            i, rest, 1 if i == 0 else 0, i, period))
        defs.append(
            '<mask id="m%d"><rect class="r%d" x="%.1f" y="200" width="%.1f" height="50" fill="#fff"/></mask>'
            % (i, i, x0 - length, length))
        phrase_svg.append(
            '<text class="m4" x="%d" y="236" font-size="%d" fill="%s" mask="url(#m%d)">%s</text>'
            % (x0, mono, t["ink"], i, esc(phrase)))
        phrase_svg.append(
            '<g class="r%d"><rect class="blink" x="%.1f" y="210" width="%.1f" height="34" fill="%s"/></g>'
            % (i, x0 + 2, cw - 4, t["a2"]))
    css.append("@keyframes blink{0%,50%{opacity:1}50.01%,100%{opacity:0}}")
    css.append(".blink{animation:blink 1s step-end infinite}")
    css.append("@keyframes pulse{0%,100%{opacity:1}50%{opacity:0.35}}")
    css.append(".pulse{animation:pulse 2.4s ease-in-out infinite}")

    px, py, pw, ph = 772, 58, 368, 244
    panel = [
        '<rect x="%d" y="%d" width="%d" height="%d" rx="14" fill="%s" stroke="%s"/>' % (px, py, pw, ph, t["card"], t["line"]),
        '<path d="M%d %dh%d" stroke="%s"/>' % (px, py + 44, pw, t["line"]),
    ]
    for k, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        panel.append('<circle cx="%d" cy="%d" r="6" fill="%s"/>' % (px + 24 + k * 20, py + 22, c))
    panel.append('<text class="m4" x="%d" y="%d" font-size="15" fill="%s" text-anchor="end">status</text>'
                 % (px + pw - 20, py + 27, t["dim"]))
    for k, (name, state) in enumerate(STATUS):
        y = py + 86 + k * 44
        panel.append('<circle class="pulse" style="animation-delay:%.1fs" cx="%d" cy="%d" r="5" fill="%s"/>'
                     % (k * 0.6, px + 28, y - 6, t["live"]))
        panel.append('<text class="m4" x="%d" y="%d" font-size="18" fill="%s">%s</text>' % (px + 46, y, t["ink"], esc(name)))
        panel.append('<text class="m4" x="%d" y="%d" font-size="18" fill="%s" text-anchor="end">%s</text>'
                     % (px + pw - 20, y, t["live"], esc(state)))

    body = [
        "<defs>%s</defs>" % "".join(defs),
        '<g clip-path="url(#frame)">',
        '<rect width="%d" height="%d" fill="%s"/>' % (w, h, t["bg"]),
        '<rect width="%d" height="%d" fill="url(#dots)" mask="url(#dotmask)"/>' % (w, h),
        '<circle cx="960" cy="80" r="300" fill="url(#glow1)"/>',
        '<circle cx="1120" cy="330" r="260" fill="url(#glow2)"/>',
        "</g>",
        '<rect x="1" y="1" width="%d" height="%d" rx="22" fill="none" stroke="%s"/>' % (w - 2, h - 2, t["line"]),
        '<text class="m4" x="64" y="96" font-size="20" fill="%s">~ $ whoami</text>' % t["dim"],
        '<text class="i8" x="60" y="178" font-size="86" fill="url(#name)" letter-spacing="-2">Jason Cheung</text>',
        '<text class="m5" x="64" y="236" font-size="%d" fill="%s">&gt;</text>' % (mono, t["a2"]),
        "".join(phrase_svg),
        '<rect x="64" y="276" width="56" height="3" rx="1.5" fill="url(#rule)"/>',
        '<text class="i4" x="64" y="314" font-size="21" fill="%s">B.S. Computer Science, UC Santa Cruz</text>' % t["muted"],
        "".join(panel),
    ]
    title = "Jason Cheung: builds full-stack web apps, runs the servers behind them, IT support since 2014"
    return document(w, h, title, "".join(body), ["i4", "i8", "m4", "m5"], "".join(css))


def pill(x, y, label, live, t, anchor_right=True):
    tw = text_width(label, "m4", 13)
    pw = tw + (42 if live else 28)
    left = x - pw if anchor_right else x
    color = t["live"] if live else t["a2"]
    out = ['<rect x="%.1f" y="%d" width="%.1f" height="26" rx="13" fill="none" stroke="%s"/>' % (left, y, pw, color)]
    tx = left + 14
    if live:
        out.append('<circle cx="%.1f" cy="%d" r="4" fill="%s"/>' % (left + 16, y + 13, color))
        tx = left + 27
    out.append('<text class="m4" x="%.1f" y="%d" font-size="13" fill="%s">%s</text>' % (tx, y + 17, color, esc(label)))
    return "".join(out)


def chips(x, y, tags, t, size=13):
    out = []
    for tag in tags:
        tw = text_width(tag, "m4", size)
        out.append('<rect x="%.1f" y="%d" width="%.1f" height="26" rx="6" fill="%s"/>' % (x, y, tw + 18, t["chip"]))
        out.append('<text class="m4" x="%.1f" y="%d" font-size="%d" fill="%s">%s</text>' % (x + 9, y + 17, size, t["muted"], esc(tag)))
        x += tw + 26
    return "".join(out)


def project(p, mode):
    t = THEMES[mode]
    w, h = 480, 264
    pad = 28
    lines = wrap(p["text"], "i4", 16, w - pad * 2)
    assert len(lines) <= 4, (p["name"], lines)
    body = [card(w, h, t)]
    body.append('<text class="i8" x="%d" y="56" font-size="24" fill="%s" letter-spacing="-0.4">%s</text>'
                % (pad, t["ink"], esc(p["name"])))
    pill_x = w - pad
    if text_width(p["name"], "i8", 24) + text_width(p["pill"], "m4", 13) + 60 > w - pad * 2:
        raise SystemExit("pill overlaps name: " + p["name"])
    body.append(pill(pill_x, 36, p["pill"], p["live"], t))
    for k, line in enumerate(lines):
        body.append('<text class="i4" x="%d" y="%d" font-size="16" fill="%s">%s</text>'
                    % (pad, 92 + k * 23, t["muted"], esc(line)))
    body.append(chips(pad, 186, p["tags"], t))
    body.append('<text class="m4" x="%d" y="240" font-size="13" fill="%s">%s</text>' % (pad, t["dim"], esc(p["foot"])))
    return document(w, h, p["name"] + ": " + p["text"], "".join(body), ["i4", "i8", "m4"])


def stack(mode):
    t = THEMES[mode]
    w = 960
    pad = 28
    label_w = 110
    row_h = 44
    rows = []
    y = pad
    for label, items in STACK:
        x = pad + label_w
        row = ['<text class="i6" x="%d" y="%d" font-size="16" fill="%s">%s</text>' % (pad, y + 23, t["ink"], esc(label))]
        for item in items:
            icon = ICONS.get(item)
            tw = text_width(item, "i4", 15)
            cw = tw + 24 + (24 if icon else 0)
            if x + cw > w - pad:
                x = pad + label_w
                y += row_h
            row.append('<rect x="%.1f" y="%d" width="%.1f" height="34" rx="8" fill="%s" stroke="%s"/>'
                       % (x, y, cw, t["chip"], t["line"]))
            tx = x + 12
            if icon:
                row.append('<path transform="translate(%.1f %d) scale(0.7083)" d="%s" fill="%s"/>'
                           % (x + 12, y + 8.5, icon, t["muted"]))
                tx += 24
            row.append('<text class="i4" x="%.1f" y="%d" font-size="15" fill="%s">%s</text>' % (tx, y + 22, t["ink"], esc(item)))
            x += cw + 8
        rows.append("".join(row))
        y += row_h + 14
    h = y - 14 + pad - 10
    body = card(w, h, t) + "".join(rows)
    title = "Tech stack. " + " ".join("%s: %s." % (label, ", ".join(items)) for label, items in STACK)
    return document(w, h, title, body, ["i4", "i6"])


def main():
    for mode in THEMES:
        save("banner-%s.svg" % mode, banner(mode))
        save("stack-%s.svg" % mode, stack(mode))
        for p in PROJECTS:
            save("%s-%s.svg" % (p["file"], mode), project(p, mode))


if __name__ == "__main__":
    main()
