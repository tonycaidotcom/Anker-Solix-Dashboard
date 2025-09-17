@echo off
echo ========================================
echo     Anker Solix Monitor Launcher
echo ========================================
echo.

echo [1] Starting Backend Server...
cd backend
start cmd /k "venv\Scripts\activate.bat && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001"

echo [2] Waiting for backend to start...
timeout /t 5 /nobreak > nul

echo [3] Testing backend connection...
curl -s http://localhost:8001/ > nul 2>&1
if %errorlevel% equ 0 (
    echo     Backend is running successfully!
) else (
    echo     Backend may still be starting up...
)

echo.
echo ========================================
echo     NEXT STEPS:
echo ========================================
echo.
echo 1. Install Node.js from https://nodejs.org/
echo    (Download and install the LTS version)
echo.
echo 2. After installing Node.js, run:
echo    cd frontend
echo    npm install
echo    npm start
echo.
echo 3. The app will open at http://localhost:3000
echo.
echo Backend API Docs: http://localhost:8001/docs
echo.
pause
