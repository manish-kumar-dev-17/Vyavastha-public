@echo off
title CampusFix Server Runner
echo ========================================================
echo Starting CampusFix: AI Campus Infrastructure Intelligence
echo ========================================================
echo.
cd /d "%~dp0"
call venv\Scripts\activate.bat
echo Virtual environment activated.
echo Starting Django development server at http://127.0.0.1:8000/ ...
echo.
python backend\manage.py runserver 127.0.0.1:8000
pause
