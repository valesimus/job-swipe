# Оценка зарплаты в USD/мес из поля salary и текста вакансии. Только доллары; всё остальное -> 0 (неизвестно).
# Час = 160 ч/мес, год = /12. Значение «≈»: ориентир, не гарантия.
import re

_NUM = r"(\d[\d,]*(?:\.\d+)?)\s*(k)?"
_RE = re.compile(r"(?:\$|usd\s?)\s?" + _NUM + r"(?:\s?(?:-|–|to)\s?(?:\$|usd\s?)?\s?" + _NUM + r")?"
                 r"\s*(?:usd)?\s*(?:/|per|a)?\s*(hr|hour|h\b|year|yr|annual|annually|month|mo|week)?", re.I)
_SAL_RE = re.compile(_NUM + r"(?:\s?(?:-|–|to)\s?" + _NUM + r")?\s*(?:usd|\$)?\s*/?\s*(hr|hour|year|yr|annual|month|mo)?", re.I)


def _val(n, k):
    v = float(n.replace(",", ""))
    return v * 1000 if k else v


def _monthly(v, unit):
    unit = (unit or "").lower()
    if unit in ("hr", "hour", "h"):
        return v * 160
    if unit == "week":
        return v * 4.33
    if unit in ("month", "mo"):
        return v
    if unit in ("year", "yr", "annual", "annually") or v >= 12000:
        return v / 12
    return v * 160 if v < 200 else v  # число без единицы: <200 похоже на часовую ставку


def monthly_usd(salary, text):
    """Возвращает (USD/мес, откуда) или (0, '')."""
    s = (salary or "")
    if "USD" in s.upper() or "$" in s:
        s = re.sub(r"(\d),(\d)k", r"\1.\2k", s, flags=re.I)  # «35,3k» = 35.3k
        m = _SAL_RE.search(s.replace(",", ""))
        if m:
            lo = _val(m.group(1), m.group(2))
            hi = _val(m.group(3), m.group(4)) if m.group(3) else lo
            return int(_monthly((lo + hi) / 2, m.group(5))), "salary"
    best = 0
    body = (text or "")[:3000]
    for m in _RE.finditer(body):
        # из описания берём только явную оплату: есть единица (час/год/месяц) или рядом слова salary/pay/compensation
        context = body[max(0, m.start() - 50):m.start()].lower()
        if not m.group(5) and not re.search(r"salary|compensation|pay|rate|range|base|earn", context):
            continue
        lo = _val(m.group(1), m.group(2))
        hi = _val(m.group(3), m.group(4)) if m.group(3) else lo
        mo = _monthly((lo + hi) / 2, m.group(5))
        if 150 <= mo <= 30000:
            best = max(best, mo)
    return (int(best), "text") if best else (0, "")
