# PowerShell wrapper to run netflix_visualization.py reliably using the Windows Python launcher (py -3)
# Usage:
#   .\run_netflix.ps1            # run the script
#   .\run_netflix.ps1 -install  # install requirements then run
param(
    [switch]$install
)

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$scriptPath = Join-Path $scriptDir 'netflix_visualization.py'
$reqPath = Join-Path $scriptDir 'requirements.txt'

if ($install) {
    Write-Host "Installing requirements from: $reqPath"
    & py -3 -m pip install -r $reqPath
}

Write-Host "Running: py -3 -u $scriptPath"
$exitCode = & py -3 -u $scriptPath

if ($LASTEXITCODE -ne 0) {
    Write-Error "Script exited with code $LASTEXITCODE"
    exit $LASTEXITCODE
}

exit 0
