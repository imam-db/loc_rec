@echo off
echo Testing Location Intelligence Monitoring System
echo =============================================

cd /d "%~dp0\..\backend"

echo.
echo Current directory: %CD%
echo.

echo Running simple monitoring tests (no server required)...
python test_monitoring_simple.py

echo.
echo =============================================
echo.
echo To run full monitoring tests (requires running server):
echo 1. Start the backend server in another terminal:
echo    cd backend
echo    uvicorn app.main:app --reload
echo.
echo 2. Then run the full test:
echo    python test_monitoring_system.py
echo.

pause