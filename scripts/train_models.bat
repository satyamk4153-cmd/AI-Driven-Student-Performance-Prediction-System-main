@echo off
echo ========================================================
echo Training and Evaluating EduPredict ML Models
echo ========================================================

cd /d "%~dp0\.."

if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
)

set PYTHONPATH=%CD%\backend;%CD%

echo 1. Generating synthetic dataset...
python ml/data/generate_dataset.py

echo 2. Training and selecting champion Regression model...
python ml/training/train_regression.py

echo 3. Training and selecting champion Classification model...
python ml/training/train_classification.py

echo ML training complete. Artifacts saved in ml/artifacts/
