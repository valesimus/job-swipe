# Новые подходящие вакансии — сообщением в Telegram (идея из проекта аренды кв/notify/telegram.py).
# Включается в config.json: "telegram": true. Ключ и chat_id: data/telegram.json ({"token": "...", "chat_id": "..."}),
# если нет — читается файл бота аренды ..\кв\data\telegram.json (тот же бот, ты сам решил его использовать; ключ нигде не печатается).
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CANDIDATES = [ROOT / "data" / "telegram.json", ROOT.parent / "кв" / "data" / "telegram.json"]


def _cfg():
    for p in CANDIDATES:
        try:
            c = json.loads(p.read_text(encoding="utf-8"))
            if c.get("token") and c.get("chat_id"):
                return c
        except Exception:
            continue
    return None


def send(text):
    c = _cfg()
    if not c:
        print("  [telegram] нет data/telegram.json — уведомления пропущены")
        return False
    data = urllib.parse.urlencode({"chat_id": c["chat_id"], "text": text[:4000], "disable_web_page_preview": "true"}).encode()
    try:
        urllib.request.urlopen(f"https://api.telegram.org/bot{c['token']}/sendMessage", data, timeout=15).read()
        return True
    except Exception as e:
        print("  [telegram] ошибка отправки")  # текст ошибки не печатаем: в нём может быть адрес с ключом
        return False


def jobs(new, limit=10):
    """new — вакансии, впервые увиденные в этом запуске (уже с баллом и русской сводкой)."""
    n = 0
    for j in sorted(new, key=lambda x: -x["score"])[:limit]:
        msg = f"💼 {j['score']} · {j['summary']}\n\n{j['url']}"
        if send(msg):
            n += 1
        time.sleep(0.5)
    return n
