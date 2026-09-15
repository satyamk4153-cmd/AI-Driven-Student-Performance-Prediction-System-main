#!/usr/bin/env bash
set -e

echo "========================================================"
echo "Training and Evaluating EduPredict ML Models"
echo "========================================================"

cd "$(dirname "$0")/.."

if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
elif [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
fi

export PYTHONPATH="${PYTHONPATH}:$(pwd)/backend:$(pwd)"

echo "1. Generating synthetic dataset..."
python ml/data/generate_dataset.py

echo "2. Training and selecting champion Regression model..."
python ml/training/train_regression.py

echo "3. Training and selecting champion Classification model..."
python ml/training/train_classification.py

echo "ML training complete. Artifacts saved in ml/artifacts/"
