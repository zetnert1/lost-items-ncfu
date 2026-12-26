$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot

$pythonCommand = "py"
$pythonPrefixArgs = @("-3")
if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    $pythonCommand = "python"
    $pythonPrefixArgs = @()
    if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
        throw "Python не найден. Установите Python 3.11 или новее и повторите запуск setup.ps1."
    }
}

& $pythonCommand @pythonPrefixArgs -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)"
if ($LASTEXITCODE -ne 0) {
    throw "Для проекта нужен Python 3.11 или новее."
}

if (-not (Test-Path -LiteralPath ".venv\Scripts\python.exe")) {
    & $pythonCommand @pythonPrefixArgs -m venv .venv
    if ($LASTEXITCODE -ne 0) {
        throw "Не удалось создать виртуальное окружение Python."
    }
}

$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
& $venvPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) {
    throw "Не удалось обновить pip. Проверьте подключение к интернету и повторите запуск."
}

& $venvPython -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    throw "Не удалось установить зависимости из requirements.txt."
}

$envFile = Join-Path $PSScriptRoot ".env"
if (-not (Test-Path -LiteralPath $envFile)) {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot ".env.example") -Destination $envFile
    Write-Host "Создан .env. Заполните в нём BOT_TOKEN и MONGODB_URI перед запуском."
} else {
    Write-Host ".env уже существует; он оставлен без изменений."
}

Write-Host "Подготовка завершена. После заполнения .env запустите .\start.ps1."
