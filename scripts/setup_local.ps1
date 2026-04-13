Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$venvDir = Join-Path $repoRoot ".venv"
$pythonExe = Join-Path $venvDir "Scripts\python.exe"

if (-not (Test-Path $pythonExe)) {
    Write-Host "Creating virtual environment at $venvDir"
    python -m venv $venvDir
}

Write-Host "Using Python: $pythonExe"
& $pythonExe -m pip install --upgrade pip
& $pythonExe -m pip install -e ".[dev]"

Push-Location $repoRoot
try {
    npm ci
}
finally {
    Pop-Location
}

Write-Host ""
Write-Host "Local setup complete."
Write-Host "Next step:"
Write-Host "powershell -ExecutionPolicy Bypass -File .\scripts\run_gui.ps1"
