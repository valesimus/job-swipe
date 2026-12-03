# Общий RSS-коннектор: ленты из config.json "rss_feeds" ([{"name","url"}]). Новая лента — одна строка в конфиге.
import xml.etree.ElementTree as ET

from core import config, http
from core.model import make_job

NAME = "rss"


def fetch():
    jobs = []
    for f in config.load().get("rss_feeds", []):
        try:
            root = ET.fromstring(http.get(f["url"]))
        except Exception:
            continue
        for it in root.iter("item"):
            link = (it.findtext("link") or "").strip()
            if not link:
                continue
            full = it.findtext("title") or ""
            company, _, title = full.partition(":")
            if not title:
                company, title = "", full
            jobs.append(make_job(NAME, f"{f['name']}-{link.rstrip('/').split('/')[-1]}", title, company, link,
                                 it.findtext("region") or "", [f["name"]], it.findtext("description") or "",
                                 it.findtext("pubDate") or ""))
    return jobs
