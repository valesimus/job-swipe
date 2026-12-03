# Оценка вакансии 0-100 под профиль (scoring/profile.json). Правила простые и видны в reasons.
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "profile.json"), encoding="utf-8") as f:
    P = json.load(f)


def _hits(text, words):
    return [w for w in words if w in text]


def _has(text, kw):
    """Слово целиком: «bot» не находится в «robot», «node» — в «anode»; длинные фразы — с границей слева."""
    pat = r"(?<![a-z0-9])" + re.escape(kw) + (r"(?![a-z0-9])" if len(kw) <= 5 else "")
    return re.search(pat, text) is not None


def score(job):
    title = job["title"].lower()
    body = (job["tags"] + " " + job["description"][:2500]).lower()
    loc = job["location"].lower()
    reasons = []

    best_role, best = "", 0
    for role, kws in P["roles"].items():
        s = 0
        for kw, w in kws.items():
            if _has(title, kw):
                s += w * 2
            elif _has(body, kw):
                s += w
        if s > best:
            best_role, best = role, s
    base = min(best, 55)
    if best_role:
        reasons.append(f"роль {best_role} +{base}")

    total = base
    entry = _hits(title, P["entry_positive"]) or _hits(body[:800], ["junior", "entry level", "entry-level", "no experience"])
    if entry:
        total += 15
        reasons.append(f"уровень/формат: {entry[0]} +15")

    neg = _hits(title, P["title_negative"])
    if neg:
        total -= 40
        reasons.append(f"в названии «{neg[0].strip()}» -40")
    yrs = [int(m) for m in re.findall(r"(\d+)\+?\s*(?:years|yrs)", body)]
    if yrs and max(yrs) >= 3:
        total -= 25
        reasons.append(f"требуют {max(yrs)}+ лет -25")
    dn = _hits(body, P["desc_negative"])
    if dn:
        total -= 20
        reasons.append(f"ограничение «{dn[0]}» -20")

    good = _hits(loc, P["location_good"])
    bad = _hits(loc, P["location_bad"])
    if good:
        total += 10
        reasons.append("подходит по локации +10")
    elif loc and loc not in ("remote", "worldwide"):
        # указан конкретный регион/штат/страна без Азии и «worldwide» - вам недоступно
        total -= 35
        reasons.append(f"регион «{(bad or [loc])[0][:30]}» -35")

    return max(0, min(100, total)), best_role or "other", "; ".join(reasons)
