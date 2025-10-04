param(
  [string]$Version = '2.0.4'
)
$ErrorActionPreference = 'Stop'
function Write-Info($m){Write-Host "[@lit/reactive-element] $m" -ForegroundColor Cyan}
$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo
$vendor = Join-Path $repo 'frontend/vendor/@lit/reactive-element'
New-Item -ItemType Directory -Force $vendor | Out-Null
$url = "https://registry.npmjs.org/%40lit%2freactive-element/-/reactive-element-$Version.tgz"
$tmp = Join-Path $env:TEMP "reactive-element-$Version.tgz"
$tmpDir = Join-Path $env:TEMP "reactive-element-$Version"
Write-Info "Downloading $url ..."
Invoke-WebRequest -Uri $url -OutFile $tmp -UseBasicParsing
if (Test-Path $tmpDir) { Remove-Item -Recurse -Force $tmpDir }
New-Item -ItemType Directory -Force $tmpDir | Out-Null
& tar -xf $tmp -C $tmpDir
Copy-Item -Recurse -Force (Join-Path $tmpDir 'package/*') $vendor
Write-Host "[@lit/reactive-element] vendored" -ForegroundColor Green
