param(
  [string]$Version = '3.1.0'
)

$ErrorActionPreference = 'Stop'

function Write-Info($m) { Write-Host "[lit] $m" -ForegroundColor Cyan }
function Write-Ok($m) { Write-Host "[lit] $m" -ForegroundColor Green }
function Write-Err($m) { Write-Host "[lit] $m" -ForegroundColor Red }

$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo
$vendorRoot = Join-Path $repo 'frontend/vendor/lit'
New-Item -ItemType Directory -Force $vendorRoot | Out-Null

$tarUrl = "https://registry.npmjs.org/lit/-/lit-$Version.tgz"
$tmp = Join-Path $env:TEMP "lit-$Version.tgz"
$tmpDir = Join-Path $env:TEMP "lit-$Version"

try {
  Write-Info "Downloading $tarUrl ..."
  Invoke-WebRequest -Uri $tarUrl -OutFile $tmp -UseBasicParsing
}
catch {
  Write-Err "Download failed: $($_.Exception.Message)"
  Write-Host "If your network blocks npmjs, manually download the tarball and extract 'package/' into:`n  $vendorRoot" -ForegroundColor Yellow
  exit 1
}

if (Test-Path $tmpDir) { Remove-Item -Recurse -Force $tmpDir }
New-Item -ItemType Directory -Force $tmpDir | Out-Null
Write-Info "Extracting tarball ..."
& tar -xf $tmp -C $tmpDir

$pkg = Join-Path $tmpDir 'package'
if (-not (Test-Path (Join-Path $pkg 'index.js'))) {
  Write-Err "Expected 'package/index.js' not found after extraction."
  exit 1
}

Write-Info "Copying package to $vendorRoot ..."
Remove-Item -Recurse -Force $vendorRoot | Out-Null
New-Item -ItemType Directory -Force $vendorRoot | Out-Null
Copy-Item -Recurse -Force $pkg\* $vendorRoot

Write-Ok "lit $Version vendored successfully."
Write-Host "Components can now import from local vendor (e.g., ../../vendor/lit/index.js)." -ForegroundColor Green
