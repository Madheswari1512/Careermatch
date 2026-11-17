@echo off
echo Starting CareerMatch Full Stack Application
echo ==========================================
echo.

echo Starting Backend Server...
start "CareerMatch Backend" cmd /k "venv\Scripts\activate && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

timeout /t 3 /nobreak >nul

echo Starting Frontend Server...
start "CareerMatch Frontend" cmd /k "venv\Scripts\activate && python serve_frontend.py"

timeout /t 2 /nobreak >nul

echo.
echo ==========================================
echo Both servers are starting...
echo.
echo Backend API: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo Frontend: http://localhost:3000/templates/index.html
echo.
echo Press any key to stop all servers...
pause >nul

taskkill /FI "WindowTitle eq CareerMatch Backend*" /T /F
taskkill /FI "WindowTitle eq CareerMatch Frontend*" /T /F
