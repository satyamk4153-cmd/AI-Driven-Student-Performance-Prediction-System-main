#!/usr/bin/env bash
set -e

echo "========================================================"
echo "Starting EduPredict Backend API Server"
echo "========================================================"

cd "$(dirname "$0")/.."

if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
elif [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
fi

export PYTHONPATH="${PYTHONPATH}:$(pwd)/backend:$(pwd)"
echo "Starting Uvicorn on http://127.0.0.1:8000"
python -m uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000 --reload
