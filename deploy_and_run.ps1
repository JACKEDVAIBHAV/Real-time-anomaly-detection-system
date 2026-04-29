# deploy_and_run.ps1
# ==========================================
# One-click script to:
#   1. Start the detection server on this laptop
#   2. Deploy the agent to Raspberry Pi and start it
#
# Usage:  .\deploy_and_run.ps1
# ==========================================

$ROOT = Split-Path -Parent $MyInvocation.MyCommand.Path
$VENV_PYTHON = Join-Path $ROOT ".venv\Scripts\python.exe"
$SERVER_IP = "10.58.215.254"   # This laptop's IP (auto-detected below)

# --- Auto-detect this machine's IP ---
try {
    $SERVER_IP = (Get-NetIPAddress -AddressFamily IPv4 |
        Where-Object { $_.PrefixOrigin -ne 'WellKnown' -and $_.IPAddress -ne '127.0.0.1' } |
        Select-Object -First 1).IPAddress
} catch {
    Write-Host "[WARN] Could not auto-detect IP, using default: $SERVER_IP" -ForegroundColor Yellow
}

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Real-Time Anomaly Detection System" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Laptop (server) IP : $SERVER_IP" -ForegroundColor Green
Write-Host "  Raspberry Pi       : raspberrypi" -ForegroundColor Green
Write-Host "  Dashboard URL      : http://localhost:8080" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# --- Step 1: Start the detection server in a new window ---
Write-Host "[1/2] Starting detection server..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList `
    "-NoExit", "-Command", `
    "cd '$ROOT'; & '$VENV_PYTHON' run_server.py" `
    -WindowStyle Normal

Start-Sleep -Seconds 3
Write-Host "      Server started. Dashboard at http://localhost:8080" -ForegroundColor Green
Write-Host ""

# --- Step 2: Deploy agent to Raspberry Pi ---
Write-Host "[2/2] Deploying agent to Raspberry Pi (raspberrypi)..." -ForegroundColor Yellow
& $VENV_PYTHON (Join-Path $ROOT "scripts\deploy_to_rpi.py") --server-ip $SERVER_IP

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  All done! Open http://localhost:8080" -ForegroundColor Green
Write-Host "  to view the live dashboard." -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Cyan
