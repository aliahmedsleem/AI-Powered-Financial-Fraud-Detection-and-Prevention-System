@echo off
setlocal
cd /d "%~dp0"
if not exist "backend\.venv\Scripts\python.exe" (echo Backend virtual environment missing.& pause & exit /b 1)
if not exist "backend\.env" (echo backend\.env missing.& pause & exit /b 1)
if not exist "frontend\node_modules\.bin\vite.cmd" (echo Run npm install in frontend first.& pause & exit /b 1)
start "FraudGuard Backend" /D "%~dp0backend" cmd /k ".venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000 --env-file .env"
start "FraudGuard Frontend" /D "%~dp0frontend" cmd /k "npm run dev -- --open"
