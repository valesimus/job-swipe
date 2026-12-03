# Единая точка: оценка, зарплата, рынок и русская сводка. Заполняет поля вакансии на месте.
from scoring.score import score
from scoring.pay import monthly_usd
from scoring.fresh import age_days, iso
from scoring.summary import make_summary, market


def enrich(job):
    s, role, reasons = score(job)
    pay, _ = monthly_usd(job["salary"], job["description"])
    reasons = [reasons] if reasons else []
    # цель — самые большие зарплаты: бонус за оплату, штраф за явно меньше 200 USD/мес
    if pay >= 6000:
        s += 20; reasons.append(f"оплата ≈${pay}/мес +20")
    elif pay >= 4000:
        s += 15; reasons.append(f"оплата ≈${pay}/мес +15")
    elif pay >= 2500:
        s += 10; reasons.append(f"оплата ≈${pay}/мес +10")
    elif pay >= 1000:
        s += 5; reasons.append(f"оплата ≈${pay}/мес +5")
    elif 0 < pay < 200:
        s -= 20; reasons.append(f"оплата ≈${pay}/мес ниже 200 -20")
    # свежесть (идея max_age_days из проекта аренды): новое выше, старше срока — вниз
    from core import config
    age = age_days(job["posted"])
    job["posted"] = iso(job["posted"]) or job["posted"]
    if age is not None:
        if age <= 3:
            s += 5; reasons.append("свежая (≤3 дн.) +5")
        elif age > config.load()["max_age_days"]:
            s -= 15; reasons.append(f"старая ({age} дн.) -15")
    job["role"], job["pay"] = role, pay
    job["market"] = market(job)
    if job["market"] == "us" and "подходит по локации" in " ".join(reasons):
        s += 5; reasons.append("американский работодатель +5")
    job["score"] = max(0, min(100, s))
    job["reasons"] = "; ".join(reasons)
    job["summary"] = make_summary(job, pay)
    if age is not None:
        job["summary"] += f" Опубликовано {age} дн. назад." if age else " Опубликовано сегодня."
    return job
