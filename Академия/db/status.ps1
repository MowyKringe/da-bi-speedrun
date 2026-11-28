# Статус базы и размеры таблиц
. "$PSScriptRoot\_common.ps1"
if (-not (Test-PgUp)) { Write-Host "База не запущена. Запусти: db\start.ps1" -ForegroundColor Red; exit 1 }
Write-Host "127.0.0.1:$PgPort / $PgDb - OK" -ForegroundColor Green
Invoke-Psql @('-c', "select c.relname as table_name, to_char(s.n_live_tup,'FM999G999G999') as rows_est, pg_size_pretty(pg_total_relation_size(c.oid)) as size from pg_class c join pg_namespace n on n.oid=c.relnamespace left join pg_stat_user_tables s on s.relid=c.oid where n.nspname='raw' and c.relkind='r' order by pg_total_relation_size(c.oid) desc;")
