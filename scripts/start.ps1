param(
  [switch]$NoInstall = $false,
  [switch]$NoBrowser = $false
)

$ErrorActionPreference = 'Stop'

function Write-Info($msg) { Write-Host "[TDMS] $msg" -ForegroundColor Cyan }
function Write-Ok($msg) { Write-Host "[TDMS] $msg" -ForegroundColor Green }
function Write-Warn($msg) { Write-Host "[TDMS] $msg" -ForegroundColor Yellow }
function Write-Err($msg) { Write-Host "[TDMS] $msg" -ForegroundColor Red }

$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path | Split-Path -Parent
Set-Location $repoRoot

Write-Info "Repository root: $repoRoot"

if (-not $NoInstall) {
  Write-Info "Installing backend requirements..."
  python -m pip install --upgrade pip | Out-Null
  python -m pip install -r backend/requirements.txt
}

Write-Info "Initializing database schema..."
python -m backend.scripts.init_db

# Start backend API (serves UI from / and APIs under /v1)
$backendCmd = "python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000"
Write-Info "Starting backend: $backendCmd"
$backendProc = Start-Process -FilePath "pwsh" -ArgumentList "-NoLogo","-NoExit","-Command",$backendCmd -WorkingDirectory $repoRoot -PassThru

if (-not $NoBrowser) {
  Start-Sleep -Seconds 2
  Write-Info "Opening browser tabs..."
  Start-Process "http://127.0.0.1:8000/"
  Start-Process "http://127.0.0.1:8000/v1/docs"
}

Write-Ok "Backend PID: $($backendProc.Id)"
Write-Info "Close that window or terminate the process to stop the stack."
