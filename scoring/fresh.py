# Свежесть вакансии: приводит дату публикации из любого формата лент к ISO-дате и считает возраст в днях.
import datetime
import email.utils
import re


def parse(posted):
    """-> datetime (UTC, без tz) или None."""
    s = (posted or "").strip()
    if not s:
        return None
    try:
        if re.fullmatch(r"\d{9,11}", s):
            return datetime.datetime.utcfromtimestamp(int(s))
        if re.fullmatch(r"\d{12,14}", s):
            return datetime.datetime.utcfromtimestamp(int(s) / 1000)
        if re.match(r"\d{4}-\d{2}-\d{2}", s):
            d = datetime.datetime.fromisoformat(s.replace("Z", "+00:00").replace(" ", "T")[:25])
            return d.replace(tzinfo=None) if d.tzinfo is None else (d - d.utcoffset()).replace(tzinfo=None)
        d = email.utils.parsedate_to_datetime(s)
        return d.replace(tzinfo=None) if d.tzinfo is None else (d - d.utcoffset()).replace(tzinfo=None)
    except Exception:
        return None


def age_days(posted, now=None):
    d = parse(posted)
    if not d:
        return None
    return max(0, ((now or datetime.datetime.utcnow()) - d).days)


def iso(posted):
    d = parse(posted)
    return d.strftime("%Y-%m-%d") if d else ""
