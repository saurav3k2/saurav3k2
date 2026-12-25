import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

repos = []
page = 1
while True:
    req = Request(f"https://api.github.com/users/saurav3k2/repos?per_page=100&page={page}", headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"], "User-Agent": "profile-stats"})
    with urlopen(req, timeout=30) as response:
        batch = json.load(response)
    repos.extend(batch)
    if len(batch) < 100:
        break
    page += 1
owned = [r for r in repos if not r["fork"]]
metrics = [("Public repositories", len(repos)), ("Stars on original repos", sum(r["stargazers_count"] for r in owned)), ("Original repositories", len(owned))]
parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 150" width="1000" height="150"><rect width="1000" height="150" rx="12" fill="#0b1628"/>']
for i, (label, value) in enumerate(metrics):
    x = 30 + i * 330
    parts.append(f'<text x="{x}" y="45" font-family="Arial" font-size="18" fill="#94a3b8">{label}</text><text x="{x}" y="100" font-family="Arial" font-size="42" fill="#38bdf8">{value}</text>')
parts.append("</svg>")
Path("assets/generated/stats.svg").write_text("".join(parts), encoding="utf-8")
