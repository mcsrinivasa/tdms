param(
  [string]$Version = '2.15.0'
)

$ErrorActionPreference = 'Stop'

function Write-Info($m) { Write-Host "[shoelace] $m" -ForegroundColor Cyan }
function Write-Ok($m) { Write-Host "[shoelace] $m" -ForegroundColor Green }
function Write-Err($m) { Write-Host "[shoelace] $m" -ForegroundColor Red }

$repo = Split-Path -Parent $PSScriptRoot 
Set-Location $repo
$vendorDist = Join-Path $repo 'frontend/vendor/shoelace/dist'
New-Item -ItemType Directory -Force $vendorDist | Out-Null

# NPM tarball URL (URL-encoded @)
$tarUrl = "https://registry.npmjs.org/%40shoelace-style/shoelace/-/shoelace-$Version.tgz"
$tmp = Join-Path $env:TEMP "shoelace-$Version.tgz"
$tmpDir = Join-Path $env:TEMP "shoelace-$Version"

try {
  Write-Info "Downloading $tarUrl ..."
  Invoke-WebRequest -Uri $tarUrl -OutFile $tmp -UseBasicParsing
}
catch {
  Write-Err "Download failed: $($_.Exception.Message)"
  Write-Host "If your network blocks npmjs, manually download the tarball and extract 'package/dist' into:`n  $vendorDist" -ForegroundColor Yellow
  exit 1
}

# Extract using built-in tar
if (Test-Path $tmpDir) { Remove-Item -Recurse -Force $tmpDir }
New-Item -ItemType Directory -Force $tmpDir | Out-Null
Write-Info "Extracting tarball ..."
& tar -xf $tmp -C $tmpDir

$pkgDist = Join-Path $tmpDir 'package/dist'
if (-not (Test-Path $pkgDist)) {
  Write-Err "Expected 'package/dist' not found after extraction."
  exit 1
}

Write-Info "Copying dist to $vendorDist ..."
Remove-Item -Recurse -Force $vendorDist | Out-Null
New-Item -ItemType Directory -Force $vendorDist | Out-Null
Copy-Item -Recurse -Force $pkgDist\* $vendorDist

Write-Ok "Shoelace $Version vendored successfully."
Write-Host "You can now reload http://127.0.0.1:5173 and components should render." -ForegroundColor Green
