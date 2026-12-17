param(
    [Parameter(Mandatory = $true)][string]$Symbol,
    [Parameter(Mandatory = $true)][string]$StartDate,
    [Parameter(Mandatory = $true)][string]$EndDate,
    [switch]$Expired,
    [switch]$NoOI
)

$ErrorActionPreference = "Stop"
$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $ProjectRoot

try {
    $Start = [DateTime]::ParseExact($StartDate, "yyyy-MM-dd", [Globalization.CultureInfo]::InvariantCulture)
    $End = [DateTime]::ParseExact($EndDate, "yyyy-MM-dd", [Globalization.CultureInfo]::InvariantCulture)
} catch {
    throw "Dates must use YYYY-MM-DD format."
}
if ($End -lt $Start) { throw "EndDate must not precede StartDate." }

if (-not $env:FYERS_CLIENT_ID -or -not $env:FYERS_ACCESS_TOKEN) {
    throw "Set FYERS_CLIENT_ID and FYERS_ACCESS_TOKEN in this PowerShell session. Values are never displayed."
}

$Launcher = Get-Command py -ErrorAction SilentlyContinue
if ($Launcher) {
    & py -3.12 --version
    if ($LASTEXITCODE -ne 0) { throw "Python 3.12 is required." }
    $Python = "py"
    $PythonPrefix = @("-3.12")
} else {
    $Launcher = Get-Command python -ErrorAction SilentlyContinue
    if (-not $Launcher) { throw "Python 3.12 was not found. Install Python 3.12 and retry." }
    $Version = & python --version
    if ($Version -notmatch "Python 3\.12\.") { throw "Python 3.12 is required; found $Version" }
    $Python = "python"
    $PythonPrefix = @()
}

if (-not (Test-Path (Join-Path $ProjectRoot ".venv"))) {
    & $Python @PythonPrefix -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw "Could not create the Python virtual environment." }
}
$VenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
& $VenvPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed." }
& $VenvPython -m pip install -e ".[fyers]"
if ($LASTEXITCODE -ne 0) { throw "NAIS/FYERS installation failed." }

$Arguments = @("fyers", "collect", "--symbol", $Symbol, "--start", $StartDate, "--end", $EndDate)
if ($Expired) { $Arguments += "--expired" }
if ($NoOI) { $Arguments += "--no-oi" }
& $VenvPython -m nais.cli @Arguments
if ($LASTEXITCODE -ne 0) { throw "FYERS collection failed with exit code $LASTEXITCODE." }
