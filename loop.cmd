@echo off
chcp 65001 >nul
rem Бот в цикле: сбор вакансий каждые N минут (config.json "loop_minutes"), журнал data\run.log. Остановка: Ctrl+C или закрыть окно.
cd /d "%~dp0"
python run.py --loop
pause
