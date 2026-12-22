#!/usr/bin/env python3
"""Pulse card: a self-hosted GitHub stats card in a terminal style.

Fetches one user's stats from the GitHub GraphQL API and draws them as two
SVG files (dark and light) for a profile README. Standard library only.

Usage:
  GITHUB_TOKEN=... python3 stats_card.py --user kasimlohar --out assets
  python3 stats_card.py --from-json sample.json --out preview   # no network
  python3 stats_card.py --user kasimlohar --save-json data.json # keep raw stats
"""
import argparse
import datetime as dt
import json
import math
import os
import sys
import urllib.request
from xml.sax.saxutils import escape

API = "https://api.github.com/graphql"

QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!, $cursor: String) {
  user(login: $login) {
    login
    name
    year: contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      restrictedContributionsCount
      totalPullRequestContributions
      totalIssueContributions
      totalPullRequestReviewContributions
      contributionCalendar { totalContributions }
    }
    recent: contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
    mergedPRs: pullRequests(states: MERGED) { totalCount }
    repositoriesContributedTo(first: 1, includeUserRepositories: true,
      contributionTypes: [COMMIT, PULL_REQUEST, ISSUE, PULL_REQUEST_REVIEW]) { totalCount }
    repositories(first: 100, after: $cursor, ownerAffiliations: OWNER, isFork: false) {
      pageInfo { hasNextPage endCursor }
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""


# ---------------------------------------------------------------- fetching

def graphql(token, variables):
    body = json.dumps({"query": QUERY, "variables": variables}).encode()
    req = urllib.request.Request(API, data=body, headers={
        "Authorization": f"bearer {token}",
        "Content-Type": "application/json",
        "User-Agent": "pulse-stats-card",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        sys.exit(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]


def fetch(login, token, today):
    start = dt.datetime(today.year, 1, 1, tzinfo=dt.timezone.utc)
    end = dt.datetime.combine(today, dt.time(23, 59, 59), tzinfo=dt.timezone.utc)
    variables = {"login": login, "from": start.isoformat(), "to": end.isoformat(), "cursor": None}
    first, repos = None, []
    while True:
        user = graphql(token, variables)
        if user is None:
            sys.exit(f"No GitHub user named {login}")
        first = first or user
        repos += user["repositories"]["nodes"]
        page = user["repositories"]["pageInfo"]
        if not page["hasNextPage"]:
            break
        variables["cursor"] = page["endCursor"]

    langs = {}
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            entry = langs.setdefault(name, {"size": 0, "color": edge["node"]["color"] or "#8b949e"})
            entry["size"] += edge["size"]

    days = [d for w in first["recent"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    y = first["year"]
    return {
        "login": first["login"],
        "name": first["name"] or first["login"],
        "year": today.year,
        "today": today.isoformat(),
        "contributions": y["contributionCalendar"]["totalContributions"],
        "commits": y["totalCommitContributions"],
        "private": y["restrictedContributionsCount"],
        "prs": y["totalPullRequestContributions"],
        "merged_all_time": first["mergedPRs"]["totalCount"],
        "issues": y["totalIssueContributions"],
        "reviews": y["totalPullRequestReviewContributions"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "repos_touched": first["repositoriesContributedTo"]["totalCount"],
        "languages": [{"name": k, **v} for k, v in langs.items()],
        "days": [{"date": d["date"], "count": d["contributionCount"]} for d in days],
    }


# ---------------------------------------------------------------- numbers

def streaks(days, today):
    counts = {d["date"]: d["count"] for d in days if d["date"] <= today}
    ordered = sorted(counts)
    best = run = 0
    for day in ordered:
        run = run + 1 if counts[day] > 0 else 0
        best = max(best, run)
    current = 0
    cursor = dt.date.fromisoformat(today)
    if counts.get(today, 0) == 0:          # today isn't over yet
        cursor -= dt.timedelta(days=1)
    while counts.get(cursor.isoformat(), 0) > 0:
        current += 1
        cursor -= dt.timedelta(days=1)
    return current, best


def weekly(days, today, weeks=52):
    end = dt.date.fromisoformat(today)
    start = end - dt.timedelta(days=weeks * 7 - 1)
    buckets = [0] * weeks
    for d in days:
        day = dt.date.fromisoformat(d["date"])
        if start <= day <= end:
            buckets[(day - start).days // 7] += d["count"]
    return buckets, start


def top_languages(langs, n=5):
    langs = sorted(langs, key=lambda l: l["size"], reverse=True)
    total = sum(l["size"] for l in langs) or 1
    top = [dict(l, pct=l["size"] / total) for l in langs[:n]]
    rest = sum(l["size"] for l in langs[n:])
    if rest:
        top.append({"name": "Other", "color": None, "pct": rest / total})
    return top


def fmt(n):
    if n >= 10000:
        return f"{n / 1000:.1f}k".replace(".0k", "k")
    return f"{n:,}"


# ---------------------------------------------------------------- drawing

# Same canvas, greys and warm accent as the pixel mascot at the top of the README.
THEMES = {
    "dark": {"bg": "#0D1117", "panel": "#161B22", "rule": "#21262D", "text": "#8B949E", "bright": "#C9D1D9",
             "dim": "#6E7681", "accent": "#F2A65A", "soft": "#F2A65A", "track": "#21262D", "other": "#6E7681",
             "glow": ".55",
             "robot": {"a": "#6E7681", "H": "#C9D1D9", "S": "#0D1117", "P": "#6E7681", "h": "#8B949E",
                       "B": "#3A414A", "b": "#2A3037", "L": "#8B949E", "K": "#6E7681", "d": "#21262D"}},
    "light": {"bg": "#F6F8FA", "panel": "#FFFFFF", "rule": "#D8DEE4", "text": "#57606A", "bright": "#1F2328",
              "dim": "#8C959F", "accent": "#D9822B", "soft": "#F2A65A", "track": "#EAEEF2", "other": "#AFB8C1",
              "glow": ".35",
              "robot": {"a": "#8C959F", "H": "#424A53", "S": "#1F2328", "P": "#8C959F", "h": "#6E7781",
                        "B": "#AFB8C1", "b": "#D0D7DE", "L": "#6E7781", "K": "#57606A", "d": "#D0D7DE"}},
}
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono','DejaVu Sans Mono',monospace"
CH = 0.6  # monospace advance as a share of font size

ROBOT = [
    ".........aa.........",
    "....HHHHHHHHHHHH....",
    "...HHHHHHHHHHHHHH...",
    "...HSSSSSSSSSSSSH...",
    "..PHSSSSSSSSSSSSHP..",
    "..PHSSSSSSSSSSSSHP..",
    "..PHSSSSSSSSSSSSHP..",
    "..PHSSSSSSSSSSSSHP..",
    "...HSSSSSSSSSSSSH...",
    "...HHHHHHHHHHHHHH...",
    ".......hhhhhh.......",
    "....BBBBBBBBBBBB....",
    "...bBBBBBBBBBBBBb...",
    "..bBBLLLLLLLLLLBBb..",
    "..bBBLLLLLLLLLLBBb..",
    "..bBBLLLLLLLLLLBBb..",
    ".KKKKKKKKKKKKKKKKKK.",
]
HAPPY = [(6, 5), (5, 6), (7, 6), (13, 5), (12, 6), (14, 6), (9, 8), (10, 8)]
SPARKS = [(1, 1), (0, 2), (2, 2), (1, 3), (18, 0), (17, 1), (19, 1), (18, 2)]

# 5x7 pixel digits
FONT = {
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ",": ["000", "000", "000", "000", "000", "010", "100"],
}

STYLE = (
    '<style>'
    '.on{animation:on .01s steps(1,end) both}@keyframes on{from{opacity:0}to{opacity:1}}'
    '.fr{opacity:0;animation:fr .1s steps(1,end) forwards}@keyframes fr{0%{opacity:1}100%{opacity:0}}'
    '.type{animation:type 1.2s steps(var(--n),end) both}'
    '@keyframes type{from{transform:translateX(var(--w))}to{transform:translateX(0)}}'
    '.cur{animation:blink 1.1s steps(1,end) infinite}@keyframes blink{0%{opacity:1}50%{opacity:0}}'
    '.hop{animation:hop 4s steps(1,end) infinite}'
    '@keyframes hop{0%,20%,100%{transform:translateY(0)}6%,14%{transform:translateY(-6px)}}'
    '.spark{animation:spark 4s steps(1,end) infinite}'
    '@keyframes spark{0%,24%{opacity:0}4%,10%,16%{opacity:1}7%,13%{opacity:.3}}'
    '.grow{transform-box:fill-box;transform-origin:left;animation:grow .9s steps(12,end) both}'
    '@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}'
    '@media (prefers-reduced-motion:reduce){.on,.type,.cur,.hop,.spark,.grow{animation:none}'
    '.fr{animation:none;opacity:0}.spark{opacity:1}}'
    '</style>')


def glow_filter(t):
    return (f'<filter id="glow" x="-20%" y="-40%" width="140%" height="180%">'
            f'<feGaussianBlur stdDeviation="5" result="b"/>'
            f'<feComponentTransfer in="b" result="s"><feFuncA type="linear" slope="{t["glow"]}"/></feComponentTransfer>'
            f'<feMerge><feMergeNode in="s"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


def pixel_text(s, x, y, size, fill):
    """Draw digits and commas in the 5x7 pixel font; returns (svg, width)."""
    out, cx = [], x
    for ch in s:
        glyph = FONT[ch]
        for r, row in enumerate(glyph):
            run = None
            for c, bit in enumerate(row + "0"):
                if bit == "1" and run is None:
                    run = c
                elif bit != "1" and run is not None:
                    out.append(f'<rect x="{cx + run * size}" y="{y + r * size}" width="{(c - run) * size}" '
                               f'height="{size}"/>')
                    run = None
        cx += (len(glyph[0]) + 1) * size
    return f'<g fill="{fill}">{"".join(out)}</g>', cx - x - size


def pixel_counter(value, x, y, size, fill, delay=.2):
    """Pixel number that counts up in stepped frames and rests on the real value."""
    out = []
    for i, f in enumerate((.15, .35, .55, .75, .9)):
        g, _ = pixel_text(fmt(round(value * f)), x, y, size, fill)
        out.append(f'<g class="fr" style="animation-delay:{delay + i * .1:.2f}s">{g}</g>')
    g, w = pixel_text(fmt(value), x, y, size, fill)
    out.append(f'<g class="on" style="animation-delay:{delay + .5:.2f}s">{g}</g>')
    return "".join(out), w


def text_counter(value, x, y, size, fill, weight=700, anchor="start", delay=.3):
    out = []
    for i, f in enumerate((.2, .45, .7, .9)):
        out.append(f'<text class="fr" style="animation-delay:{delay + i * .1:.2f}s" x="{x}" y="{y}" '
                   f'font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">'
                   f'{fmt(round(value * f))}</text>')
    out.append(f'<text class="on" style="animation-delay:{delay + .4:.2f}s" x="{x}" y="{y}" font-size="{size}" '
               f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{fmt(value)}</text>')
    return "".join(out)


def robot(x, y, s, t):
    """The mascot in its success pose: happy eyes, a little hop, sparks."""
    pal = t["robot"]
    out = [f'<g class="hop">']
    for r, row in enumerate(ROBOT):
        c = 0
        while c < len(row):
            ch = row[c]
            run = c
            while run < len(row) and row[run] == ch:
                run += 1
            if ch != ".":
                out.append(f'<rect x="{x + c * s}" y="{y + r * s}" width="{(run - c) * s}" height="{s}" fill="{pal[ch]}"/>')
            c = run
    for a, b in HAPPY:
        out.append(f'<rect x="{x + a * s}" y="{y + b * s}" width="{s}" height="{s}" fill="{t["accent"]}"/>')
    for a, b in ((3, 12), (15, 12)):  # hands up
        out.append(f'<rect x="{x + a * s}" y="{y + b * s}" width="{2 * s}" height="{2 * s}" fill="{pal["H"]}"/>')
    out.append('</g><g class="spark">')
    for a, b in SPARKS:
        out.append(f'<rect x="{x + a * s}" y="{y + b * s}" width="{s}" height="{s}" fill="{t["accent"]}"/>')
    out.append('</g>')
    return "".join(out)


def typed_header(x, y, who, year, t, bg):
    cmd = f"pulse --year {year}"
    full = f"{who} ~ {cmd}"
    w = len(full) * 14 * CH
    out = [f'<text x="{x}" y="{y}" font-size="14" fill="{t["bright"]}">{who}'
           f'<tspan fill="{t["dim"]}"> ~ </tspan><tspan fill="{t["text"]}">{cmd}</tspan></text>']
    # a cover that steps right, one character at a time, so the line types itself out
    out.append(f'<rect class="type" style="--n:{len(full)};--w:{-(w + 16):.0f}px" x="{x + w + 15:.0f}" y="{y - 14}" '
               f'width="{w + 16:.0f}" height="20" fill="{bg}"/>')
    out.append(f'<rect class="cur" x="{x + w + 4:.1f}" y="{y - 12}" width="8" height="15" fill="{t["accent"]}"/>')
    return "".join(out)


def pixel_bar(x, y, n, filled, t, color=None, delay=0, block=7, gap=2):
    out = []
    for i in range(n):
        fill = (color or t["accent"]) if i < filled else t["track"]
        cls = f' class="on" style="animation-delay:{delay + i * .03:.2f}s"' if i < filled else ""
        out.append(f'<rect{cls} x="{x + i * (block + gap)}" y="{y}" width="{block}" height="{block + 3}" fill="{fill}"/>')
    return "".join(out)


def languages(x, y, width, langs, t, delay=1.2):
    out = []
    blocks = int((width + 3) / 11)
    shares = [round(l["pct"] * blocks) for l in langs]
    while sum(shares) > blocks:
        shares[shares.index(max(shares))] -= 1
    while sum(shares) < blocks:
        shares[shares.index(max(shares))] += 1
    i = 0
    for lang, n in zip(langs, shares):
        for _ in range(n):
            out.append(f'<rect class="on" style="animation-delay:{delay + i * .012:.3f}s" x="{x + i * 11}" '
                       f'y="{y}" width="8" height="10" fill="{lang["color"] or t["other"]}"/>')
            i += 1
    lx = x
    for lang in langs:
        name, pct = escape(lang["name"].lower()), f'{lang["pct"] * 100:.0f}%'
        out.append(f'<rect x="{lx}" y="{y + 25}" width="9" height="9" fill="{lang["color"] or t["other"]}"/>')
        out.append(f'<text x="{lx + 15}" y="{y + 34}" font-size="12" fill="{t["text"]}">{name}'
                   f'<tspan fill="{t["dim"]}"> {pct}</tspan></text>')
        lx += 15 + len(f"{name} {pct}") * 12 * CH + 20
    return "".join(out)


def head(data, t, W, H, extra_defs=""):
    who = escape(data["login"])
    cur, best = data["_streak"]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'role="img" aria-labelledby="title desc" font-family="{MONO}" shape-rendering="crispEdges">'
            f'<title id="title">GitHub activity for {who}, {data["year"]}</title>'
            f'<desc id="desc">{fmt(data["contributions"])} contributions in {data["year"]}: '
            f'{fmt(data["commits"])} commits, {fmt(data["prs"])} pull requests, {fmt(data["issues"])} issues, '
            f'{fmt(data["reviews"])} reviews. {fmt(data["stars"])} stars. Streak {cur} days, best {best}.</desc>'
            f'<defs>{glow_filter(t)}{extra_defs}</defs>{STYLE}')


def stat_list(data):
    rows = [("commits", data["commits"]), ("pull requests", data["prs"]), ("issues", data["issues"]),
            ("reviews", data["reviews"]), ("stars", data["stars"]), ("repos", data["repos_touched"])]
    return [r for r in rows if r[1]]


# ---- direction A: arcade scoreboard

def render_arcade(data, t):
    W, H = 840, 352
    cur, best = data["_streak"]
    o = [head(data, t, W, H)]
    o.append(f'<rect width="{W}" height="{H}" rx="10" fill="{t["bg"]}"/>')
    o.append(typed_header(24, 40, escape(data["login"]), data["year"], t, t["bg"]))
    o.append(f'<text x="{W - 24}" y="40" text-anchor="end" font-size="12" fill="{t["dim"]}">'
             f'updated {dt.date.fromisoformat(data["today"]).strftime("%-d %b")}</text>')
    o.append(f'<line x1="24" y1="56" x2="{W - 24}" y2="56" stroke="{t["rule"]}"/>')

    # the score
    o.append(f'<text x="24" y="88" font-size="12" fill="{t["dim"]}" letter-spacing="2">CONTRIBUTIONS · {data["year"]}</text>')
    num, w = pixel_counter(data["contributions"], 24, 100, 9, t["accent"])
    o.append(f'<g filter="url(#glow)">{num}</g>')
    o.append(f'<text x="24" y="190" font-size="13" fill="{t["text"]}">streak '
             f'<tspan fill="{t["accent"]}" font-weight="700">{cur}d</tspan>'
             f'<tspan fill="{t["dim"]}">  ·  best </tspan><tspan fill="{t["bright"]}">{best}d</tspan></text>')

    # robot celebrating, with a speech line
    o.append(robot(W - 40 - 20 * 6, 72, 6, t))
    o.append(f'<text x="{W - 40 - 60}" y="196" text-anchor="middle" font-size="12" fill="{t["accent"]}">'
             f'checks passed</text>')

    # stats as pixel meters, two columns
    rows = stat_list(data)
    peak = max(v for _, v in rows) or 1
    col_w, x0, y0, step = 384, 24, 232, 24
    for i, (k, v) in enumerate(rows):
        cx = x0 + (i // 3) * (col_w + 24)
        y = y0 + (i % 3) * step
        o.append(f'<text x="{cx}" y="{y}" font-size="13" fill="{t["text"]}">{k}</text>')
        n = 18
        filled = max(1, round(math.log1p(v) / math.log1p(peak) * n))
        o.append(pixel_bar(cx + 128, y - 10, n, filled, t, delay=.4 + i * .08))
        o.append(text_counter(v, cx + col_w - 8, y, 13, t["bright"], anchor="end", delay=.4 + i * .08))
    o.append(f'<line x1="24" y1="300" x2="{W - 24}" y2="300" stroke="{t["rule"]}"/>')
    o.append(languages(24, 310, W - 48, data["_langs"], t))
    o.append('</svg>')
    return "".join(o)


# ---- direction B: console window

def render_console(data, t):
    """Borderless console readout, sitting on the page like the mascot card."""
    W, H = 840, 270
    cur, best = data["_streak"]
    o = [head(data, t, W, H)]
    o.append(f'<rect width="{W}" height="{H}" rx="10" fill="{t["bg"]}"/>')

    o.append(f'<g fill="{t["accent"]}">' + "".join(
        f'<rect x="{24 + 2.5 * a}" y="{28 + 2.5 * b}" width="2.5" height="2.5"/>'
        for a, b in ((0, 0), (1, 1), (2, 2), (1, 3), (0, 4))) + '</g>')
    o.append(typed_header(42, 40, escape(data["login"]), data["year"], t, t["bg"]))
    o.append(f'<text x="{W - 24}" y="40" text-anchor="end" font-size="12" fill="{t["dim"]}">'
             f'updated {dt.date.fromisoformat(data["today"]).strftime("%-d %b")}</text>')

    # headline in big monospace with a soft glow
    o.append(f'<g filter="url(#glow)">'
             + text_counter(data["contributions"], 24, 104, 46, t["accent"], 800, delay=.6) + '</g>')
    hw = len(fmt(data["contributions"])) * 46 * CH
    o.append(f'<text x="{24 + hw + 14:.0f}" y="104" font-size="16" fill="{t["bright"]}">contributions</text>')
    o.append(f'<text x="{24 + hw + 14:.0f}" y="84" font-size="12" fill="{t["dim"]}">in {data["year"]}</text>')

    # stat columns: value over label, split by dotted rules
    rows = stat_list(data) + [("streak", cur)]
    n = len(rows)
    span = W - 48 - 150
    colw = span / n
    for i, (k, v) in enumerate(rows):
        x = 24 + i * colw
        if i:
            o.append(f'<line x1="{x - 12:.0f}" y1="140" x2="{x - 12:.0f}" y2="182" stroke="{t["dim"]}" '
                     f'stroke-dasharray="1.5 4" shape-rendering="auto"/>')
        fill = t["accent"] if k == "streak" else t["bright"]
        o.append(text_counter(v, f"{x:.0f}", 162, 24, fill, delay=.8 + i * .07))
        label = {"streak": "day streak", "pull requests": "PRs"}.get(k, k)
        o.append(f'<text x="{x:.0f}" y="182" font-size="12" fill="{t["text"]}">{label}</text>')

    o.append(robot(W - 24 - 20 * 5, 70, 5, t))
    o.append(f'<text x="{W - 24 - 50}" y="182" text-anchor="middle" font-size="11" fill="{t["dim"]}">best streak {best}d</text>')
    o.append(f'<line x1="24" y1="206" x2="{W - 24}" y2="206" stroke="{t["rule"]}"/>')
    o.append(languages(24, 220, W - 48, data["_langs"], t))
    o.append('</svg>')
    return "".join(o)


STYLES = {"arcade": render_arcade, "console": render_console}


def render(data, theme_name, style="console"):
    data = dict(data)
    data["_streak"] = data.get("streak") or streaks(data["days"], data["today"])
    data["_langs"] = top_languages(data["languages"])
    return STYLES[style](data, THEMES[theme_name])


# ---------------------------------------------------------------- main

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--user", default=os.environ.get("GITHUB_USER"))
    p.add_argument("--out", default="assets", help="folder for pulse-dark.svg and pulse-light.svg")
    p.add_argument("--from-json", help="render from saved stats instead of calling the API")
    p.add_argument("--save-json", help="also write the fetched stats to this file")
    p.add_argument("--style", default="console", choices=["console", "arcade"])
    args = p.parse_args()

    if args.from_json:
        with open(args.from_json) as f:
            data = json.load(f)
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token or not args.user:
            sys.exit("Set GITHUB_TOKEN and pass --user (or GITHUB_USER).")
        data = fetch(args.user, token, dt.datetime.now(dt.timezone.utc).date())
        if args.save_json:
            with open(args.save_json, "w") as f:
                json.dump(data, f, indent=1)

    os.makedirs(args.out, exist_ok=True)
    for theme in THEMES:
        path = os.path.join(args.out, f"pulse-{theme}.svg")
        with open(path, "w") as f:
            f.write(render(data, theme, args.style))
        print("wrote", path)


if __name__ == "__main__":
    main()
