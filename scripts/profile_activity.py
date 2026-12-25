import json
import os
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

def api(url, payload=None):
    req = Request(url, data=json.dumps(payload).encode() if payload else None, headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"], "User-Agent": "profile-activity", "Content-Type": "application/json"})
    with urlopen(req, timeout=30) as response:
        return json.load(response)

def save(name, height, body):
    Path(f"assets/generated/{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}"><rect width="1000" height="{height}" rx="12" fill="#171d2e"/>{body}</svg>', encoding="utf-8")

def text(x,y,value,size=18,color="#ebe9f4"):
    return f'<text x="{x}" y="{y}" font-family="Arial" font-size="{size}" fill="{color}">{escape(str(value))}</text>'

repos = []
page = 1
while True:
    batch = api(f"https://api.github.com/users/saurav3k2/repos?per_page=100&page={page}")
    repos.extend(batch)
    if len(batch) < 100:
        break
    page += 1
counts = Counter()
for repo in repos:
    if not repo["fork"]:
        counts.update(api(repo["languages_url"]))
total = sum(counts.values())
body = text(30,35,"MOST USED LANGUAGES / public original repositories",20,"#a9b4f5")
colors = ["#a9b4f5","#e7a9c8","#86d3c1","#f1b9a1","#d1b0ef","#b7bdd0"]
for i,(lang,n) in enumerate(counts.most_common(6)):
    y = 70+i*35
    body += text(30,y,lang) + f'<rect x="250" y="{y-14}" width="{600*n/max(total,1):.2f}" height="16" rx="4" fill="{colors[i]}"/>' + text(870,y,f"{100*n/max(total,1):.1f}%")
save("langs",300,body)
query = """query { user(login: "saurav3k2") { contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { contributionCount color } } } } } }"""
data = api("https://api.github.com/graphql", {"query":query})
cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
body = text(30,35,f'CONTRIBUTIONS / {cal["totalContributions"]} in the past year',20,"#a9b4f5")
for i,week in enumerate(cal["weeks"]):
    for j,day in enumerate(week["contributionDays"]):
        n = day["contributionCount"]
        color = "#222a3d" if not n else "#526b78" if n < 4 else "#659e95" if n < 10 else "#86d3c1"
        body += f'<rect x="{30+i*17}" y="{55+j*17}" width="13" height="13" rx="2" fill="{color}"><title>{n} contributions</title></rect>'
save("contrib",195,body)
