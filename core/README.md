# core/
Общие части сборщика.
- http.py — GET с повтором и таймаутом.
- db.py — SQLite data/jobs.db, upsert без потери статуса, экспорт data/jobs.json.
- model.py — make_job(): единая форма вакансии, чистка HTML.
Зависит от: ничего (stdlib).
