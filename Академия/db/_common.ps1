# Общие параметры и функции для скриптов учебной базы
$PgCandidates = @('18', '17', '16', '15') |
    ForEach-Object { Join-Path ${env:ProgramFiles} "PostgreSQL\$_\bin" } |
    Where-Object { Test-Path (Join-Path $_ 'pg_ctl.exe') }
$PgBin  = if ($PgCandidates) { @($PgCandidates)[0] } else { Join-Path ${env:ProgramFiles} 'PostgreSQL\18\bin' }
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
