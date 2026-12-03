# Краткая сводка вакансии на русском по правилам (без LLM): роль, уровень, оплата, где, формат, навыки.
# Это не перевод описания, а выжимка найденных фактов; полный текст — по ссылке на вакансию.
import re

ROLE_RU = {
    "vibe": "Вайбкодинг / AI-разработка",
    "basic": "Работа без спецзнаний (логика, разметка, тесты)",
    "va": "Виртуальный ассистент",
    "cool": "Необычная / интересная роль",
    "other": "Прочее",
}
SKILLS = {
    "python": "Python", "javascript": "JavaScript", "typescript": "TypeScript", "react": "React",
    "svelte": "Svelte", "node": "Node", "sql": "SQL", "zapier": "Zapier", "n8n": "n8n", "make.com": "Make",
    "airtable": "Airtable", "notion": "Notion", "excel": "Excel", "google sheets": "Google Sheets",
    "crm": "CRM", "hubspot": "HubSpot", "salesforce": "Salesforce", "shopify": "Shopify",
    "wordpress": "WordPress", "webflow": "Webflow", "chatgpt": "ChatGPT", "claude": "Claude",
    "openai": "OpenAI", "figma": "Figma", "canva": "Canva", "slack": "Slack", "zoom": "Zoom",
    "calendar": "календарь", "inbox": "почта", "data entry": "ввод данных", "annotation": "разметка данных",
    "prompt": "промпты", "llm": "LLM",
}
_US = re.compile(r"\b(united states|usa|u\.s\.|us-based|american|new york|san francisco|california|texas|"
                 r"est|pst|cst|eastern time|pacific time)\b", re.I)


def market(job):
    return "us" if _US.search(job["location"] + " " + job["description"][:1500]) else "other"


def _where(loc):
    l = loc.lower()
    if not l:
        return "локация не указана"
    if any(w in l for w in ("worldwide", "anywhere", "global", "any location", "international")):
        return "из любой страны"
    if "asia" in l or "apac" in l or "vietnam" in l:
        return "Азия, подходит"
    return f"только «{loc[:40]}», скорее не подходит"


def make_summary(job, pay):
    t = job["title"].lower()
    body = (job["tags"] + " " + job["description"][:2500]).lower()
    parts = [f"{ROLE_RU.get(job['role'], 'Прочее')}: «{job['title'][:70]}»" + (f" в {job['company']}" if job["company"] else "")]
    yrs = [int(x) for x in re.findall(r"(\d+)\+?\s*(?:years|yrs)", body)]
    if any(w in t for w in ("senior", "staff", "principal", "lead ", "manager", "director")):
        parts.append("уровень senior/руководящий — тебе не подойдёт")
    elif yrs and max(yrs) >= 3:
        parts.append(f"просят опыт {max(yrs)}+ лет")
    elif any(w in t + body[:600] for w in ("junior", "entry", "no experience", "will train", "intern", "trainee")):
        parts.append("без опыта / junior")
    parts.append(f"оплата ≈ ${pay:,}/мес (оценка)".replace(",", " ") if pay else "оплата не указана")
    parts.append(_where(job["location"]))
    if re.search(r"part[- ]time", body):
        parts.append("неполный день")
    elif re.search(r"full[- ]time", body):
        parts.append("полный день")
    if re.search(r"contract|freelance", body[:800]):
        parts.append("контракт")
    sk = [v for k, v in SKILLS.items() if k in body][:6]
    if sk:
        parts.append("нужно: " + ", ".join(sk))
    return ". ".join(parts) + "."
