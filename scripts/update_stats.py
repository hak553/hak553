#!/usr/bin/env python3
"""Fetch live public GitHub stats for hak553 and regenerate assets/stats.svg."""

import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "hak553")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_PATH = Path("assets/stats.svg")


def gh_get(url: str):
    headers = {
        "User-Agent": "stats-updater",
        "Accept": "application/vnd.github+json",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fmt_num(n: int) -> str:
    return f"{n:02d}" if 0 <= n < 10 else f"{n:,}"


def main() -> None:
    user = gh_get(f"https://api.github.com/users/{USERNAME}")
    repos = gh_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100")

    public_repos = int(user.get("public_repos", 0))
    followers = int(user.get("followers", 0))
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
    location = (user.get("location") or "Iraq").strip().title()
    since_year = (user.get("created_at") or "2020")[:4]
    updated = datetime.now(timezone.utc).strftime("%d %b %Y").upper()

    svg = f"""<svg width="900" height="122" viewBox="0 0 900 122" fill="none" xmlns="http://www.w3.org/2000/svg">
  <rect x="0.5" y="0.5" width="899" height="118" fill="#0d0d0e" stroke="#2a241d" stroke-width="1"/>
  <rect x="0" y="116" width="900" height="3" fill="#d4b996"/>

  <line x1="180" y1="22" x2="180" y2="94" stroke="#241f19" stroke-width="1"/>
  <line x1="360" y1="22" x2="360" y2="94" stroke="#241f19" stroke-width="1"/>
  <line x1="540" y1="22" x2="540" y2="94" stroke="#241f19" stroke-width="1"/>
  <line x1="720" y1="22" x2="720" y2="94" stroke="#241f19" stroke-width="1"/>

  <text x="90" y="38" text-anchor="middle" fill="#a89070" font-family="Consolas, monospace" font-size="10" letter-spacing="2">PUBLIC REPOS</text>
  <text x="90" y="80" text-anchor="middle" fill="#f3ede4" font-family="Georgia, 'Times New Roman', serif" font-size="34">{fmt_num(public_repos)}</text>

  <text x="270" y="38" text-anchor="middle" fill="#a89070" font-family="Consolas, monospace" font-size="10" letter-spacing="2">TOTAL STARS</text>
  <text x="270" y="80" text-anchor="middle" fill="#f3ede4" font-family="Georgia, 'Times New Roman', serif" font-size="34">{fmt_num(total_stars)}</text>

  <text x="450" y="38" text-anchor="middle" fill="#a89070" font-family="Consolas, monospace" font-size="10" letter-spacing="2">FOLLOWERS</text>
  <text x="450" y="80" text-anchor="middle" fill="#f3ede4" font-family="Georgia, 'Times New Roman', serif" font-size="34">{fmt_num(followers)}</text>

  <text x="630" y="38" text-anchor="middle" fill="#a89070" font-family="Consolas, monospace" font-size="10" letter-spacing="2">BASED IN</text>
  <text x="630" y="77" text-anchor="middle" fill="#f3ede4" font-family="Georgia, 'Times New Roman', serif" font-size="24">{location}</text>

  <text x="810" y="38" text-anchor="middle" fill="#a89070" font-family="Consolas, monospace" font-size="10" letter-spacing="2">ON GITHUB SINCE</text>
  <text x="810" y="78" text-anchor="middle" fill="#f3ede4" font-family="Georgia, 'Times New Roman', serif" font-size="28">{since_year}</text>

  <text x="22" y="108" fill="#635b51" font-family="Consolas, monospace" font-size="9.5" letter-spacing="1.5">{USERNAME.upper()} · UPDATED {updated}</text>
</svg>
"""

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(
        f"Updated {OUT_PATH}: repos={public_repos}, stars={total_stars}, "
        f"followers={followers}, location={location}, since={since_year}"
    )


if __name__ == "__main__":
    main()
