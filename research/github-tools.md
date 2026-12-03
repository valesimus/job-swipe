# Что есть на GitHub (поиск 2026-11-12)

| Проект | Что делает | Берём? |
|---|---|---|
| JobSpy (python-jobspy, MIT) | скрейпит LinkedIn, Indeed, Glassdoor, ZipRecruiter в таблицу | Нет по умолчанию: нарушает правила сайтов, LinkedIn режет лимитами, нужны прокси. Можно подключить позже как отдельный источник по слову человека |
| ApplyPilot (AGPL-3.0) | поиск, подгонка резюме LLM, автозаполнение форм браузером, пауза на логин/CAPTCHA | Идея: пауза на человека. Код не берём (AGPL) |
| findajob | LinkedIn/Indeed/Greenhouse/Gmail + фильтр LLM + резюме и письма + веб-интерфейс | Идея: LLM-фильтр и письма |
| applymatic | поиск + подгонка резюме Claude + заполнение форм, трекер в JSON | Идея трекера |
| JobOps | PDF-резюме, трекер, статусы из Gmail | Идея: статусы по почте |
| Job Sentinel (MIT) | локально, Kanban, подгонка | Идея Kanban |
| AIHawk (Jobs_Applier_AI_Agent) | массовая автоотправка откликов | Нет: массовая автоотправка ведёт к бану аккаунтов |

Swipe-интерфейса в связке с поиском и письмами готового нет — делаем сами (шаг 5).

Выводы для нашего бота:
1. Источники берём только открытые: API и RSS (RemoteOK, Remotive, WWR, Jobicy, Himalayas).
2. Отправка — по кнопке человека (полуавтомат), как и решено.
3. LLM-оценка и письма под вакансию — следующий слой поверх scoring/.

Источники: github.com/ibarrajo/ApplyPilot, shwechau/applymatic, brockamer/findajob, nncme/job-ops; pypi.org/project/python-jobspy; pypi.org/project/job-sentinel.
