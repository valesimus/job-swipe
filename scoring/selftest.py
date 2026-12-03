# Самотест оценки (идея price.py 36/36 из проекта аренды): python -m scoring.selftest
# Проверяет разбор зарплаты, даты и роль/сводку на известных примерах. Ошибка = выход с кодом 1.
import datetime
import sys

from core.model import make_job
from scoring.enrich import enrich
from scoring.fresh import age_days
from scoring.pay import monthly_usd

PAY = [
    ("$35,3k- $52k", "", 2941),
    ("340000-390000 USD/annual", "", 30416),
    ("", "Pay: $15-20/hr, part-time", 2800),
    ("", "salary $60,000 per year", 5000),
    ("", "we raised $50 million in funding", 0),
    ("", "revenue grew to $5,000,000 last year", 0),
    ("", "paid $20 per hour", 3200),
    ("", "", 0),
]
NOW = datetime.datetime(2026, 11, 27, 12, 0, 0)
DATES = [("2026-11-26T10:00:00Z", 1), ("Thu, 26 Nov 2026 09:00:00 +0000", 1), ("1795700000", None),
         ("2026-11-27 08:00:00", 0), ("", None), ("мусор", None)]


def main():
    ok = bad = 0
    for sal, txt, want in PAY:
        got = monthly_usd(sal, txt)[0]
        if abs(got - want) <= max(60, want * 0.02):
            ok += 1
        else:
            bad += 1
            print(f"PAY fail: {sal!r} {txt!r} -> {got}, ждали {want}")
    for s, want in DATES:
        got = age_days(s, NOW)
        if want is None or got == want:
            ok += 1
        else:
            bad += 1
            print(f"DATE fail: {s!r} -> {got}, ждали {want}")
    j = make_job("t", "1", "Virtual Assistant", "Acme", "http://x", "Worldwide", [], "Part-time, no experience needed. $15/hr.")
    enrich(j)
    for cond, name in [(j["role"] == "va", "роль va"), (j["pay"] > 2000, "оплата из часа"),
                       ("Виртуальный ассистент" in j["summary"], "сводка по-русски"), (j["score"] >= 40, "балл ≥40")]:
        if cond:
            ok += 1
        else:
            bad += 1
            print("ENRICH fail:", name, j["role"], j["pay"], j["score"])
    sr = make_job("t", "2", "Senior Staff Engineer", "Acme", "http://x", "US Only", [], "8+ years of experience required.")
    enrich(sr)
    if sr["score"] <= 15:
        ok += 1
    else:
        bad += 1
        print("ENRICH fail: senior US-only должен быть низким, балл", sr["score"])
    print(f"самотест: {ok}/{ok + bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
