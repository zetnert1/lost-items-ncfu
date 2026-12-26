$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot

$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $venvPython)) {
    throw "Окружение не подготовлено. Сначала запустите .\setup.ps1."
}

$envFile = Join-Path $PSScriptRoot ".env"
if (-not (Test-Path -LiteralPath $envFile)) {
    throw "Не найден .env. Сначала запустите .\setup.ps1 и заполните .env."
}

& $venvPython (Join-Path $PSScriptRoot "main.py")
exit $LASTEXITCODE
