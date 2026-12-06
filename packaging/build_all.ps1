# Build script for Multi-Agent Software Studio Python Package, Standalone EXE & Windows Installer EXE
$ErrorActionPreference = "Stop"
$Root = (Resolve-Path "$PSScriptRoot\..").Path
Set-Location $Root

Write-Host "`n[1/3] Building Python Package (wheel & sdist)..." -ForegroundColor Cyan
python -m build --outdir dist
if ($LASTEXITCODE -ne 0) { throw "python -m build failed with exit code $LASTEXITCODE" }

Write-Host "`n[2/3] Building Standalone Windows Application (PyInstaller)..." -ForegroundColor Cyan
python -m PyInstaller --clean -y packaging\multiagent_studio.spec
if ($LASTEXITCODE -ne 0) { throw "PyInstaller build failed with exit code $LASTEXITCODE" }

Write-Host "`n[3/3] Building Windows Installer EXE (Inno Setup 6)..." -ForegroundColor Cyan
$IsccCandidates = @(
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
    "C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
    "C:\Program Files\Inno Setup 6\ISCC.exe"
)
$Iscc = $IsccCandidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $Iscc) {
    $Cmd = Get-Command iscc -ErrorAction SilentlyContinue
    if ($Cmd) { $Iscc = $Cmd.Source }
}
if (-not $Iscc) {
    throw "ISCC.exe (Inno Setup 6) not found. Install JRSoftware.InnoSetup first."
}

& $Iscc packaging\installer.iss
if ($LASTEXITCODE -ne 0) { throw "ISCC installer compilation failed with exit code $LASTEXITCODE" }

Write-Host "`n[OK] Packaging complete! Generated artifacts in dist\:" -ForegroundColor Green
Get-ChildItem dist | Select-Object Name, Length, LastWriteTime
