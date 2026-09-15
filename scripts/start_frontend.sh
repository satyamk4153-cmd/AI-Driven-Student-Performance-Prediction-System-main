#!/usr/bin/env bash
set -e

echo "========================================================"
echo "Starting EduPredict Next.js Frontend"
echo "========================================================"

cd "$(dirname "$0")/../frontend"

echo "Starting Next.js development server on http://localhost:3000"
npm run dev
