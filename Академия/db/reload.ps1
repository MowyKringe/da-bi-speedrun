# Пересоздаёт схему raw и заливает CSV заново (данные сбрасываются)
. "$PSScriptRoot\_common.ps1"
if (-not (Test-PgUp)) { Write-Host "Сначала: db\start.ps1" -ForegroundColor Red; exit 1 }
$acad = Split-Path $PSScriptRoot -Parent
Push-Location $acad
Invoke-Psql @('-v','ON_ERROR_STOP=1','-q','-f','db/schema.sql')
Invoke-Psql @('-v','ON_ERROR_STOP=1','-q','-f','db/load.sql')
Pop-Location
Write-Host "Данные перезалиты" -ForegroundColor Green
