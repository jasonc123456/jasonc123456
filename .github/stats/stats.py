import datetime
import json
import os
import re
import urllib.request

from svgkit import THEMES, card, document, esc, gradient, save

USER = os.environ.get("STATS_USER", "jasonc123456")
TOKEN = os.environ.get("STATS_TOKEN", "")
EXCLUDE = {"victory-nvidia-fork"}
IGNORE_LANGS = {"Dockerfile", "Batchfile", "PowerShell"}


def get(url, data=None):
    headers = {"User-Agent": "profile-stats", "Accept": "application/vnd.github+json"}
    if TOKEN:
        headers["Authorization"] = "Bearer " + TOKEN
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as res:
        return res.read().decode()


def from_graphql():
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
        }
        repositories(ownerAffiliations: OWNER, isFork: false, first: 100) {
          nodes { name isPrivate languages(first: 12, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } }
        }
      }
    }"""
    res = json.loads(get("https://api.github.com/graphql", {"query": query, "variables": {"login": USER}}))
    if res.get("errors"):
        raise SystemExit(json.dumps(res["errors"]))
    user = res["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    langs, private = {}, False
    for repo in user["repositories"]["nodes"]:
        if repo["name"] in EXCLUDE:
            continue
        private = private or repo["isPrivate"]
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    return days, langs, private


def from_public():
    page = get("https://github.com/users/%s/contributions" % USER)
    ids = dict((i, d) for d, i in re.findall(r'data-date="([\d-]+)"[^>]*id="([^"]+)"', page))
    days = []
    for i, tip in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
        if i in ids:
            m = re.match(r"([\d,]+) contribution", tip)
            days.append((ids[i], int(m.group(1).replace(",", "")) if m else 0))
    days.sort()
    langs = {}
    repos = json.loads(get("https://api.github.com/users/%s/repos?per_page=100&type=owner" % USER))
    for repo in repos:
        if repo["fork"] or repo["name"] in EXCLUDE:
            continue
        for name, size in json.loads(get(repo["languages_url"])).items():
            langs[name] = langs.get(name, 0) + size
    return days, langs, False


def streaks(days):
    counts = [c for _, c in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current = 0
    i = len(counts) - 1
    if i >= 0 and counts[i] == 0:
        i -= 1
    while i >= 0 and counts[i]:
        current += 1
        i -= 1
    return current, longest


def months(days):
    totals = {}
    for d, c in days:
        totals[d[:7]] = totals.get(d[:7], 0) + c
    keys = sorted(totals)[-12:]
    return [(k, totals[k]) for k in keys]


def activity_card(days, mode):
    t = THEMES[mode]
    w, h, pad = 480, 264, 28
    total = sum(c for _, c in days)
    current, longest = streaks(days)
    per_month = months(days)
    peak = max([c for _, c in per_month] + [1])
    body = [card(w, h, t), "<defs>%s%s</defs>" % (gradient("g", t), gradient("v", t, 0, 1))]
    body.append('<text class="i6" x="%d" y="44" font-size="17" fill="%s">Activity</text>' % (pad, t["ink"]))
    body.append('<text class="i4" x="%d" y="44" font-size="14" fill="%s" text-anchor="end">last 12 months</text>' % (w - pad, t["dim"]))
    body.append('<text class="i8" x="%d" y="104" font-size="46" fill="url(#g)" letter-spacing="-1">%s</text>' % (pad, "{:,}".format(total)))
    body.append('<text class="i4" x="%d" y="128" font-size="14" fill="%s">contributions</text>' % (pad, t["muted"]))
    for k, (label, value) in enumerate((("current streak", current), ("longest streak", longest))):
        x = pad + 190 + k * 132
        body.append('<text class="i8" x="%d" y="96" font-size="28" fill="%s">%d<tspan class="i4" font-size="15" fill="%s"> %s</tspan></text>'
                    % (x, t["ink"], value, t["muted"], "day" if value == 1 else "days"))
        body.append('<text class="i4" x="%d" y="122" font-size="14" fill="%s">%s</text>' % (x, t["muted"], label))
    base, top = 222, 152
    slot = (w - pad * 2) / max(len(per_month), 1)
    for k, (month, c) in enumerate(per_month):
        bh = max(3, (base - top) * c / peak)
        x = pad + k * slot + 4
        body.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="%s"/>' % (x, top, slot - 8, base - top, t["track"]))
        body.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="url(#v)"><title>%s: %d</title></rect>'
                    % (x, base - bh, slot - 8, bh, month, c))
        name = datetime.date(int(month[:4]), int(month[5:]), 1).strftime("%b")[0]
        body.append('<text class="i4" x="%.1f" y="%d" font-size="12" fill="%s" text-anchor="middle">%s</text>'
                    % (x + (slot - 8) / 2, base + 22, t["dim"], name))
    title = "Activity: %s contributions in the last year, current streak %d days, longest streak %d days" % (
        "{:,}".format(total), current, longest)
    return document(w, h, title, "".join(body), ["i4", "i6", "i8"])


def ramp(t, n):
    a = [int(t["a1"][i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(t["a2"][i:i + 2], 16) for i in (1, 3, 5)]
    out = []
    for k in range(n):
        f = k / max(n - 1, 1)
        out.append("#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * f) for i in range(3)))
    return out


def languages_card(langs, private, mode):
    t = THEMES[mode]
    w, h, pad = 480, 264, 28
    items = sorted(((n, s) for n, s in langs.items() if n not in IGNORE_LANGS), key=lambda x: -x[1])
    total = sum(s for _, s in items) or 1
    top = items[:5]
    other = total - sum(s for _, s in top)
    if other / total >= 0.005:
        top.append(("Other", other))
    colors = ramp(t, len(top))
    if top and top[-1][0] == "Other":
        colors[-1] = t["dim"]
    body = [card(w, h, t), '<defs><clipPath id="bar"><rect x="%d" y="70" width="%d" height="12" rx="6"/></clipPath></defs>' % (pad, w - pad * 2)]
    body.append('<text class="i6" x="%d" y="44" font-size="17" fill="%s">Languages</text>' % (pad, t["ink"]))
    body.append('<text class="i4" x="%d" y="44" font-size="14" fill="%s" text-anchor="end">by code size</text>' % (w - pad, t["dim"]))
    x = pad
    segs = []
    for (name, size), color in zip(top, colors):
        sw = (w - pad * 2) * size / total
        segs.append('<rect x="%.1f" y="70" width="%.1f" height="12" fill="%s"/>' % (x, sw + 0.5, color))
        x += sw
    body.append('<g clip-path="url(#bar)">%s</g>' % "".join(segs))
    for k, ((name, size), color) in enumerate(zip(top, colors)):
        col, row = k % 2, k // 2
        cx = pad + col * 220
        cy = 122 + row * 34
        pct = 100 * size / total
        body.append('<circle cx="%d" cy="%d" r="5" fill="%s"/>' % (cx + 5, cy - 5, color))
        body.append('<text class="i4" x="%d" y="%d" font-size="15" fill="%s">%s</text>' % (cx + 18, cy, t["ink"], esc(name)))
        body.append('<text class="i4" x="%d" y="%d" font-size="15" fill="%s" text-anchor="end">%s%%</text>'
                    % (cx + 196, cy, t["muted"], ("%.1f" % pct) if pct < 10 else ("%.0f" % pct)))
    note = "Includes private repositories. Forks excluded." if private else "Public repositories. Forks excluded."
    body.append('<text class="i4" x="%d" y="236" font-size="13" fill="%s">%s</text>' % (pad, t["dim"], note))
    title = "Languages by code size: " + ", ".join("%s %.0f%%" % (n, 100 * s / total) for n, s in top)
    return document(w, h, title, "".join(body), ["i4", "i6"])


def main():
    days, langs, private = from_graphql() if TOKEN else from_public()
    if not days:
        raise SystemExit("no contribution data")
    for mode in THEMES:
        save("activity-%s.svg" % mode, activity_card(days, mode))
        save("languages-%s.svg" % mode, languages_card(langs, private, mode))
    print("contributions", sum(c for _, c in days), "streaks", streaks(days), "languages", len(langs), "private", private)


if __name__ == "__main__":
    main()
