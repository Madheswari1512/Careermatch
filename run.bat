@echo off
echo Starting CareerMatch Application...
echo.

echo Activating virtual environment...
call venv\Scripts\activate

echo.
echo Starting FastAPI server...
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

pause
