Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$pythonExe = Join-Path $repoRoot ".venv\Scripts\python.exe"
$nodeModulesDir = Join-Path $repoRoot "node_modules"
$templatePath = Join-Path $repoRoot "docTemplate\template.docx"
$configPath = Join-Path $repoRoot "config\mapping.yaml"
$guiEntry = Join-Path $repoRoot "gui_main.py"

if (-not (Test-Path $pythonExe)) {
    throw "Missing $pythonExe. Run .\scripts\setup_local.ps1 first."
}
if (-not (Test-Path $nodeModulesDir)) {
    throw "Missing $nodeModulesDir. Run .\scripts\setup_local.ps1 first."
}
if (-not (Test-Path $templatePath)) {
    throw "Missing $templatePath."
}
if (-not (Test-Path $configPath)) {
    throw "Missing $configPath."
}
if (-not (Test-Path $guiEntry)) {
    throw "Missing $guiEntry."
}

Push-Location $repoRoot
try {
    & $pythonExe $guiEntry
}
finally {
    Pop-Location
}
