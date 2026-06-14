$ErrorActionPreference = "Stop"

python -m PyInstaller `
  --noconfirm `
  --clean `
  --windowed `
  --disable-windowed-traceback `
  --name "FinancePlatform" `
  --add-data "finance_platform/resources;finance_platform/resources" `
  --add-data "finance_platform/ui/styles.qss;finance_platform/ui" `
  main.py

Write-Host "Release build finished. EXE path: dist/FinancePlatform/FinancePlatform.exe"
