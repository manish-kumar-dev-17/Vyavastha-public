@echo off
title VYAVASHTA Public Link Runner
echo ============================================================
echo   Starting VYAVASHTA (Vyavashta AI) with PUBLIC HTTPS Link
echo ============================================================
echo.
cd /d "%~dp0"
echo [1/2] Starting Django Server on http://0.0.0.0:8000 ...
start "VYAVASHTA Django Server" cmd /k "call venv\Scripts\activate.bat && python backend\manage.py runserver 0.0.0.0:8000"
timeout /t 3 /nobreak >nul
echo.
echo [2/2] Creating Public HTTPS Tunnel (look for the https://... URL below)...
echo Press Ctrl+C in this window to close the public link when finished.
echo.
ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=30 -R 80:127.0.0.1:8000 nokey@localhost.run
pause
