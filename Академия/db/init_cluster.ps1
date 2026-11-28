# Создаёт локальный кластер PostgreSQL для учёбы (порт 5433, без пароля).
. "$PSScriptRoot\_common.ps1"
if (Test-Path $PgData) { Write-Host "Кластер уже существует: $PgData" -ForegroundColor Yellow; exit 0 }
New-Item -ItemType Directory -Force -Path $PgRoot | Out-Null
& (Join-Path $PgBin 'initdb.exe') -D $PgData -U $PgUser -E UTF8 --locale=C --auth=trust | Out-Null
if ($LASTEXITCODE -ne 0) { Write-Host "initdb не сработал" -ForegroundColor Red; exit 1 }
Write-Host "Кластер создан: $PgData" -ForegroundColor Green
Write-Host "Дальше: db\start.ps1, затем db\reload.ps1"
