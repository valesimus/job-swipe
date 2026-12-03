# Проверка, что вакансия ещё открыта (идея перепроверки цен mp_recheck из проекта аренды).
# Берёт подходящие вакансии (балл >= min_score), раз в 3 дня открывает страницу: 404/410 или «позиция закрыта» -> alive=0
# и приложение её не показывает. Facebook-посты не трогаем (нужен вход). Пауза между запросами, не больше max_n за запуск.
import re
import time
import urllib.error
import urllib.request

from core.http import UA

CLOSED = re.compile(r"no longer (available|accepting)|position (has been|is) (filled|closed)|job (is )?(closed|expired)|"
                    r"this (job|position|listing) (has )?(expired|been (removed|closed|filled))|vacancy (is )?closed", re.I)


def is_alive(url):
    """True/False, None — не удалось проверить (сеть, блок): оставляем как есть."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=15) as r:
            body = r.read(60000).decode("utf-8", errors="replace")
        return not CLOSED.search(body)
    except urllib.error.HTTPError as e:
        return False if e.code in (404, 410) else None
    except Exception:
        return None


def run(con, min_score=30, max_n=60, every_days=3):
    rows = con.execute(
        "SELECT id,url FROM jobs WHERE score>=? AND alive!=0 AND source!='facebook' "
        "AND (checked='' OR checked < date('now', ?)) ORDER BY score DESC LIMIT ?",
        (min_score, f"-{every_days} day", max_n)).fetchall()
    dead = 0
    for r in rows:
        a = is_alive(r["url"])
        if a is not None:
            con.execute("UPDATE jobs SET alive=?, checked=date('now') WHERE id=?", (1 if a else 0, r["id"]))
            dead += 0 if a else 1
        time.sleep(0.4)
    con.commit()
    return len(rows), dead
