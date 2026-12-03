# SQLite-база вакансий. Статус хранится у вакансии: new / queued / skipped / saved / sent.
# Повторный сбор не затирает статус и заметки.
import json
import os
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(ROOT, "data", "jobs.db")
JSON_PATH = os.path.join(ROOT, "data", "jobs.json")

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
  id TEXT PRIMARY KEY, source TEXT, title TEXT, company TEXT, url TEXT,
  location TEXT, tags TEXT, description TEXT, posted TEXT, salary TEXT,
  role TEXT, score INTEGER, reasons TEXT,
  status TEXT DEFAULT 'new', note TEXT DEFAULT '', first_seen TEXT DEFAULT CURRENT_TIMESTAMP
)"""


def connect():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute(SCHEMA)
    have = {r[1] for r in con.execute("PRAGMA table_info(jobs)")}
    for col, typ in (("pay", "INTEGER DEFAULT 0"), ("market", "TEXT DEFAULT ''"), ("summary", "TEXT DEFAULT ''"),
                     ("alive", "INTEGER DEFAULT 1"), ("checked", "TEXT DEFAULT ''")):
        if col not in have:
            con.execute(f"ALTER TABLE jobs ADD COLUMN {col} {typ}")
    return con


def upsert(con, job):
    con.execute(
        """INSERT INTO jobs (id,source,title,company,url,location,tags,description,posted,salary,role,score,reasons,pay,market,summary)
           VALUES (:id,:source,:title,:company,:url,:location,:tags,:description,:posted,:salary,:role,:score,:reasons,:pay,:market,:summary)
           ON CONFLICT(id) DO UPDATE SET title=excluded.title, description=excluded.description,
             location=excluded.location, tags=excluded.tags, salary=excluded.salary, posted=excluded.posted,
             role=excluded.role, score=excluded.score, reasons=excluded.reasons,
             pay=excluded.pay, market=excluded.market, summary=excluded.summary""",
        job,
    )


JS_PATH = os.path.join(ROOT, "app", "static", "jobs.js")


def export_js(con, limit=800, min_score=10):
    """Данные для приложения без сервера: app/static/jobs.js (window.JOBS). Статусы тут не нужны - они в браузере."""
    import datetime
    rows = con.execute("SELECT id,source,title,company,url,location,salary,role,score,reasons,pay,market,summary,posted,description "
                       "FROM jobs WHERE score>=? AND alive!=0 ORDER BY score DESC LIMIT ?", (min_score, limit)).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["description"] = (d["description"] or "")[:700]
        out.append(d)
    with open(JS_PATH, "w", encoding="utf-8") as f:
        f.write("window.JOBS_AT=%s;\nwindow.JOBS=" % json.dumps(datetime.datetime.now().strftime("%d.%m.%Y %H:%M")))
        json.dump(out, f, ensure_ascii=False)
        f.write(";\n")
    return len(out)


def export_json(con):
    rows = con.execute("SELECT * FROM jobs ORDER BY score DESC").fetchall()
    out = [dict(r) for r in rows]
    for r in out:
        r["description"] = (r["description"] or "")[:1500]
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    return len(out)
