# Remotive: публичный API https://remotive.com/api/remote-jobs?category=... (просят редкие запросы - берём 3 категории).
import json
from core import http
from core.model import make_job

NAME = "remotive"
CATEGORIES = ["software-dev", "customer-support", "all-others"]


def fetch():
    jobs, seen = [], set()
    for cat in CATEGORIES:
        try:
            data = json.loads(http.get(f"https://remotive.com/api/remote-jobs?category={cat}&limit=100"))
        except Exception:
            continue
        for d in data.get("jobs", []):
            if d["id"] in seen:
                continue
            seen.add(d["id"])
            jobs.append(make_job(NAME, d["id"], d["title"], d.get("company_name", ""), d["url"],
                                 d.get("candidate_required_location", ""), d.get("tags"),
                                 d.get("description", ""), d.get("publication_date", ""),
                                 d.get("salary", "")))
    return jobs
