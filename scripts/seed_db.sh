#!/usr/bin/env bash
set -e

echo "========================================================"
echo "Seeding EduPredict Database"
echo "========================================================"

cd "$(dirname "$0")/.."

if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
elif [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
fi

export DEMO_MODE=true
export PYTHONPATH="${PYTHONPATH}:$(pwd)/backend:$(pwd)"
python database/seed/seed_data.py

echo "Database seeded successfully."
