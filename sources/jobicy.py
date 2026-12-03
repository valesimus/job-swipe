# Jobicy: публичный API https://jobicy.com/api/v2/remote-jobs
import json
import urllib.parse
from core import http
from core.model import make_job

NAME = "jobicy"
TAGS = ["ai", "python", "javascript", "assistant", "support", "no-code"]


def fetch():
    jobs, seen = [], set()
    for tag in TAGS:
        url = "https://jobicy.com/api/v2/remote-jobs?count=50&tag=" + urllib.parse.quote(tag)
        try:
            data = json.loads(http.get(url))
        except Exception:
            continue
        for d in data.get("jobs", []):
            if d["id"] in seen:
                continue
            seen.add(d["id"])
            ind = d.get("jobIndustry") or []
            sal = ""
            if d.get("annualSalaryMin"):
                sal = f"{d.get('annualSalaryMin')}-{d.get('annualSalaryMax')} {d.get('salaryCurrency', '')}/yr"
            jobs.append(make_job(NAME, d["id"], d["jobTitle"], d.get("companyName", ""), d["url"],
                                 d.get("jobGeo", ""), ind if isinstance(ind, list) else [ind],
                                 d.get("jobDescription") or d.get("jobExcerpt", ""),
                                 d.get("pubDate", ""), sal))
    return jobs
