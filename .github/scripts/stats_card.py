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

# Flat surfaces that match GitHub's own canvas, one accent taken from the
# teal already used across the profile README (#0f766e), no gradients.
THEMES = {
    "dark": {"bg": "#0d1117", "border": "#30363d", "text": "#e6edf3", "muted": "#9198a1",
             "faint": "#21262d", "accent": "#2ea896", "other": "#59636e"},
    "light": {"bg": "#ffffff", "border": "#d0d7de", "text": "#1f2328", "muted": "#59636e",
              "faint": "#eaeef2", "accent": "#0f766e", "other": "#afb8c1"},
}

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"


def text_width(s, size, bold=False):
    """Rough width of sans text, good enough to space items."""
    narrow = sum(1 for c in s if c in "il.,:;|1 ")
    return (len(s) - narrow * 0.45) * size * (0.58 if bold else 0.54)


def render(data, theme_name):
    t = THEMES[theme_name]
    W, H = 840, 300
    today = data["today"]
    cur, best = data.get("streak") or streaks(data["days"], today)
    weeks, start = weekly(data["days"], today)
    langs = top_languages(data["languages"])
    updated = dt.date.fromisoformat(today).strftime("%-d %b")
    who = escape(data["login"])
    out = []
    add = out.append

    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-labelledby="title desc" font-family="{SANS}">')
    add(f'<title id="title">GitHub activity for {who}, {data["year"]}</title>')
    add(f'<desc id="desc">{fmt(data["contributions"])} contributions in {data["year"]}: '
        f'{fmt(data["commits"])} commits, {fmt(data["prs"])} pull requests, {fmt(data["issues"])} issues, '
        f'{fmt(data["reviews"])} reviews. {fmt(data["stars"])} stars. Streak {cur} days, best {best}.</desc>')
    add('<style>.bar{transform-box:fill-box;transform-origin:bottom;animation:g .7s ease-out both}'
        '@keyframes g{from{transform:scaleY(0)}to{transform:scaleY(1)}}'
        '@media (prefers-reduced-motion:reduce){.bar{animation:none}}</style>')
    add(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{t["bg"]}" stroke="{t["border"]}"/>')

    # header line: who and when
    add(f'<text x="32" y="44" font-size="15" font-weight="600" fill="{t["text"]}">{who}'
        f'<tspan fill="{t["muted"]}" font-weight="400"> on GitHub in {data["year"]}</tspan></text>')
    add(f'<text x="{W - 32}" y="44" text-anchor="end" font-size="13" fill="{t["muted"]}">'
        f'Updated {updated}</text>')

    # the one number that leads
    hero = fmt(data["contributions"])
    add(f'<text x="30" y="112" font-size="54" font-weight="700" letter-spacing="-1.5" '
        f'fill="{t["text"]}">{hero}</text>')
    add(f'<text x="32" y="138" font-size="15" fill="{t["muted"]}">contributions this year</text>')
    streak_word = "day" if cur == 1 else "days"
    add(f'<text x="32" y="164" font-size="14" fill="{t["text"]}">'
        f'<tspan fill="{t["accent"]}" font-weight="600">{cur} {streak_word}</tspan> in a row'
        f'<tspan fill="{t["muted"]}">, best {best}</tspan></text>')

    # 52 weeks, with the busiest one named on the chart itself
    gx, gy, gw, gh = 336, 74, 472, 86
    peak = max(weeks) or 1
    pi = weeks.index(peak)
    slot = gw / len(weeks)
    bw = max(slot - 2.5, 2)
    for i, v in enumerate(weeks):
        h = v / peak * gh if v else 0
        h = max(h, 2)
        x = gx + i * slot + (slot - bw) / 2
        fill = t["accent"] if v else t["faint"]
        op = "" if i == pi or not v else ' fill-opacity=".55"'
        add(f'<rect class="bar" style="animation-delay:{i * 10}ms" x="{x:.1f}" y="{gy + gh - h:.1f}" '
            f'width="{bw:.1f}" height="{h:.1f}" rx="1.5" fill="{fill}"{op}><title>Week of '
            f'{(start + dt.timedelta(days=7 * i)).strftime("%-d %b")}: {v}</title></rect>')
    px = gx + pi * slot + slot / 2
    note = f'{peak} in the week of {(start + dt.timedelta(days=7 * pi)).strftime("%-d %b")}'
    if px > gx + gw / 2:   # write it to the left of the bar, inside the chart
        add(f'<text x="{px - bw / 2 - 8:.1f}" y="{gy + 11}" text-anchor="end" font-size="12.5" '
            f'fill="{t["muted"]}">{note}</text>')
    else:
        add(f'<text x="{px + bw / 2 + 8:.1f}" y="{gy + 11}" font-size="12.5" '
            f'fill="{t["muted"]}">{note}</text>')
    # month marks under the axis
    last_month = None
    for i in range(len(weeks)):
        d = start + dt.timedelta(days=7 * i)
        if d.month != last_month and d.month in (1, 4, 7, 10) and d.day <= 7:
            add(f'<text x="{gx + i * slot:.1f}" y="{gy + gh + 18}" font-size="12" '
                f'fill="{t["muted"]}">{d.strftime("%b")}</text>')
            last_month = d.month

    # the parts that make up the number, plain, no boxes; zeros left out
    items = [
        (data["commits"], "commits", None),
        (data["prs"], "pull requests", None),
        (data["issues"], "issues", None),
        (data["reviews"], "reviews", None),
        (data["stars"], "stars", None),
        (data["repos_touched"], "repos", None),
    ]
    items = [it for it in items if it[0]]
    sy = 214
    col = (W - 64) / max(len(items), 1)
    for i, (v, label, _) in enumerate(items):
        x = 32 + i * col
        add(f'<text x="{x:.1f}" y="{sy}" font-size="22" font-weight="600" fill="{t["text"]}">{fmt(v)}'
            f'<tspan x="{x:.1f}" dy="20" font-size="13.5" font-weight="400" fill="{t["muted"]}">'
            f'{escape(label)}</tspan></text>')

    # languages, in GitHub's own colors
    ly = 258
    add(f'<rect x="32" y="{ly}" width="{W - 64}" height="6" rx="3" fill="{t["faint"]}"/>')
    add(f'<clipPath id="lc"><rect x="32" y="{ly}" width="{W - 64}" height="6" rx="3"/></clipPath><g clip-path="url(#lc)">')
    lx = 32.0
    for lang in langs:
        lw = lang["pct"] * (W - 64)
        add(f'<rect x="{lx:.2f}" y="{ly}" width="{lw + .5:.2f}" height="6" fill="{lang["color"] or t["other"]}"/>')
        lx += lw
    add('</g>')
    lx = 32.0
    for lang in langs:
        name, pct = escape(lang["name"]), f'{lang["pct"] * 100:.0f}%'
        add(f'<circle cx="{lx + 4}" cy="{ly + 23}" r="4" fill="{lang["color"] or t["other"]}"/>')
        add(f'<text x="{lx + 13}" y="{ly + 27.5}" font-size="13" fill="{t["text"]}">{name}'
            f'<tspan fill="{t["muted"]}"> {pct}</tspan></text>')
        lx += 13 + text_width(f"{name} {pct}", 13) + 22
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
