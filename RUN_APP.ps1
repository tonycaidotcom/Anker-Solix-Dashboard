# Anker Solix Monitor - Easy Start Script
Write-Host "`n===================================" -ForegroundColor Cyan
Write-Host "   Anker Solix Monitor Launcher" -ForegroundColor Cyan
Write-Host "===================================`n" -ForegroundColor Cyan

# Get the script directory
$scriptDir = Split-Path -Path $MyInvocation.MyCommand.Definition -Parent

# Start Backend
Write-Host "[1] Starting Backend Server..." -ForegroundColor Yellow
$backendPath = Join-Path $scriptDir "backend"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$backendPath'; .\venv\Scripts\Activate.ps1; python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001"

# Wait for backend to start
Write-Host "[2] Waiting for backend to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Check if backend is running
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8001/" -Method GET -ErrorAction Stop
    Write-Host "[✓] Backend is running successfully!" -ForegroundColor Green
    Write-Host "    API Docs: http://localhost:8001/docs" -ForegroundColor Gray
} catch {
    Write-Host "[!] Backend may still be starting up..." -ForegroundColor Yellow
}

# Start Frontend
Write-Host "`n[3] Starting Frontend..." -ForegroundColor Yellow
$frontendPath = Join-Path $scriptDir "frontend"

# Check if node_modules exists
if (-not (Test-Path (Join-Path $frontendPath "node_modules"))) {
    Write-Host "[!] Installing frontend dependencies first..." -ForegroundColor Yellow
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$frontendPath'; npm install; npm start"
} else {
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$frontendPath'; npm start"
}

Write-Host "`n===================================" -ForegroundColor Cyan
Write-Host "   Both servers are starting!" -ForegroundColor Green
Write-Host "===================================`n" -ForegroundColor Cyan

Write-Host "Frontend will open at: http://localhost:3000" -ForegroundColor Yellow
Write-Host "Backend API docs at: http://localhost:8001/docs" -ForegroundColor Yellow
Write-Host "`nPress any key to close this window..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
