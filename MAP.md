# MAP — карта кода (бот поиска работы)

| Папка / файл | Что делает |
|---|---|
| `run.py` | Проход: сбор -> оценка -> база -> проверка «открыта» -> Telegram -> данные приложения. `--loop [МИН]`, журнал `data/run.log` |
| `config.json` | Источники вкл/выкл, пороги, цикл, Telegram, свежесть |
| `loop.cmd` / `update.cmd` / `start.cmd` / `fb.cmd` | Цикл / один проход / приложение / Facebook (США) |
| `core/` | http, база SQLite, модель вакансии, config |
| `sources/` | Одна площадка = один файл (remoteok, remotive, wwr, jobicy, himalayas); `facebook_jobs.py` — отдельно через `run_fb.py` |
| `scoring/` | profile.json (роли), score, pay (USD/мес), summary (по-русски), fresh (дата), enrich (всё вместе), selftest |
| `check/` | alive.py — вакансия ещё открыта |
| `notify/` | telegram.py — новые вакансии с высоким баллом |
| `app/` | Свайп-приложение без сервера (static/) |
| `portfolio/`, `cv/`, `research/` | Материалы для откликов и ресерч |
| `data/` | jobs.db, jobs.json, run.log, fb_query_score.json (создаются сами) |

Перенесено из бота аренды (кв): цикл `--loop` и журнал, Telegram-уведомления, свежесть (max_age_days), самотест (как price.py), перепроверка «ещё актуально» (как mp_recheck), config.json, склейка повторов, учёт результативности запросов Facebook, правило «вход делает человек».
Не перенесено намеренно: массовые посты и вступления в группы, база контактов, антидетект-флаги браузера.
Самотест: `python -m scoring.selftest`.
