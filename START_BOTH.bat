@echo off
echo ========================================
echo    Starting Anker Solix Monitor
echo ========================================
echo.

REM Start Backend
echo [1] Starting Backend Server...
cd /d "%~dp0backend"
start "Anker Backend" cmd /k "venv\Scripts\activate.bat && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001"

REM Wait for backend to start
echo [2] Waiting for backend to initialize...
timeout /t 5 /nobreak > nul

REM Start Frontend
echo [3] Starting Frontend...
cd /d "%~dp0frontend"
start "Anker Frontend" cmd /k "npm start"

echo.
echo ========================================
echo    Both servers are starting!
echo ========================================
echo.
echo Backend will run at: http://localhost:8001
echo Frontend will open at: http://localhost:3000
echo.
echo Check the console windows for any errors.
echo.
pause
