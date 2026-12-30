# Worldbound installation helper; no execution-policy changes required.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        & py -3 deployment/manage.py doctor @args
    } elseif (Get-Command python -ErrorAction SilentlyContinue) {
        & python deployment/manage.py doctor @args
    } else {
        throw 'Install Python 3.10+ and Docker Desktop (WSL2) first.'
    }
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
