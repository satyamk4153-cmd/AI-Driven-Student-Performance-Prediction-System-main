@echo off
echo ========================================================
echo Starting EduPredict Backend API Server
echo ========================================================

cd /d "%~dp0\.."

if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
) else (
    echo [WARNING] Virtual environment .venv not found. Using system python.
)

set PYTHONPATH=%CD%\backend;%CD%
echo Starting Uvicorn on http://127.0.0.1:8000
python -m uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000 --reload
