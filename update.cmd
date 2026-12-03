@echo off
rem Собирает свежие вакансии и обновляет данные приложения (app\static\jobs.js). Потом нажми «Перезагрузить» в приложении.
cd /d "%~dp0"
python run.py --top 0
pause
