# Общие параметры и функции для скриптов учебной базы
$PgBin  = 'C:\Program Files\PostgreSQL\18\bin'
$PgRoot = Join-Path $env:LOCALAPPDATA 'analytics-pg'
$PgData = Join-Path $PgRoot 'data'
$PgLog  = Join-Path $PgRoot 'server.log'
$PgPort = 5433
$PgDb   = 'analytics'
$PgUser = 'postgres'

function Test-PgUp {
    $c = New-Object System.Net.Sockets.TcpClient
    try { $c.Connect('127.0.0.1', $PgPort); return $true }
    catch { return $false }
    finally { $c.Dispose() }
}

function Invoke-Psql {
    param([string[]]$PsqlArgs)
    & (Join-Path $PgBin 'psql.exe') -h 127.0.0.1 -p $PgPort -U $PgUser -d $PgDb @PsqlArgs
}
