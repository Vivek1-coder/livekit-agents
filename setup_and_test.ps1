# Quick Setup and Test Script for Filler Detection
# Run this once to set everything up and run tests

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Filler Detection - Quick Setup" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check if we're in the right directory
if (-not (Test-Path "livekit-agents")) {
    Write-Host "ERROR: Must run from livekit-agents repo root!" -ForegroundColor Red
    Write-Host "Current directory: $PWD" -ForegroundColor Yellow
    exit 1
}

Write-Host "[1/5] Activating virtual environment..." -ForegroundColor Yellow
& ".\.venv\Scripts\Activate.ps1"

Write-Host "[2/5] Ensuring pip is installed..." -ForegroundColor Yellow
python -m ensurepip --upgrade 2>&1 | Out-Null

Write-Host "[3/5] Installing livekit-agents package..." -ForegroundColor Yellow
python -m pip install -e livekit-agents -q

Write-Host "[4/5] Verifying installation..." -ForegroundColor Yellow
$test = python -c "from livekit.agents.interrupt_handler import InterruptHandler; print('OK')" 2>&1
if ($test -match "OK") {
    Write-Host "  [OK] Installation successful!" -ForegroundColor Green
} else {
    Write-Host "  [ERROR] Installation failed!" -ForegroundColor Red
    Write-Host $test -ForegroundColor Red
    exit 1
}

Write-Host "[5/5] Running tests..." -ForegroundColor Yellow
Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "Test 1: Standalone Unit Tests" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
python tests/test_interrupt_standalone.py

Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "Test 2: Multi-Language Tests" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
python tests/test_multi_lang_interrupt.py

Write-Host ""
Write-Host "================================" -ForegroundColor Green
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "  - Interactive test: python tests/test_filler_console.py" -ForegroundColor White
Write-Host "  - Live agent test: python tests/test_agent_live.py dev (requires API keys)" -ForegroundColor White
Write-Host "  - Read docs: FILLER_DETECTION_GUIDE.md" -ForegroundColor White
Write-Host ""
