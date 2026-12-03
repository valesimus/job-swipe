# RemoteOK: публичный JSON https://remoteok.com/api (условие сайта: ссылка на вакансию ведёт на их страницу).
import json
from core import http
from core.model import make_job

NAME = "remoteok"


def fetch():
    data = json.loads(http.get("https://remoteok.com/api"))
    jobs = []
    for d in data:
        if not isinstance(d, dict) or not d.get("position"):
            continue  # первый элемент - юридическая заметка
        sal = ""
        if d.get("salary_min") or d.get("salary_max"):
            sal = f"${d.get('salary_min', 0)}-{d.get('salary_max', 0)}/yr"
        jobs.append(make_job(NAME, d["id"], d["position"], d.get("company", ""),
                             d.get("url") or d.get("apply_url", ""), d.get("location", ""),
                             d.get("tags"), d.get("description", ""), d.get("date", ""), sal))
    return jobs
