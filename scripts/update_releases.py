"""Rewrite the Latest releases block in README.md from the GitHub API."""
import datetime
import json
import os
import re
import urllib.request

REPOS = {"jidr-dev/jidr": "Jidr", "AbdurahmanAlmehdi/x-path": "XPath"}
LIMIT = 6
START, END = "<!-- releases:start -->", "<!-- releases:end -->"


def fetch(repo):
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/releases?per_page=20")
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as res:
        return json.load(res)


releases = []
for repo, name in REPOS.items():
    for r in fetch(repo):
        if r.get("draft") or r.get("prerelease") or not r.get("published_at"):
            continue
        releases.append((r["published_at"], name, r["tag_name"], r["html_url"]))

releases.sort(reverse=True)
lines = []
for published, name, tag, url in releases[:LIMIT]:
    day = datetime.datetime.fromisoformat(published.replace("Z", "+00:00"))
    lines.append(f"- **{name}** [{tag}]({url}) · {day:%b} {day.day}, {day.year}")

path = os.path.join(os.path.dirname(__file__), "..", "README.md")
text = open(path, encoding="utf-8").read()
block = f"{START}\n" + "\n".join(lines) + f"\n{END}"
text = re.sub(re.escape(START) + r".*?" + re.escape(END), block, text, flags=re.S)
open(path, "w", encoding="utf-8").write(text)
