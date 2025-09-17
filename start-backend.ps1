# PowerShell script to start the Anker Solix Monitor backend

Write-Host "Starting Anker Solix Monitor Backend..." -ForegroundColor Green

# Navigate to backend directory
Set-Location -Path "$PSScriptRoot\backend"

# Activate virtual environment
& ".\venv\Scripts\Activate.ps1"

# Start the FastAPI server
Write-Host "Starting FastAPI server on http://localhost:8001" -ForegroundColor Yellow
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
