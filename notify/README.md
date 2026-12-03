# notify/
- telegram.py — новые вакансии с баллом >= min_score_notify в Telegram, по русской сводке. Выключено по умолчанию (config.json "telegram": false).
Ключ и chat_id: data/telegram.json; запасной путь — файл бота аренды в папке кв. Ключ не печатается и не копируется.
Зависит от: scoring/ (сводка уже в вакансии).
