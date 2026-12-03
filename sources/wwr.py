# We Work Remotely: RSS-ленты категорий.
import xml.etree.ElementTree as ET
from core import http
from core.model import make_job

NAME = "wwr"
FEEDS = [
    "remote-programming-jobs", "remote-full-stack-programming-jobs",
    "remote-customer-support-jobs", "remote-all-other-jobs",
]


def fetch():
    jobs, seen = [], set()
    for f in FEEDS:
        try:
            root = ET.fromstring(http.get(f"https://weworkremotely.com/categories/{f}.rss"))
        except Exception:
            continue
        for it in root.iter("item"):
            link = (it.findtext("link") or "").strip()
            if not link or link in seen:
                continue
            seen.add(link)
            full = it.findtext("title") or ""
            company, _, title = full.partition(":")
            if not title:
                company, title = "", full
            jobs.append(make_job(NAME, link.rstrip("/").split("/")[-1], title, company, link,
                                 it.findtext("region") or "", [f.replace("remote-", "").replace("-jobs", "")],
                                 it.findtext("description") or "", it.findtext("pubDate") or ""))
    return jobs
