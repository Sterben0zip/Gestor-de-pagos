$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $projectRoot

if (Test-Path -LiteralPath ".\build") {
    Remove-Item -LiteralPath ".\build" -Recurse -Force
}

if (Test-Path -LiteralPath ".\dist") {
    Remove-Item -LiteralPath ".\dist" -Recurse -Force
}

pyinstaller --noconfirm --clean --onefile --windowed --name "GestorDePagos" app.py

if (-not (Test-Path -LiteralPath ".\dist\GestorDePagos.exe")) {
    throw "No se genero el ejecutable en dist\\GestorDePagos.exe"
}

New-Item -ItemType Directory -Force -Path ".\dist\data" | Out-Null
Copy-Item -LiteralPath ".\README.md" -Destination ".\dist\README.md" -Force

Write-Output "Build OK: dist\\GestorDePagos.exe"
Write-Output "La base de datos se guardara en: dist\\data\\pagos_data.json"
