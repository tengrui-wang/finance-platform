$ErrorActionPreference = "Stop"

python -m PyInstaller `
  --noconfirm `
  --clean `
  --console `
  --name "FinancePlatformDebug" `
  --add-data "finance_platform/resources;finance_platform/resources" `
  --add-data "finance_platform/ui/styles.qss;finance_platform/ui" `
  main.py

Write-Host "Debug build finished. EXE path: dist/FinancePlatformDebug/FinancePlatformDebug.exe"
