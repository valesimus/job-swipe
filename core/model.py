# Единая форма вакансии для всех источников.
import html
import re


def clean(text, limit=4000):
    text = html.unescape(text or "")  # часть лент отдаёт HTML в экранированном виде
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()[:limit]


def make_job(source, ext_id, title, company, url, location="", tags=None,
             description="", posted="", salary=""):
    return {
        "id": f"{source}:{ext_id}",
        "source": source,
        "title": clean(title, 200),
        "company": clean(company, 120),
        "url": url,
        "location": clean(location, 160),
        "tags": ",".join(tags or []),
        "description": clean(description),
        "posted": posted or "",
        "salary": clean(salary, 80),
        "role": "",
        "score": 0,
        "reasons": "",
        "pay": 0,
        "market": "",
        "summary": "",
    }
