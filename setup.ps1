# Quick Start Script for Behavioral Analysis Service
# Run this script to set up and start the service

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Behavioral Analysis Microservice Setup" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Check Python version
Write-Host "[1/6] Checking Python version..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
Write-Host "      Found: $pythonVersion" -ForegroundColor Green

if ($pythonVersion -notmatch "3\.(8|9|10|11)") {
    Write-Host "      Warning: Python 3.8-3.11 recommended for TensorFlow compatibility" -ForegroundColor Red
}

# Check FFmpeg
Write-Host "`n[2/6] Checking FFmpeg installation..." -ForegroundColor Yellow
$ffmpegFound = $false
try {
    $ffmpegVersion = ffmpeg -version 2>&1 | Select-Object -First 1
    Write-Host "      Found: $ffmpegVersion" -ForegroundColor Green
    $ffmpegFound = $true
} catch {
    Write-Host "      Warning: FFmpeg not found in PATH" -ForegroundColor Yellow
    Write-Host "      Install with: choco install ffmpeg" -ForegroundColor Yellow
    Write-Host "      Or download from: https://ffmpeg.org/download.html" -ForegroundColor Yellow
}

# Create virtual environment
Write-Host "`n[3/6] Setting up virtual environment..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "      Virtual environment already exists" -ForegroundColor Green
} else {
    python -m venv venv
    Write-Host "      Virtual environment created" -ForegroundColor Green
}

# Activate virtual environment
Write-Host "`n[4/6] Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1
Write-Host "      Virtual environment activated" -ForegroundColor Green

# Upgrade pip
Write-Host "`n[5/6] Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip --quiet
Write-Host "      pip upgraded" -ForegroundColor Green

# Install dependencies
Write-Host "`n[6/6] Installing dependencies..." -ForegroundColor Yellow
Write-Host "      This may take 5-10 minutes (TensorFlow is large)..." -ForegroundColor Cyan

pip install -r requirements.txt --quiet

if ($LASTEXITCODE -eq 0) {
    Write-Host "      All dependencies installed successfully!" -ForegroundColor Green
} else {
    Write-Host "      Error installing dependencies" -ForegroundColor Red
    exit 1
}

# Create temp directory
if (-not (Test-Path "temp")) {
    New-Item -ItemType Directory -Path "temp" | Out-Null
    Write-Host "`nCreated temp directory" -ForegroundColor Green
}

# Setup complete
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Cyan

Write-Host "To start the service, run:" -ForegroundColor Yellow
Write-Host "  python app.py`n" -ForegroundColor White

Write-Host "Then test with:" -ForegroundColor Yellow
Write-Host "  curl http://localhost:5000/health`n" -ForegroundColor White

Write-Host "For detailed documentation, see:" -ForegroundColor Yellow
Write-Host "  - README.md (Overview)" -ForegroundColor White
Write-Host "  - DEPLOYMENT.md (Deployment guide)" -ForegroundColor White
Write-Host "  - API_DOCUMENTATION.md (API reference)" -ForegroundColor White

if (-not $ffmpegFound) {
    Write-Host "`n⚠️  FFmpeg Warning:" -ForegroundColor Yellow
    Write-Host "FFmpeg is required for video/audio processing features." -ForegroundColor Yellow
    Write-Host "The service may not work properly without it." -ForegroundColor Yellow
    Write-Host "`nInstall FFmpeg and try again:" -ForegroundColor Yellow
    Write-Host "  choco install ffmpeg" -ForegroundColor White
    exit 1
}

Write-Host "`nPress any key to start the service now, or Ctrl+C to exit..." -ForegroundColor Cyan
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Starting Behavioral Analysis Service..." -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Cyan

python app.py
