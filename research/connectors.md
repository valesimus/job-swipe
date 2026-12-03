# Коннекторы для новых источников (GitHub и проверка живыми запросами, 2026-11-27)

Проверка: запрос с вежливым User-Agent, код ответа. «Не подключено» = готов к добавлению, нужен файл в `sources/`.

## Работают без ключа (проверено)
| Источник | Адрес | Что даёт | Оценка пользы |
|---|---|---|---|
| Greenhouse | boards-api.greenhouse.io/v1/boards/<компания>/jobs | вакансии компании (454 КБ у Anthropic) | средняя: нужны slug компаний, много senior, зарплаты нет |
| Lever | api.lever.co/v0/postings/<компания>?mode=json | вакансии компании | средняя, то же |
| Ashby | api.ashbyhq.com/posting-api/job-board/<компания> | вакансии (14 МБ у OpenAI) | средняя, то же |
| HN «Who is hiring» | hn.algolia.com/api/v1/search?tags=story,author_whoishiring + комментарии | стартапы, часть remote | средняя |
| Arbeitnow | arbeitnow.com/api/job-board-api | вакансии Европы | низкая для США |
| Remotive RSS | remotive.com/remote-jobs/feed | всё, без лимитов API | дублирует API |
| Jobicy RSS | jobicy.com/feed/job_feed | всё | дублирует API |
| NoDesk RSS | nodesk.co/remote-jobs/index.xml | мало записей (12 КБ) | низкая |
| WWR общий RSS | weworkremotely.com/remote-jobs.rss | все категории разом | уже есть по категориям |

## Не работают / закрыты
- Reddit r/forhire JSON: 403 без входа. Нужен официальный API (регистрация приложения) — решение за пользователем.
- Working Nomads RSS: 403. RemoteOK RSS: 410 (есть JSON API — уже подключён).

## Нужен ключ (бесплатная регистрация, делает сам пользователь)
Adzuna, The Muse, Jooble, Findwork, JSearch (RapidAPI): в поиске по GitHub примеров не найдено, сверять с документацией самих сервисов.

## Готовые проекты на GitHub (идеи и списки)
- georgemandis/remote-working-list — 90+ сайтов с RSS, лицензия MIT, есть OPML: источник списка лент.
- emredurukn/awesome-job-boards, tramcar/awesome-job-boards, lukasz-madon/awesome-remote-job — каталоги площадок.
- remotive-com/remote-jobs-api, Himalayas-App/remote-jobs-api — описание API (оба уже подключены).
- plibither8/jobber — сбор Greenhouse/Lever/Ashby (не проверено, сколько живо).
- simonberens/hn-jobs — разбор «Who is hiring» через Algolia (идея).
- mmazzarolo/remotebear, gigbot — агрегаторы-образцы по архитектуре.
- Apify-«акторы» (платные) делают то же, что бесплатные эндпоинты выше.

## Предложение (по пользе для цели «без знаний + высокая оплата + США»)
1. ATS-коннектор Greenhouse/Lever/Ashby по списку компаний в config.json (AI-компании, где бывают роли разметки/оценки и ассистенты).
2. HN «Who is hiring» (раз в месяц, фильтр remote).
3. Общий RSS-коннектор: список лент в config.json, по образцу remote-working-list.
Reddit — только через официальный API и с согласия пользователя.
