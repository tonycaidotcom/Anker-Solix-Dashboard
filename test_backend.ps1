# Test Backend API
Write-Host "`nTesting Anker Solix Monitor Backend..." -ForegroundColor Cyan

# Test 1: Check if backend is running
Write-Host "`n1. Testing backend availability..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8001/" -Method GET
    Write-Host "   ✓ Backend is running" -ForegroundColor Green
    $content = $response.Content | ConvertFrom-Json
    Write-Host "   Message: $($content.message)" -ForegroundColor Gray
} catch {
    Write-Host "   ✗ Backend is not accessible" -ForegroundColor Red
    Write-Host "   Error: $_" -ForegroundColor Red
    exit 1
}

# Test 2: Check API docs
Write-Host "`n2. Testing API documentation..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8001/docs" -Method GET
    Write-Host "   ✓ API docs are accessible" -ForegroundColor Green
} catch {
    Write-Host "   ✗ API docs not accessible" -ForegroundColor Red
}

# Test 3: Test registration endpoint
Write-Host "`n3. Testing registration endpoint..." -ForegroundColor Yellow
$testData = @{
    username = "test_user_$(Get-Random -Maximum 9999)"
    anker_email = "test@example.com"
    anker_password = "test_password"
    anker_country = "US"
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri "http://localhost:8001/api/auth/register" `
        -Method POST `
        -Body $testData `
        -ContentType "application/json" `
        -ErrorAction Stop
    
    Write-Host "   ✓ Registration endpoint responded" -ForegroundColor Green
} catch {
    $errorDetail = $_.ErrorDetails.Message | ConvertFrom-Json -ErrorAction SilentlyContinue
    if ($errorDetail) {
        Write-Host "   ✗ Registration failed with message:" -ForegroundColor Red
        Write-Host "     $($errorDetail.detail)" -ForegroundColor Yellow
    } else {
        Write-Host "   ✗ Registration endpoint error:" -ForegroundColor Red
        Write-Host "     $_" -ForegroundColor Red
    }
}

Write-Host "`nBackend URLs:" -ForegroundColor Cyan
Write-Host "- API Docs: http://localhost:8001/docs" -ForegroundColor Gray
Write-Host "- Frontend: http://localhost:3000" -ForegroundColor Gray
Write-Host "`nCheck the backend console for detailed logs." -ForegroundColor Yellow
