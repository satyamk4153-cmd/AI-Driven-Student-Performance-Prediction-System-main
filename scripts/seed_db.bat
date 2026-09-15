@echo off
echo ========================================================
echo Seeding EduPredict Database
echo ========================================================

cd /d "%~dp0\.."

if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
)

set DEMO_MODE=true
set PYTHONPATH=%CD%\backend;%CD%
python database/seed/seed_data.py

echo Database seeded successfully.
