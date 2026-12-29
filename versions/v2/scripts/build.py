#!/usr/bin/env python3
"""Builds the generated parts of the profile README.

Writes theme-aware (light + dark) SVGs to assets/generated/ and refreshes the
marked sections of README.md. Standard library only.

Env:
  GITHUB_TOKEN     token for the GitHub API (falls back to `gh auth token` locally)
  WAKATIME_TOKEN   WakaTime OAuth token with read_stats scope (optional)
  SAMPLE_WAKA=1    render the WakaTime card from sample data (local preview only)
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from html import escape
from pathlib import Path

USER = "itsmeradiant"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "generated"
README = ROOT / "README.md"
NOW_FILE = ROOT / "now.md"

# Public repos shown as cards. `desc` overrides the GitHub description.
FEATURED = [
    {"repo": "UltraMegaCTFdSuperDuperDeployinator9000", "title": "CTFd Deployinator",
     "desc": "Terraform for spinning up CTFd when you have an event on Saturday and nothing deployed on Thursday."},
    {"repo": "epic-free-watcher",
     "desc": "Checks the Epic Games Store for free games on a schedule and pings Discord. Runs entirely on Actions."},
    {"repo": "Tryhackme-Rooms",
     "desc": "350+ free TryHackMe rooms, sorted by topic. Handy if you're starting out and don't know where to go next."},
    {"repo": "Grub-Themes",
     "desc": "A small script to preview and switch GRUB themes, because the default boot menu is ugly."},
]

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cards  # noqa: E402


# Contact links: (file key, icon, label, accent). Swap the placeholder domain once the new one is live.
LINKS = [
    ("web", "globe", "radiant.example", "peach"),
    ("linkedin", "linkedin", "LinkedIn", "lav"),
    ("x", "x", "@itsmerad1ant", "blush"),
    ("htb", "hackthebox", "Hack The Box", "sage"),
    ("thm", "tryhackme", "TryHackMe", "sky"),
    ("mail", "mail", "hello@radiant.example", "lav"),
]


# --------------------------------------------------------------------------- helpers

def token() -> str | None:
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        return tok
    try:
        return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


def http_json(url: str, headers: dict, body: dict | None = None) -> tuple[int, dict]:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "profile-readme-builder", **headers})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        return e.code, {}


def gql(query: str, variables: dict, tok: str) -> dict:
    status, data = http_json("https://api.github.com/graphql",
                             {"Authorization": f"bearer {tok}", "Content-Type": "application/json"},
                             {"query": query, "variables": variables})
    if status != 200 or "errors" in data:
        raise RuntimeError(f"GraphQL failed ({status}): {data.get('errors')}")
    return data["data"]


def gh_rest(path: str, tok: str):
    status, data = http_json(f"https://api.github.com/{path}",
                             {"Authorization": f"bearer {tok}", "Accept": "application/vnd.github+json"})
    if status != 200:
        raise RuntimeError(f"GET {path} -> {status}")
    return data


# --------------------------------------------------------------------------- github data

def write(name: str, content: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(content.strip() + "\n", encoding="utf-8")


def fetch_github(tok: str) -> dict:
    q = """query($login:String!){ user(login:$login){
      createdAt followers{totalCount}
      repositories(ownerAffiliations:OWNER, isFork:false, first:100, privacy:PUBLIC){ totalCount nodes{ stargazerCount } }
      contributionsCollection{ contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } }
    }}"""
    u = gql(q, {"login": USER}, tok)["user"]
    days = [d for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    cal_weeks = u["contributionsCollection"]["contributionCalendar"]["weeks"]
    weeks = [[d["contributionCount"] for d in w["contributionDays"]] for w in cal_weeks]
    week_starts = [w["contributionDays"][0]["date"] for w in cal_weeks]

    # all-time contributions, one query per calendar year
    created = dt.datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))
    now = dt.datetime.now(dt.timezone.utc)
    total = 0
    for year in range(created.year, now.year + 1):
        start = max(created, dt.datetime(year, 1, 1, tzinfo=dt.timezone.utc))
        end = min(now, dt.datetime(year, 12, 31, 23, 59, 59, tzinfo=dt.timezone.utc))
        yq = """query($login:String!,$from:DateTime!,$to:DateTime!){ user(login:$login){
               contributionsCollection(from:$from,to:$to){ contributionCalendar{ totalContributions } } } }"""
        total += gql(yq, {"login": USER, "from": start.isoformat(), "to": end.isoformat()}, tok)[
            "user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]

    counts = [d["contributionCount"] for d in days]
    # current streak: allow today to be empty without breaking it
    cur, i = 0, len(counts) - 1
    if i >= 0 and counts[i] == 0:
        i -= 1
    while i >= 0 and counts[i] > 0:
        cur, i = cur + 1, i - 1
    longest = run = 0
    for c in counts:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)

    return {
        "year": u["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        "last30": sum(counts[-30:]),
        "last7": counts[-7:],
        "total": total,
        "current": cur,
        "longest": longest,
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "repos": u["repositories"]["totalCount"],
        "followers": u["followers"]["totalCount"],
        "weeks": weeks,
        "week_starts": week_starts,
        "since": created.year,
    }


# --------------------------------------------------------------------------- wakatime

SAMPLE_WAKA = {
    "human_readable_total": "21 hrs 14 mins", "total_seconds": 76440, "human_readable_daily_average": "3 hrs 2 mins",
    "languages": [
        {"name": "TypeScript", "percent": 34.1, "text": "7 hrs 14 mins"},
        {"name": "YAML", "percent": 17.6, "text": "3 hrs 44 mins"},
        {"name": "Python", "percent": 14.2, "text": "3 hrs 1 min"},
        {"name": "Go", "percent": 11.8, "text": "2 hrs 30 mins"},
        {"name": "Bash", "percent": 9.4, "text": "2 hrs"},
        {"name": "HCL", "percent": 6.3, "text": "1 hr 20 mins"},
    ],
}


def fetch_waka() -> dict | None:
    if os.environ.get("SAMPLE_WAKA") == "1":
        return SAMPLE_WAKA
    tok = os.environ.get("WAKATIME_TOKEN")
    if not tok:
        return None
    status, data = http_json("https://wakatime.com/api/v1/users/current/stats/last_7_days",
                             {"Authorization": f"Bearer {tok}"})
    if status == 202:
        print("wakatime: stats still being computed, keeping previous card")
        return None
    if status != 200:
        print(f"wakatime: HTTP {status}, keeping previous card (is the OAuth token valid with read_stats scope?)")
        return None
    return data.get("data")


# --------------------------------------------------------------------------- readme sections

def replace_section(text: str, name: str, body: str) -> str:
    pat = re.compile(rf"(<!--START:{name}-->)(.*?)(<!--END:{name}-->)", re.S)
    if not pat.search(text):
        print(f"readme: marker {name} not found", file=sys.stderr)
        return text
    return pat.sub(lambda m: f"{m.group(1)}\n{body.strip()}\n{m.group(3)}", text)


def ago(iso: str) -> str:
    d = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))).days
    return "today" if d < 1 else "yesterday" if d < 2 else f"{d} days ago" if d < 30 else f"{d // 30} mo ago"


def now_section(tok: str | None) -> str:
    raw = NOW_FILE.read_text(encoding="utf-8")
    bullets = [l for l in re.sub(r"<!--.*?-->", "", raw, flags=re.S).splitlines() if l.strip().startswith("-")]
    out = "\n".join(bullets)
    if tok:
        try:
            repos = gh_rest(f"users/{USER}/repos?type=owner&sort=pushed&per_page=10", tok)
            cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=45)
            recent = [r for r in repos if not r["fork"] and not r["private"] and r["name"] != USER
                      and dt.datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")) > cutoff][:3]
            if recent:
                links = ", ".join(f"[{r['name']}]({r['html_url']}) <sub>{ago(r['pushed_at'])}</sub>" for r in recent)
                out += f"\n- Last pushed to {links}"
        except Exception as e:  # keep the hand-written part even if the API is down
            print(f"now: {e}", file=sys.stderr)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y")
    return out + f"\n\n<sub>updated {stamp}</sub>"


# --------------------------------------------------------------------------- main

# The Hairline figure beside the name, from art/<name>.js.
HERO = "yard"

def main() -> None:
    # art/record.mjs <name> writes frames-<name>.json (large, not committed); it is compiled once into <name>-figure.json
    figures = {}
    for name in [HERO]:
        raw, fig = ROOT / "art" / f"frames-{name}.json", ROOT / "art" / f"{name}-figure.json"
        if raw.exists():
            fig.write_text(json.dumps(cards.compile_figure(json.loads(raw.read_text(encoding="utf-8")))), encoding="utf-8")
        if fig.exists():
            figures[name] = json.loads(fig.read_text(encoding="utf-8"))
    T = cards.THEMES
    for name, th in T.items():
        write(f"hero-{name}.svg", cards.render_hero_hairline(th, figures.get(HERO)))
        write(f"stack-{name}.svg", cards.render_stack(th))
        write(f"footer-{name}.svg", cards.render_footer(th))
        for key, icon, label, acc in LINKS:
            write(f"link-{key}-{name}.svg", cards.render_link(th, icon, label, acc))

    tok = token()
    if not tok:
        print("no GitHub token: skipping GitHub cards", file=sys.stderr)
    else:
        g = fetch_github(tok)
        for name, th in T.items():
            write(f"activity-{name}.svg", cards.render_activity(th, g))
        for i, f in enumerate(FEATURED):
            meta = gh_rest(f"repos/{USER}/{f['repo']}", tok)
            card = {"title": f.get("title", f["repo"]), "desc": f.get("desc") or meta.get("description") or "",
                    "language": meta.get("language"), "stars": meta.get("stargazers_count", 0)}
            for name, th in T.items():
                write(f"repo-{f['repo'].lower()}-{name}.svg", cards.render_repo(th, card, i))

    waka = fetch_waka()
    if waka:
        for name, th in T.items():
            write(f"waka-{name}.svg", cards.render_waka(th, waka))

    text = README.read_text(encoding="utf-8")
    text = replace_section(text, "now", now_section(tok))
    README.write_text(text, encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
