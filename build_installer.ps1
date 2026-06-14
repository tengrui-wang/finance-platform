$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$SpecPath = Join-Path $Root "FinancePlatform.spec"
$InnoScript = Join-Path $Root "installer\FinancePlatform.iss"
$ReleaseDir = Join-Path $Root "release"

Set-Location $Root

Write-Host "Building PyInstaller release..."
python -m PyInstaller --noconfirm --clean --distpath (Join-Path $Root "dist_release") $SpecPath
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller release build failed with exit code $LASTEXITCODE."
}

$Iscc = Get-Command "ISCC.exe" -ErrorAction SilentlyContinue
if (-not $Iscc) {
    $Candidates = @(
        "C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
        "C:\Program Files\Inno Setup 6\ISCC.exe"
    )
    foreach ($Candidate in $Candidates) {
        if (Test-Path $Candidate) {
            $Iscc = [pscustomobject]@{ Source = $Candidate }
            break
        }
    }
}

if (-not $Iscc) {
    throw "Inno Setup compiler ISCC.exe was not found. Install Inno Setup 6, then rerun .\build_installer.ps1."
}

New-Item -ItemType Directory -Force -Path $ReleaseDir | Out-Null
Write-Host "Building Inno Setup installer..."
& $Iscc.Source $InnoScript

Write-Host "Installer created: release\FinancePlatform_Setup_v1.0_Windows_x64.exe"
