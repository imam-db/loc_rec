# Test Authentication Endpoints
Write-Host "🧪 Testing Authentication Endpoints..." -ForegroundColor Green

# Test Health
Write-Host "`n🔍 Testing Health Endpoint..." -ForegroundColor Yellow
try {
    $healthResponse = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing
    Write-Host "✅ Health Status: $($healthResponse.StatusCode)" -ForegroundColor Green
} catch {
    Write-Host "❌ Health check failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# Test Registration
Write-Host "`n🔍 Testing User Registration..." -ForegroundColor Yellow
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
    Write-Host "✅ Registration Status: $($regResponse.StatusCode)" -ForegroundColor Green
    
    $regData = $regResponse.Content | ConvertFrom-Json
    Write-Host "   User ID: $($regData.id)" -ForegroundColor Cyan
    Write-Host "   Email: $($regData.email)" -ForegroundColor Cyan
    Write-Host "   Full Name: $($regData.full_name)" -ForegroundColor Cyan
} catch {
    Write-Host "❌ Registration failed: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $errorContent = $_.Exception.Response.GetResponseStream()
        $reader = New-Object System.IO.StreamReader($errorContent)
        $errorText = $reader.ReadToEnd()
        Write-Host "   Error details: $errorText" -ForegroundColor Red
    }
    exit 1
}

# Test Login
Write-Host "`n🔍 Testing User Login..." -ForegroundColor Yellow
$loginData = @{
    email = $testEmail
    password = "TestPassword123!"
} | ConvertTo-Json

try {
    $loginResponse = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/auth/login" -Method POST -Body $loginData -Headers $headers -UseBasicParsing
    Write-Host "✅ Login Status: $($loginResponse.StatusCode)" -ForegroundColor Green
    
    $loginData = $loginResponse.Content | ConvertFrom-Json
    $accessToken = $loginData.access_token
    Write-Host "   Access Token: $($accessToken.Substring(0, 50))..." -ForegroundColor Cyan
    Write-Host "   Token Type: $($loginData.token_type)" -ForegroundColor Cyan
    
    $userData = $loginData.user
    Write-Host "   User ID: $($userData.id)" -ForegroundColor Cyan
    Write-Host "   Email: $($userData.email)" -ForegroundColor Cyan
    Write-Host "   Subscription: $($userData.subscription_tier)" -ForegroundColor Cyan
} catch {
    Write-Host "❌ Login failed: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $errorContent = $_.Exception.Response.GetResponseStream()
        $reader = New-Object System.IO.StreamReader($errorContent)
        $errorText = $reader.ReadToEnd()
        Write-Host "   Error details: $errorText" -ForegroundColor Red
    }
    exit 1
}

# Test Protected Endpoint
Write-Host "`n🔍 Testing Protected Endpoint..." -ForegroundColor Yellow
$authHeaders = @{
    "Authorization" = "Bearer $accessToken"
    "Content-Type" = "application/json"
}

try {
    $meResponse = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/auth/me" -Headers $authHeaders -UseBasicParsing
    Write-Host "✅ Protected Endpoint Status: $($meResponse.StatusCode)" -ForegroundColor Green
    
    $meData = $meResponse.Content | ConvertFrom-Json
    Write-Host "   User ID: $($meData.id)" -ForegroundColor Cyan
    Write-Host "   Email: $($meData.email)" -ForegroundColor Cyan
    Write-Host "   Active: $($meData.is_active)" -ForegroundColor Cyan
    Write-Host "   Verified: $($meData.is_verified)" -ForegroundColor Cyan
} catch {
    Write-Host "❌ Protected endpoint failed: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $errorContent = $_.Exception.Response.GetResponseStream()
        $reader = New-Object System.IO.StreamReader($errorContent)
        $errorText = $reader.ReadToEnd()
        Write-Host "   Error details: $errorText" -ForegroundColor Red
    }
    exit 1
}

Write-Host "`n🎉 All authentication tests passed!" -ForegroundColor Green
Write-Host "`n✅ Test user created: $testEmail" -ForegroundColor Green
Write-Host "   Password: TestPassword123!" -ForegroundColor Green
Write-Host "`n📝 You can now test the frontend at: http://localhost:3000" -ForegroundColor Yellow