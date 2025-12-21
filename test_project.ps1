# Test MathForces Core Functionality
# Run this script to verify the application is working correctly

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "MathForces - Automated Test Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$ErrorCount = 0

# Test 1: Check Python version
Write-Host "[TEST 1] Checking Python version..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    if ($pythonVersion -match "Python 3\.1[0-9]") {
        Write-Host "  [PASS] $pythonVersion" -ForegroundColor Green
    } else {
        Write-Host "  [WARN] Requires Python 3.10+ (found: $pythonVersion)" -ForegroundColor Red
        $ErrorCount++
    }
} catch {
    Write-Host "  [FAIL] Python not found" -ForegroundColor Red
    $ErrorCount++
}

# Test 2: Check dependencies
Write-Host "`n[TEST 2] Checking dependencies..." -ForegroundColor Yellow
$required = @("django", "requests", "huggingface_hub", "Pillow")
foreach ($pkg in $required) {
    try {
        $result = pip show $pkg 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "  [PASS] $pkg installed" -ForegroundColor Green
        } else {
            Write-Host "  [FAIL] $pkg not installed" -ForegroundColor Red
            $ErrorCount++
        }
    } catch {
        Write-Host "  [FAIL] $pkg check failed" -ForegroundColor Red
        $ErrorCount++
    }
}

# Test 3: Check database
Write-Host "`n[TEST 3] Checking database..." -ForegroundColor Yellow
if (Test-Path "db.sqlite3") {
    Write-Host "  [PASS] Database file exists" -ForegroundColor Green
} else {
    Write-Host "  [WARN] Database not found. Run: python manage.py migrate" -ForegroundColor Yellow
}

# Test 4: Run Django checks
Write-Host "`n[TEST 4] Running Django system checks..." -ForegroundColor Yellow
try {
    $checkResult = python manage.py check 2>&1
    if ($checkResult -match "no issues") {
        Write-Host "  [PASS] Django checks passed" -ForegroundColor Green
    } else {
        Write-Host "  [WARN] Django checks have warnings" -ForegroundColor Yellow
        Write-Host $checkResult
    }
} catch {
    Write-Host "  [FAIL] Django checks failed" -ForegroundColor Red
    $ErrorCount++
}

# Test 5: Check migrations
Write-Host "`n[TEST 5] Checking migrations..." -ForegroundColor Yellow
try {
    $migrationStatus = python manage.py showmigrations 2>&1
    if ($migrationStatus -match "\[X\]") {
        Write-Host "  [PASS] Migrations applied" -ForegroundColor Green
    } else {
        Write-Host "  [WARN] Some migrations not applied" -ForegroundColor Yellow
    }
} catch {
    Write-Host "  [FAIL] Migration check failed" -ForegroundColor Red
    $ErrorCount++
}

# Test 6: Check static files
Write-Host "`n[TEST 6] Checking static files..." -ForegroundColor Yellow
if (Test-Path "static") {
    $cssCount = (Get-ChildItem -Path "static" -Recurse -Filter "*.css").Count
    $jsCount = (Get-ChildItem -Path "static" -Recurse -Filter "*.js").Count
    Write-Host "  [PASS] Found $cssCount CSS and $jsCount JS files" -ForegroundColor Green
} else {
    Write-Host "  [FAIL] Static directory not found" -ForegroundColor Red
    $ErrorCount++
}

# Test 7: Check templates
Write-Host "`n[TEST 7] Checking templates..." -ForegroundColor Yellow
if (Test-Path "templates") {
    $htmlCount = (Get-ChildItem -Path "templates" -Recurse -Filter "*.html").Count
    Write-Host "  [PASS] Found $htmlCount HTML templates" -ForegroundColor Green
} else {
    Write-Host "  [FAIL] Templates directory not found" -ForegroundColor Red
    $ErrorCount++
}

# Test 8: Check environment variables
Write-Host "`n[TEST 8] Checking environment variables..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host "  [PASS] .env file exists" -ForegroundColor Green
    
    $envContent = Get-Content ".env" -Raw
    if ($envContent -match "HUGGINGFACE_API_KEY") {
        Write-Host "  [PASS] HuggingFace API key configured" -ForegroundColor Green
    } else {
        Write-Host "  [WARN] HuggingFace API key not set" -ForegroundColor Yellow
    }
} else {
    Write-Host "  [WARN] .env file not found. Copy from .env.example" -ForegroundColor Yellow
}

# Test 9: Test AI grading service import
Write-Host "`n[TEST 9] Testing AI service import..." -ForegroundColor Yellow
try {
    python -c "from core.huggingface_service import get_huggingface_service; print('OK')" 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  [PASS] AI grading service imports correctly" -ForegroundColor Green
    } else {
        Write-Host "  [FAIL] AI grading service import failed" -ForegroundColor Red
        $ErrorCount++
    }
} catch {
    Write-Host "  [FAIL] AI service test failed" -ForegroundColor Red
    $ErrorCount++
}

# Test 10: Check Docker files
Write-Host "`n[TEST 10] Checking Docker configuration..." -ForegroundColor Yellow
if (Test-Path "Dockerfile") {
    Write-Host "  [PASS] Dockerfile exists" -ForegroundColor Green
} else {
    Write-Host "  [WARN] Dockerfile not found" -ForegroundColor Yellow
}

if (Test-Path "docker-compose.yml") {
    Write-Host "  [PASS] docker-compose.yml exists" -ForegroundColor Green
} else {
    Write-Host "  [WARN] docker-compose.yml not found" -ForegroundColor Yellow
}

# Summary
Write-Host "`n========================================" -ForegroundColor Cyan
if ($ErrorCount -eq 0) {
    Write-Host "All tests passed! ✓" -ForegroundColor Green
    Write-Host "`nReady to run:" -ForegroundColor Cyan
    Write-Host "  python manage.py runserver" -ForegroundColor White
} else {
    Write-Host "Tests completed with $ErrorCount error(s)" -ForegroundColor Red
    Write-Host "`nFix errors before running the server." -ForegroundColor Yellow
}
Write-Host "========================================" -ForegroundColor Cyan
