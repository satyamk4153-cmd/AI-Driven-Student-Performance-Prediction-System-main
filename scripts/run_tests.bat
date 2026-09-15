@echo off
echo ========================================================
echo Running EduPredict Test Suite
echo ========================================================

cd /d "%~dp0\.."

if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
)

set PYTHONPATH=%CD%\backend;%CD%
python -m pytest -v tests/
