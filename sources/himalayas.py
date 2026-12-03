# Himalayas: публичный API https://himalayas.app/jobs/api (+ /search?q=). Пустые locationRestrictions = весь мир.
import json
import urllib.parse
from core import http
from core.model import make_job

NAME = "himalayas"
QUERIES = ["virtual assistant", "vibe coding", "ai automation", "prompt engineer", "junior developer",
           "customer support", "data entry", "no-code", "ai agent", "entry level"]


def _rows(url):
    try:
        return json.loads(http.get(url)).get("jobs", [])
    except Exception:
        return []


def fetch():
    jobs, seen = [], set()
    urls = [f"https://himalayas.app/jobs/api/search?q={urllib.parse.quote(q)}&sort=recent" for q in QUERIES]
    urls.append("https://himalayas.app/jobs/api?limit=100")
    for u in urls:
        for d in _rows(u):
            link = d.get("applicationLink") or d.get("guid")
            if not link or link in seen:
                continue
            seen.add(link)
            loc = ", ".join(d.get("locationRestrictions") or []) or "Worldwide"
            sal = ""
            if d.get("minSalary"):
                sal = f"{d['minSalary']}-{d.get('maxSalary')} {d.get('currency', '')}/{d.get('salaryPeriod', '')}"
            tags = (d.get("categories") or []) + (d.get("seniority") or [])
            jobs.append(make_job(NAME, link.rsplit("/", 1)[-1], d["title"], d.get("companyName", ""), link,
                                 loc, tags, d.get("description") or d.get("excerpt", ""),
                                 str(d.get("pubDate", "")), sal))
    return jobs
