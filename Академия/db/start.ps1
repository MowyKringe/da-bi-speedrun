# Поднимает учебную базу PostgreSQL на порту 5433
. "$PSScriptRoot\_common.ps1"
if (Test-PgUp) { Write-Host "База уже запущена: 127.0.0.1:$PgPort / $PgDb" -ForegroundColor Green; exit 0 }
if (-not (Test-Path (Join-Path $PgBin 'pg_ctl.exe'))) {
    Write-Host "Не найден PostgreSQL в $PgBin" -ForegroundColor Red
    Write-Host "Установи: winget install PostgreSQL.PostgreSQL.18"; exit 1
}
if (-not (Test-Path $PgData)) {
    Write-Host "Кластер не создан. Запусти: db\init_cluster.ps1" -ForegroundColor Yellow; exit 1
}
$ctlArgs = @('start', '-D', "`"$PgData`"", '-o', "`"-p $PgPort`"", '-l', "`"$PgLog`"")
Start-Process -FilePath (Join-Path $PgBin 'pg_ctl.exe') -ArgumentList $ctlArgs -WindowStyle Hidden
for ($i = 0; $i -lt 20; $i++) { Start-Sleep -Milliseconds 500; if (Test-PgUp) { break } }
if (Test-PgUp) {
    Write-Host "Готово: 127.0.0.1:$PgPort / $PgDb" -ForegroundColor Green
    Write-Host "DBeaver: host 127.0.0.1, port $PgPort, db $PgDb, user $PgUser, password empty"
} else {
    Write-Host "Не поднялась. Лог: $PgLog" -ForegroundColor Red
    if (Test-Path $PgLog) { Get-Content $PgLog -Tail 10 }
    exit 1
}
