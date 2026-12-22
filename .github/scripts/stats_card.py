#!/usr/bin/env python3
"""Pulse card: a self-hosted GitHub stats card.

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

THEMES = {
    "dark": {
        "bg1": "#0b1120", "bg2": "#111a2e", "border": "#1f2a44",
        "text": "#e6edf3", "muted": "#8b97ad", "faint": "#2a3550",
        "a1": "#2dd4bf", "a2": "#818cf8", "a3": "#f472b6",
        "tile": "#0f182b", "other": "#4b5873",
    },
    "light": {
        "bg1": "#ffffff", "bg2": "#f4f7fb", "border": "#d8dee8",
        "text": "#0f172a", "muted": "#5b6577", "faint": "#e3e8f0",
        "a1": "#0d9488", "a2": "#4f46e5", "a3": "#db2777",
        "tile": "#f8fafc", "other": "#b8c0cc",
    },
}

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,monospace"

# Small original glyphs, 14x14 box, stroked.
ICONS = {
    "commit": '<circle cx="7" cy="7" r="3"/><path d="M0 7h4M10 7h4"/>',
    "pr": '<circle cx="3" cy="3" r="2"/><circle cx="3" cy="11" r="2"/><circle cx="11" cy="11" r="2"/>'
          '<path d="M3 5v4M11 9V5.5A2.5 2.5 0 0 0 8.5 3H6"/><path d="M7.5 1.2 5.6 3l1.9 1.8"/>',
    "issue": '<circle cx="7" cy="7" r="5.5"/><circle cx="7" cy="7" r="1.2" fill="currentColor"/>',
    "review": '<path d="M1 7s2.2-4.5 6-4.5S13 7 13 7s-2.2 4.5-6 4.5S1 7 1 7z"/><circle cx="7" cy="7" r="1.8"/>',
    "star": '<path d="M7 1.2l1.8 3.7 4 .6-2.9 2.8.7 4L7 10.4l-3.6 1.9.7-4L1.2 5.5l4-.6z"/>',
    "repo": '<path d="M2.5 12V2.5A1.5 1.5 0 0 1 4 1h7.5v9.5H4a1.5 1.5 0 0 0-1.5 1.5zm0 0A1.5 1.5 0 0 0 4 13.5h7.5"/>',
}


def render(data, theme_name):
    t = THEMES[theme_name]
    W, H = 840, 290
    today = data["today"]
    cur, best = streaks(data["days"], today)
    weeks, start = weekly(data["days"], today)
    langs = top_languages(data["languages"])
    updated = dt.date.fromisoformat(today).strftime("%d %b %Y")
    who = escape(data["login"])
    out = []
    add = out.append

    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-labelledby="title desc">')
    add(f'<title id="title">GitHub stats for {who}, {data["year"]}</title>')
    add(f'<desc id="desc">{fmt(data["contributions"])} contributions in {data["year"]}, '
        f'{fmt(data["commits"])} commits, {fmt(data["prs"])} pull requests, {fmt(data["issues"])} issues, '
        f'{fmt(data["reviews"])} reviews, {fmt(data["stars"])} stars. Current streak {cur} days.</desc>')
    add('<defs>')
    add(f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg1"]}"/>'
        f'<stop offset="1" stop-color="{t["bg2"]}"/></linearGradient>')
    add(f'<linearGradient id="acc" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["a1"]}"/>'
        f'<stop offset=".55" stop-color="{t["a2"]}"/><stop offset="1" stop-color="{t["a3"]}"/></linearGradient>')
    add(f'<linearGradient id="bar" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{t["a1"]}"/>'
        f'<stop offset="1" stop-color="{t["a2"]}"/></linearGradient>')
    add('<clipPath id="langclip"><rect x="28" y="246" width="784" height="8" rx="4"/></clipPath>')
    add('</defs>')
    add('<style>'
        '.grow{transform-box:fill-box;transform-origin:bottom;animation:grow .9s cubic-bezier(.2,.8,.2,1) both}'
        '.fade{animation:fade .8s ease-out both}'
        '@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}'
        '@keyframes fade{from{opacity:0}to{opacity:1}}'
        '@media (prefers-reduced-motion:reduce){.grow,.fade{animation:none}}'
        '</style>')

    # frame
    add(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="url(#bg)" stroke="{t["border"]}"/>')
    add(f'<rect x="28" y="0" width="120" height="3" rx="1.5" fill="url(#acc)"/>')

    # header
    add(f'<text x="28" y="38" font-family="{MONO}" font-size="14" fill="{t["muted"]}">'
        f'<tspan fill="{t["a1"]}">~/</tspan><tspan fill="{t["text"]}" font-weight="700">{who}</tspan>'
        f'<tspan> · {data["year"]} in code</tspan></text>')
    add(f'<text x="{W - 28}" y="38" text-anchor="end" font-family="{SANS}" font-size="11" '
        f'fill="{t["muted"]}">updated {updated}</text>')

    # hero number
    add(f'<g class="fade"><text x="28" y="104" font-family="{MONO}" font-size="46" font-weight="800" '
        f'fill="url(#acc)" letter-spacing="-1">{fmt(data["contributions"])}</text>')
    add(f'<text x="30" y="126" font-family="{SANS}" font-size="13" fill="{t["muted"]}">'
        f'contributions this year</text>')
    flame = (f'<path transform="translate(30 143)" d="M6 0c1 3 4 4.5 4 8a4 4 0 0 1-8 0c0-2 1-3 2-4 0 1.5.8 2.4 1.6 2.4'
             f'C5.6 4.6 5 2.4 6 0z" fill="{t["a3"]}"/>')
    add(flame)
    add(f'<text x="48" y="154" font-family="{SANS}" font-size="13" fill="{t["text"]}">'
        f'<tspan font-weight="700">{cur}</tspan><tspan fill="{t["muted"]}"> day streak</tspan>'
        f'<tspan fill="{t["muted"]}">  ·  best </tspan><tspan font-weight="700">{best}</tspan></text></g>')

    # 52-week pulse
    gx, gy, gw, gh = 300, 62, 512, 92
    peak = max(weeks) or 1
    slot = gw / len(weeks)
    bw = max(slot - 3, 2)
    add(f'<line x1="{gx}" y1="{gy + gh + .5}" x2="{gx + gw}" y2="{gy + gh + .5}" stroke="{t["faint"]}"/>')
    for i, v in enumerate(weeks):
        h = max(v / peak * gh, 2 if v else 1.5)
        x = gx + i * slot + (slot - bw) / 2
        fill = "url(#bar)" if v else t["faint"]
        delay = f' style="animation-delay:{i * 12}ms"'
        add(f'<rect class="grow"{delay} x="{x:.1f}" y="{gy + gh - h:.1f}" width="{bw:.1f}" height="{h:.1f}" '
            f'rx="{min(bw / 2, 2.5):.1f}" fill="{fill}"><title>week of '
            f'{(start + dt.timedelta(days=7 * i)).strftime("%d %b")}: {v}</title></rect>')
    label_y = gy + gh + 17
    add(f'<text x="{gx}" y="{label_y}" font-family="{SANS}" font-size="10.5" fill="{t["muted"]}">'
        f'{start.strftime("%b %Y")}</text>')
    add(f'<text x="{gx + gw}" y="{label_y}" text-anchor="end" font-family="{SANS}" font-size="10.5" '
        f'fill="{t["muted"]}">last 52 weeks · busiest week {peak}</text>')

    # stat tiles
    tiles = [
        ("commit", data["commits"], "commits"),
        ("pr", data["prs"], f"PRs · {fmt(data['merged_all_time'])} merged ever"),
        ("issue", data["issues"], "issues"),
        ("review", data["reviews"], "reviews"),
        ("star", data["stars"], "stars earned"),
        ("repo", data["repos_touched"], "repos touched"),
    ]
    widths = [104, 168, 104, 104, 128, 128]
    gap = (W - 56 - sum(widths)) / (len(tiles) - 1)
    x, ty = 28.0, 178
    for (icon, value, label), w in zip(tiles, widths):
        add(f'<g class="fade" transform="translate({x:.1f} {ty})">')
        add(f'<rect width="{w}" height="50" rx="10" fill="{t["tile"]}" stroke="{t["border"]}"/>')
        add(f'<g transform="translate(12 10)" fill="none" stroke="{t["a1"]}" stroke-width="1.4" '
            f'stroke-linecap="round" stroke-linejoin="round" color="{t["a1"]}">{ICONS[icon]}</g>')
        add(f'<text x="32" y="22" font-family="{MONO}" font-size="16" font-weight="700" '
            f'fill="{t["text"]}">{fmt(value)}</text>')
        add(f'<text x="12" y="40" font-family="{SANS}" font-size="10.5" fill="{t["muted"]}">'
            f'{escape(label)}</text>')
        add('</g>')
        x += w + gap

    # language bar
    add(f'<rect x="28" y="246" width="784" height="8" rx="4" fill="{t["faint"]}"/>')
    add('<g clip-path="url(#langclip)">')
    lx = 28.0
    for lang in langs:
        lw = lang["pct"] * 784
        add(f'<rect x="{lx:.2f}" y="246" width="{lw + .5:.2f}" height="8" '
            f'fill="{lang["color"] or t["other"]}"/>')
        lx += lw
    add('</g>')
    lx = 28.0
    for lang in langs:
        label = f'{escape(lang["name"])} {lang["pct"] * 100:.0f}%'
        add(f'<circle cx="{lx + 4}" cy="272" r="4" fill="{lang["color"] or t["other"]}"/>')
        add(f'<text x="{lx + 13}" y="276" font-family="{SANS}" font-size="11" fill="{t["muted"]}">{label}</text>')
        lx += 22 + len(label) * 6.4
    add('</svg>')
    return "\n".join(out)


# ---------------------------------------------------------------- main

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--user", default=os.environ.get("GITHUB_USER"))
    p.add_argument("--out", default="assets", help="folder for pulse-dark.svg and pulse-light.svg")
    p.add_argument("--from-json", help="render from saved stats instead of calling the API")
    p.add_argument("--save-json", help="also write the fetched stats to this file")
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
            f.write(render(data, theme))
        print("wrote", path)


if __name__ == "__main__":
    main()
