"""Render the profile card using only public GitHub data."""
from datetime import datetime, timezone
from pathlib import Path
import json
import os
from urllib.request import Request, urlopen
from urllib.parse import quote
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
OWNER = "YBerkayAltin"

def list_public(endpoint):
    results = []
    page = 1
    while True:
        url = f"https://api.github.com/users/{quote(OWNER)}/{endpoint}{'&' if '?' in endpoint else '?'}per_page=100&page={page}"
        headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-stats", "X-GitHub-Api-Version": "2022-11-28"}
        token = os.getenv("GH_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
        with urlopen(Request(url, headers=headers), timeout=30) as response:
            batch = json.load(response)
        if not isinstance(batch, list):
            raise ValueError("Unexpected GitHub API response")
        results.extend(item for item in batch if item.get("private") is False)
        if len(batch) < 100:
            return results
        page += 1

repos = list_public("repos?type=owner")
projects = [repo for repo in repos if not repo["fork"] and repo["name"].casefold() != OWNER.casefold()]
stars = list_public("starred")
today = datetime.now(timezone.utc).strftime("%d %b %Y").upper()

template = (ROOT / ".github" / "activity-template.svg").read_text(encoding="utf-8")
values = {
    "PUBLIC_REPOS": str(len(repos)),
    "NONFORK_PROJECTS": str(len(projects)),
    "STARRED_REPOS": str(len(stars)),
    "UPDATE_DATE": today,
}
for key, value in values.items():
    template = template.replace("{{" + key + "}}", value)
ET.fromstring(template)
(ROOT / "activity.svg").write_text(template, encoding="utf-8", newline="\n")
print(f"Updated public repositories: {len(repos)}, non-fork projects: {len(projects)}, starred repositories: {len(stars)}")
