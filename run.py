# Запуск сборщика: собрать -> оценить -> сохранить -> проверить «ещё открыта» -> уведомить -> обновить данные приложения.
# python run.py [--top 20] [--min 30] [--loop [МИНУТ]]   (--loop без числа берёт loop_minutes из config.json)
# Журнал каждого прохода: data/run.log. Настройки: config.json.
import argparse
import datetime
import importlib
import os
import re
import sys
import time

from core import config, db
from scoring.enrich import enrich

ALL_SOURCES = ["remoteok", "remotive", "wwr", "jobicy", "himalayas", "ats", "hn", "rss"]
LOG = os.path.join(db.ROOT, "data", "run.log")
_NOISE = {"remote", "worldwide", "us", "usa", "based", "contract", "freelance", "part", "time", "full", "the", "a", "and"}


def log(msg):
    line = f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} {msg}"
    print(line)
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def norm_key(job):
    """Ключ повтора: название без шума и скобок + компания (одна вакансия на разных площадках и в разных лентах)."""
    t = re.sub(r"\(.*?\)", " ", job["title"].lower())
    words = [w for w in re.sub(r"[^a-z0-9]+", " ", t).split() if w not in _NOISE]
    return (" ".join(words), re.sub(r"[^a-z0-9]+", "", job["company"].lower()))


def collect(cfg):
    con = db.connect()
    seen, new, total = set(), [], 0
    for name in ALL_SOURCES:
        if not cfg["sources"].get(name, True):
            continue
        try:
            jobs = importlib.import_module(f"sources.{name}").fetch()
        except Exception as e:
            log(f"[{name}] ОШИБКА: {str(e)[:120]}")
            continue
        added = 0
        for j in jobs:
            k = norm_key(j)
            if k in seen:
                continue
            seen.add(k)
            enrich(j)
            fresh = con.execute("SELECT 1 FROM jobs WHERE id=?", (j["id"],)).fetchone() is None
            db.upsert(con, j)
            if fresh:
                new.append(j)
                added += 1
        con.commit()
        total += len(jobs)
        log(f"[{name}] вакансий {len(jobs)}, новых {added}")
    return con, new, total


def one_pass(cfg, top, min_score):
    con, new, total = collect(cfg)
    if cfg["alive_check"]:
        n, dead = __import__("check.alive", fromlist=["run"]).run(con, cfg["min_score_show"])
        log(f"[alive] проверено {n}, закрытых {dead}")
    n = db.export_json(con)
    shown = db.export_js(con)
    log(f"собрано {total}, новых {len(new)}, в базе {n}, в приложении {shown}")
    if cfg["telegram"]:
        good = [j for j in new if j["score"] >= cfg["min_score_notify"]]
        if good:
            from notify import telegram
            log(f"[telegram] отправлено {telegram.jobs(good, cfg['max_notify_per_run'])} из {len(good)}")
    for r in con.execute("SELECT score, role, title, company, url FROM jobs WHERE score>=? AND alive!=0 AND status='new' "
                         "ORDER BY score DESC LIMIT ?", (min_score, top)):
        print(f"{r['score']:3d} {r['role']:5s} {r['title'][:55]:55s} | {r['company'][:22]}\n      {r['url']}")


def main():
    cfg = config.load()
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=20)
    ap.add_argument("--min", type=int, default=cfg["min_score_show"])
    ap.add_argument("--loop", nargs="?", const=-1, type=int, help="повторять каждые N минут (без числа — из config.json)")
    a = ap.parse_args()
    if a.loop is None:
        one_pass(cfg, a.top, a.min)
        return
    minutes = cfg["loop_minutes"] if a.loop == -1 else a.loop
    log(f"цикл: каждые {minutes} мин, остановка — Ctrl+C")
    try:
        while True:
            one_pass(config.load(), a.top, a.min)
            time.sleep(minutes * 60)
    except KeyboardInterrupt:
        log("остановлено")


if __name__ == "__main__":
    main()
