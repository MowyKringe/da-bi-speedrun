# Останавливает учебную базу
. "$PSScriptRoot\_common.ps1"
if (-not (Test-PgUp)) { Write-Host "База уже остановлена" -ForegroundColor Yellow; exit 0 }
& (Join-Path $PgBin 'pg_ctl.exe') stop -D $PgData -m fast | Out-Null
Write-Host "Остановлена" -ForegroundColor Green
