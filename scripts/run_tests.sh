#!/usr/bin/env bash
set -e

echo "========================================================"
echo "Running EduPredict Test Suite"
echo "========================================================"

cd "$(dirname "$0")/.."

if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
elif [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
fi

export PYTHONPATH="${PYTHONPATH}:$(pwd)/backend:$(pwd)"
python -m pytest -v tests/
