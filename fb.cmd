@echo off
rem Facebook-поиск вакансий (США): откроется Chrome, войди в Facebook сам (лучше запасным аккаунтом).
cd /d "%~dp0"
python run_fb.py
pause
