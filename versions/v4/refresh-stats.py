"""Refresh the live fields without rebuilding the V4 hero or static artwork."""

from pathlib import Path
import os
import re
import subprocess
import sys
import tempfile
import time
from urllib.error import URLError

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
sys.path.insert(0, str(HERE.parent / "v2" / "scripts"))
import build as v2


def fetch_wakatime():
    token = os.environ.get("WAKATIME_TOKEN", "").strip()
    if not token:
        print("::warning::WAKATIME_TOKEN is missing. Keeping the existing WakaTime charts.")
        return None

    url = "https://api.wakatime.com/api/v1/users/current/stats/last_7_days"
    for attempt in range(3):
        try:
            status, payload = v2.http_json(url, {"Authorization": f"Bearer {token}", "Accept": "application/json"})
        except (URLError, TimeoutError, ValueError):
            status, payload = 0, {}
        stats = payload.get("data") if isinstance(payload, dict) else None
        if status == 200 and isinstance(stats, dict) and stats.get("is_up_to_date") is not False:
            if isinstance(stats.get("languages"), list) and isinstance(stats.get("total_seconds"), (int, float)):
                return stats
        if status not in {0, 200, 202, 429, 500, 502, 503, 504} or attempt == 2:
            break
        time.sleep(2 ** (attempt + 1))

    hint = " Check the personal OAuth token and read_stats scope." if status in {401, 403} else ""
    outcome = f"HTTP {status}" if status and status != 200 else "no fresh stats"
    print(f"::warning::WakaTime returned {outcome}. Keeping the existing charts.{hint}")
    return None


def write_chart(name, data):
    (ASSETS / name).write_text(data.strip() + "\n", encoding="utf-8", newline="\n")


def update_last_push(repos):
    newest = next((repo for repo in repos if not repo["fork"] and not repo["private"]
                   and repo["name"].casefold() != v2.USER.casefold()), None)
    if newest is None:
        return
    path = HERE / "README.md"
    readme = path.read_text(encoding="utf-8")
    updated, count = re.subn(
        r"^- Last push: .+$", lambda _: f"- Last push: [{newest['name']}]({newest['html_url']})",
        readme, flags=re.MULTILINE,
    )
    if count != 1:
        raise ValueError("Expected one Last push line in the V4 README")
    if updated != readme:
        path.write_text(updated, encoding="utf-8", newline="\n")


def main():
    token = v2.token()
    if not token:
        raise SystemExit("GitHub authentication is required to refresh profile stats.")

    github = v2.fetch_github(token)
    recent = v2.gh_rest(f"users/{v2.USER}/repos?type=owner&sort=pushed&per_page=30", token)
    featured = [v2.gh_rest(f"repos/{v2.USER}/{project['repo']}", token) for project in v2.FEATURED]
    waka = fetch_wakatime()

    # Render fresh metadata through the existing repo-card animation generator.
    with tempfile.TemporaryDirectory() as directory:
        for index, (project, meta) in enumerate(zip(v2.FEATURED, featured, strict=True)):
            card = {"title": project.get("title", project["repo"]),
                    "desc": project.get("desc") or meta.get("description") or "",
                    "language": meta.get("language"), "stars": meta.get("stargazers_count", 0)}
            for theme, colors in v2.cards.THEMES.items():
                file = Path(directory) / f"repo-{project['repo'].lower()}-{theme}.svg"
                file.write_text(v2.cards.render_repo(colors, card, index) + "\n", encoding="utf-8", newline="\n")
        subprocess.run(["node", str(HERE / "build-project-cards.mjs"), directory], check=True)

    for theme, colors in v2.cards.THEMES.items():
        write_chart(f"activity-{theme}.svg", v2.cards.render_activity(colors, github))
        if waka is not None:
            write_chart(f"waka-{theme}.svg", v2.cards.render_waka(colors, waka))
    update_last_push(recent)


if __name__ == "__main__":
    main()
