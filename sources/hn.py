# Hacker News «Ask HN: Who is hiring?» — последняя ветка месяца через Algolia (без ключа). Берём комментарии с «remote».
import json
import re

from core import http
from core.model import make_job

NAME = "hn"


def fetch():
    hits = json.loads(http.get("https://hn.algolia.com/api/v1/search_by_date?tags=story,author_whoishiring&hitsPerPage=6")).get("hits", [])
    thread = next((h for h in hits if "who is hiring" in (h.get("title") or "").lower()), None)
    if not thread:
        return []
    item = json.loads(http.get(f"https://hn.algolia.com/api/v1/items/{thread['objectID']}", timeout=60))
    jobs = []
    for c in item.get("children", []):
        text = c.get("text") or ""
        if not text or not re.search(r"remote", text, re.I):
            continue
        header = re.split(r"<p>", text)[0]
        parts = [p.strip() for p in re.sub(r"<[^>]+>", " ", header).split("|")]
        company = parts[0][:80]
        title = " | ".join(parts[1:3]) if len(parts) > 1 else parts[0]
        jobs.append(make_job(NAME, c["id"], title[:150], company, f"https://news.ycombinator.com/item?id={c['id']}",
                             "Remote" if not re.search(r"us only|usa only|us-only", header, re.I) else "US only",
                             ["hn"], text, c.get("created_at", "")))
    return jobs
