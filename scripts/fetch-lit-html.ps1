param(
  [string]$Version = '2.8.0'
)
$ErrorActionPreference = 'Stop'
function Write-Info($m){Write-Host "[lit-html] $m" -ForegroundColor Cyan}
$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo
$vendor = Join-Path $repo 'frontend/vendor/lit-html'
New-Item -ItemType Directory -Force $vendor | Out-Null
$url = "https://registry.npmjs.org/lit-html/-/lit-html-$Version.tgz"
$tmp = Join-Path $env:TEMP "lit-html-$Version.tgz"
$tmpDir = Join-Path $env:TEMP "lit-html-$Version"
Write-Info "Downloading $url ..."
Invoke-WebRequest -Uri $url -OutFile $tmp -UseBasicParsing
if (Test-Path $tmpDir) { Remove-Item -Recurse -Force $tmpDir }
New-Item -ItemType Directory -Force $tmpDir | Out-Null
& tar -xf $tmp -C $tmpDir
Copy-Item -Recurse -Force (Join-Path $tmpDir 'package/*') $vendor
Write-Host "[lit-html] vendored" -ForegroundColor Green
