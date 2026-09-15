@echo off
echo ========================================================
echo Starting EduPredict Next.js Frontend
echo ========================================================

cd /d "%~dp0\..\frontend"

echo Starting Next.js development server on http://localhost:3000
npm run dev
