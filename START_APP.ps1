# Anker Solix Monitor - Startup Script
Write-Host "`n===================================" -ForegroundColor Cyan
Write-Host "   Starting Anker Solix Monitor" -ForegroundColor Cyan  
Write-Host "===================================`n" -ForegroundColor Cyan

$projectDir = Split-Path -Path $MyInvocation.MyCommand.Path -Parent

# Start Backend in new window
Write-Host "[1] Starting Backend Server in new window..." -ForegroundColor Yellow
$backendScript = @"
cd '$projectDir\backend'
Write-Host 'Anker Solix Backend Server' -ForegroundColor Green
Write-Host 'Starting on http://localhost:8001' -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
"@
Start-Process powershell -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", $backendScript

# Wait for backend to start
Write-Host "[2] Waiting for backend to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Start Frontend in new window
Write-Host "[3] Starting Frontend in new window..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", @"
cd '$projectDir\frontend'
Write-Host 'Anker Solix Frontend' -ForegroundColor Green
Write-Host 'Starting on http://localhost:3000' -ForegroundColor Yellow
`$env:Path = [System.Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [System.Environment]::GetEnvironmentVariable('Path','User')
npm start
"@

Write-Host "`n===================================" -ForegroundColor Green
Write-Host "   Both servers are starting!" -ForegroundColor Green
Write-Host "===================================`n" -ForegroundColor Green

Write-Host "Backend API: http://localhost:8001/docs" -ForegroundColor Yellow
Write-Host "Frontend App: http://localhost:3000" -ForegroundColor Yellow
Write-Host "`nThe frontend will open automatically in your browser." -ForegroundColor Gray
Write-Host "Check the separate console windows for any errors.`n" -ForegroundColor Gray