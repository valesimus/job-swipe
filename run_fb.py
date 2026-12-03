# Facebook-поиск вакансий (США) отдельной командой: python run_fb.py
# Открывает Chrome, ты входишь в Facebook сам, скрипт читает выдачу 6 запросов и кладёт объявления в базу.
# После него: обнови страницу приложения. Не запускай одновременно с ботом аренды из папки кв (общего профиля нет, но два окна нагружают аккаунт).
import sys

from core import db
from scoring.enrich import enrich
from sources import facebook_jobs


def main():
    jobs = facebook_jobs.fetch()
    con = db.connect()
    for j in jobs:
        enrich(j)
        j["market"] = "us"  # запросы американские; точнее, чем угадывание по тексту поста
        db.upsert(con, j)
    con.commit()
    db.export_json(con)
    db.export_js(con)
    print(f"Facebook: добавлено {len(jobs)} объявлений. Обнови страницу приложения.")


if __name__ == "__main__":
    sys.exit(main())
