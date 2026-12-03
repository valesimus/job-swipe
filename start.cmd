@echo off
chcp 65001 >nul
rem Запуск приложения с панелью бота: помощник (app\server.py) в свёрнутом окне + окно приложения.
rem Если помощник не поднялся, лента всё равно откроется как файл (без вкладки «Бот»).
cd /d "%~dp0"
start "Job Swipe helper" /min python app\server.py
timeout /t 2 /nobreak >nul
start "" msedge --app=http://127.0.0.1:8765 2>nul || start "" chrome --app=http://127.0.0.1:8765 2>nul || start http://127.0.0.1:8765
