# Вакансии компаний напрямую через открытые доски Greenhouse, Lever, Ashby (без ключа). Список компаний — config.json "ats_companies".
# Берём только удалённые и только с названием, похожим на нашу цель (роли из scoring/profile.json + junior/assistant и т.п.).
import json
import re

from core import config, http
from core.model import make_job
from scoring.score import P

NAME = "ats"
CAP = 150
_EXTRA = ["assistant", "support", "operations", "annotat", "trainer", "tutor", "associate", "specialist",
          "coordinator", "intern", "junior", "entry", "evaluator", "tester", "qa ", "content", "community", "writer"]
_KEYS = sorted({k for r in P["roles"].values() for k in r} | set(P["entry_positive"]) | set(_EXTRA))


def _relevant(title):
    t = title.lower()
    return any(k in t for k in _KEYS)


def _remote(text):
    return bool(re.search(r"remote|anywhere|worldwide|distributed", (text or "").lower()))


def _greenhouse(c):
    out = []
    for d in json.loads(http.get(f"https://boards-api.greenhouse.io/v1/boards/{c}/jobs")).get("jobs", []):
        loc = (d.get("location") or {}).get("name", "")
        if _remote(loc) and _relevant(d["title"]):
            out.append(make_job(NAME, f"gh-{c}-{d['id']}", d["title"], c, d["absolute_url"], loc, ["greenhouse"],
                                f"{d['title']} — {loc}", d.get("updated_at", "")))
    return out


def _lever(c):
    out = []
    for d in json.loads(http.get(f"https://api.lever.co/v0/postings/{c}?mode=json")):
        cat = d.get("categories") or {}
        loc = cat.get("location", "") or ""
        if (d.get("workplaceType") == "remote" or _remote(loc)) and _relevant(d["text"]):
            out.append(make_job(NAME, f"lv-{c}-{d['id']}", d["text"], c, d["hostedUrl"], loc or "Remote",
                                ["lever", cat.get("team", "")], d.get("descriptionPlain", ""), str(d.get("createdAt", ""))))
    return out


def _ashby(c):
    out = []
    data = json.loads(http.get(f"https://api.ashbyhq.com/posting-api/job-board/{c}?includeCompensation=true"))
    for d in data.get("jobs", []):
        loc = d.get("location", "") or ""
        if d.get("isListed", True) and (d.get("isRemote") or _remote(loc)) and _relevant(d["title"]):
            comp = (d.get("compensation") or {}).get("compensationTierSummary", "") or ""
            out.append(make_job(NAME, f"as-{c}-{d['id']}", d["title"], c, d["jobUrl"], loc or "Remote",
                                ["ashby", d.get("department", "")], d.get("descriptionPlain", ""),
                                d.get("publishedAt", ""), comp))
    return out


def fetch():
    cfg = config.load().get("ats_companies", {})
    jobs = []
    for kind, fn in (("greenhouse", _greenhouse), ("lever", _lever), ("ashby", _ashby)):
        for c in cfg.get(kind, []):
            try:
                jobs += fn(c)[:CAP]
            except Exception:
                continue  # компания закрыла доску или slug устарел — не роняем остальные
    return jobs
