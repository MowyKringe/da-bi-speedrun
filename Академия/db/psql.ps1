# Интерактивный psql к учебной базе
. "$PSScriptRoot\_common.ps1"
if (-not (Test-PgUp)) { Write-Host "Сначала: db\start.ps1" -ForegroundColor Red; exit 1 }
& (Join-Path $PgBin 'psql.exe') -h 127.0.0.1 -p $PgPort -U $PgUser -d $PgDb @args
