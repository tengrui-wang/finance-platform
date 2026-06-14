$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$SpecPath = Join-Path $Root "FinancePlatform.spec"
$ReleaseDir = Join-Path $Root "release"
$SourceDir = Join-Path $Root "dist_release\FinancePlatform"
$ZipPath = Join-Path $ReleaseDir "FinancePlatform_Portable_v1.0_Windows_x64.zip"

Set-Location $Root

Write-Host "Building PyInstaller release..."
python -m PyInstaller --noconfirm --clean --distpath (Join-Path $Root "dist_release") $SpecPath
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller release build failed with exit code $LASTEXITCODE."
}

New-Item -ItemType Directory -Force -Path $ReleaseDir | Out-Null
if (Test-Path $ZipPath) {
    Remove-Item -LiteralPath $ZipPath -Force
}

$ReadmeTarget = Join-Path $SourceDir "README.md"
Copy-Item -LiteralPath (Join-Path $Root "README.md") -Destination $ReadmeTarget -Force

Write-Host "Creating portable zip..."
Compress-Archive -Path (Join-Path $SourceDir "*") -DestinationPath $ZipPath -CompressionLevel Optimal

Write-Host "Portable zip created: release\FinancePlatform_Portable_v1.0_Windows_x64.zip"
