# Test Authentication Endpoints
Write-Host "Testing Authentication Endpoints..." -ForegroundColor Green

# Test Health
Write-Host "Testing Health Endpoint..." -ForegroundColor Yellow
try {
    $healthResponse = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing
    Write-Host "Health Status: $($healthResponse.StatusCode)" -ForegroundColor Green
} catch {
    Write-Host "Health check failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# Test Registration
Write-Host "Testing User Registration..." -ForegroundColor Yellow
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$testEmail = "test_$timestamp@example.com"

$registrationData = @{
    email = $testEmail
    password = "TestPassword123!"
    full_name = "Test User Docker"
    phone = "+6281234567890"
    company = "Test Company Docker"
    business_type = "restaurant"
} | ConvertTo-Json

$headers = @{
    "Content-Type" = "application/json"
}

try {
    $regResponse = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/auth/register" -Method POST -Body $registrationData -Headers $headers -UseBasicParsing
    Write-Host "Registration Status: $($regResponse.StatusCode)" -ForegroundColor Green
    
    $regData = $regResponse.Content | ConvertFrom-Json
    Write-Host "User ID: $($regData.id)" -ForegroundColor Cyan
    Write-Host "Email: $($regData.email)" -ForegroundColor Cyan
} catch {
    Write-Host "Registration failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# Test Login
Write-Host "Testing User Login..." -ForegroundColor Yellow
$loginData = @{
    email = $testEmail
    password = "TestPassword123!"
} | ConvertTo-Json

try {
    $loginResponse = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/auth/login" -Method POST -Body $loginData -Headers $headers -UseBasicParsing
    Write-Host "Login Status: $($loginResponse.StatusCode)" -ForegroundColor Green
    
    $loginResult = $loginResponse.Content | ConvertFrom-Json
    $accessToken = $loginResult.access_token
    Write-Host "Access Token received" -ForegroundColor Cyan
} catch {
    Write-Host "Login failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

Write-Host "All authentication tests passed!" -ForegroundColor Green
Write-Host "Test user created: $testEmail" -ForegroundColor Green
Write-Host "Frontend available at: http://localhost:3000" -ForegroundColor Yellow