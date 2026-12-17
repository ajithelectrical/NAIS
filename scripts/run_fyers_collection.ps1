$ErrorActionPreference = "Stop"
$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $ProjectRoot

$Python = Get-Command py -ErrorAction SilentlyContinue
if ($Python) {
    & py -3.12 --version
    if ($LASTEXITCODE -ne 0) { throw "Python 3.12 is required." }
    $PythonCommand = "py"
} else {
    $Python = Get-Command python -ErrorAction SilentlyContinue
    if (-not $Python) { throw "Python 3.12 was not found. Install Python 3.12 and retry." }
    & python --version
    if ($LASTEXITCODE -ne 0) { throw "Python is unavailable." }
    $PythonCommand = "python"
}

if (-not (Test-Path (Join-Path $ProjectRoot ".venv"))) {
    & $PythonCommand -m venv .venv
}
$VenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
& $VenvPython -m pip install --upgrade pip
& $VenvPython -m pip install -e ".[fyers]"

if (-not $env:FYERS_CLIENT_ID -or -not $env:FYERS_ACCESS_TOKEN) {
    Write-Host "FYERS credentials are not configured in this PowerShell session." -ForegroundColor Yellow
    Write-Host "Set FYERS_CLIENT_ID and FYERS_ACCESS_TOKEN locally, then rerun this script."
    exit 2
}
Write-Host "FYERS credentials detected (values hidden)."
Write-Host "FYERS authentication variables are present. The collector adapter is staged; contract discovery and run orchestration remain to be completed before requesting candles."
