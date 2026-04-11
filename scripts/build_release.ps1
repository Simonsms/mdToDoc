Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$venvPython = Join-Path $repoRoot ".venv\Scripts\python.exe"

if (Test-Path $venvPython) {
    $python = $venvPython
} else {
    $python = "python"
}

$buildDir = Join-Path $repoRoot "build"
$distDir = Join-Path $repoRoot "dist"
$cliExe = Join-Path $distDir "mdToDoc-cli.exe"
$guiDistDir = Join-Path $distDir "mdToDoc"

Write-Host "Using Python: $python"
& $python -m pip install --upgrade pip
& $python -m pip install -e ".[build]"

if (Test-Path $buildDir) {
    Remove-Item -LiteralPath $buildDir -Recurse -Force
}
if (Test-Path $distDir) {
    Remove-Item -LiteralPath $distDir -Recurse -Force
}

$cliArgs = @(
    "-m", "PyInstaller",
    "--noconfirm",
    "--clean",
    "--onefile",
    "--console",
    "--name", "mdToDoc-cli",
    "--paths", $repoRoot,
    "--add-data", "$repoRoot\config;config",
    "--add-data", "$repoRoot\docTemplate;docTemplate",
    "--add-data", "$repoRoot\filters;filters",
    "--hidden-import", "win32com",
    "--hidden-import", "win32com.client",
    "--hidden-import", "pythoncom",
    "--hidden-import", "pywintypes",
    (Join-Path $repoRoot "main.py")
)

$pandocDir = Join-Path $repoRoot "tools\pandoc"
if (Test-Path $pandocDir) {
    $cliArgs += @("--add-data", "$pandocDir;tools\pandoc")
}

$mermaidDir = Join-Path $repoRoot "tools\mermaid-cli"
if (Test-Path $mermaidDir) {
    $cliArgs += @("--add-data", "$mermaidDir;tools\mermaid-cli")
}

& $python @cliArgs

$guiArgs = @(
    "-m", "PyInstaller",
    "--noconfirm",
    "--clean",
    "--windowed",
    "--name", "mdToDoc",
    "--paths", $repoRoot,
    "--add-data", "$repoRoot\config;config",
    "--add-data", "$repoRoot\docTemplate;docTemplate",
    "--add-data", "$repoRoot\filters;filters"
)

if (Test-Path $pandocDir) {
    $guiArgs += @("--add-data", "$pandocDir;tools\pandoc")
}

if (Test-Path $mermaidDir) {
    $guiArgs += @("--add-data", "$mermaidDir;tools\mermaid-cli")
}

$guiArgs += (Join-Path $repoRoot "gui_main.py")

& $python @guiArgs

Copy-Item -LiteralPath $cliExe -Destination (Join-Path $guiDistDir "mdToDoc-cli.exe") -Force

Write-Host "Build output: $guiDistDir"
