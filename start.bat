@echo off
chcp 65001 >nul
title Linux Training Platform

echo ========================================
echo   Linux Security Training Platform
echo ========================================
echo.

cd /d "%~dp0backend"
echo [1/2] Starting backend...
start "backend" cmd /c "title backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

cd /d "%~dp0frontend"
echo [2/2] Starting frontend...
start "frontend" cmd /c "title frontend && npx next dev --port 3000"

echo.
echo Services started!
echo   Frontend: http://localhost:3000
echo   Backend:  http://localhost:8000
echo.
echo Press any key to stop all services...
pause >nul

echo.
echo Stopping services...
taskkill /f /im uvicorn.exe >nul 2>nul
taskkill /f /im node.exe >nul 2>nul
echo [OK] All services stopped.
timeout /t 2 >nul