#!/usr/bin/env bash
# Linux-аналог Академия/db/*.ps1 — учебный кластер PostgreSQL на порту 5433.
#
#   linux.sh start    поднять базу (если ещё не запущена)
#   linux.sh stop     остановить
#   linux.sh status   проверить и показать таблицы
#   linux.sh psql     открыть psql к базе analytics
#   linux.sh reload   пересоздать схему raw и залить CSV заново
#   linux.sh init     создать кластер с нуля (если .pgdata удалён)
#
# Данные кластера: <корень репозитория>/.pgdata (в git не коммитится).
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"   # Академия/db
ACAD="$(cd "$HERE/.." && pwd)"                          # Академия
ROOT="$(cd "$ACAD/.." && pwd)"                          # корень репозитория

PGDATA="${PGDATA:-$ROOT/.pgdata}"
PGPORT="${PGPORT:-5433}"
PGHOST="127.0.0.1"
PGUSER="postgres"
PGDB="analytics"
PGBIN="${PGBIN:-/usr/lib/postgresql/16/bin}"
LOG="$PGDATA/server.log"

die() { echo "Ошибка: $*" >&2; exit 1; }

[ -x "$PGBIN/pg_ctl" ] || die "не найден pg_ctl в $PGBIN. Укажи PGBIN, например:
  PGBIN=/usr/lib/postgresql/15/bin $0 $*"

is_up() { "$PGBIN/pg_isready" -h "$PGHOST" -p "$PGPORT" -q; }

psql_q() { "$PGBIN/psql" -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d "$PGDB" "$@"; }

cmd="${1:-status}"
[ $# -gt 0 ] && shift

case "$cmd" in
  init)
    [ -d "$PGDATA" ] && die "кластер уже существует: $PGDATA (удали его, если правда хочешь пересоздать)"
    mkdir -p "$PGDATA"
    "$PGBIN/initdb" -D "$PGDATA" -U "$PGUSER" -E UTF8 --locale=C --auth=trust
    "$PGBIN/pg_ctl" -D "$PGDATA" -o "-p $PGPORT -k /tmp" -l "$LOG" start -w
    "$PGBIN/createdb" -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" "$PGDB"
    psql_q -v ON_ERROR_STOP=1 -f "$ACAD/db/schema.sql"
    ( cd "$ACAD" && "$PGBIN/psql" -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d "$PGDB" \
        -v ON_ERROR_STOP=1 -f db/load.sql )
    echo "Готово: $PGHOST:$PGPORT/$PGDB"
    ;;

  start)
    if is_up; then
      echo "База уже запущена: $PGHOST:$PGPORT/$PGDB"
      exit 0
    fi
    [ -d "$PGDATA" ] || die "кластер не создан. Запусти: $0 init"
    "$PGBIN/pg_ctl" -D "$PGDATA" -o "-p $PGPORT -k /tmp" -l "$LOG" start -w -t 30
    echo "Готово: $PGHOST:$PGPORT/$PGDB"
    ;;

  stop)
    if ! is_up; then echo "База и так не запущена."; exit 0; fi
    # fast может не успеть, если сервер занят долгим запросом
    "$PGBIN/pg_ctl" -D "$PGDATA" stop -m fast -w -t 20 ||
      "$PGBIN/pg_ctl" -D "$PGDATA" stop -m immediate -w -t 10
    ;;

  status)
    if is_up; then
      echo "PostgreSQL: запущен на $PGHOST:$PGPORT"
    else
      echo "PostgreSQL: не запущен (запусти: $0 start)"
      exit 1
    fi
    psql_q -c "select 'raw' as schema, count(*) as tables from information_schema.tables where table_schema='raw';"
    psql_q -c "select relname as table, n_live_tup as approx_rows
               from pg_stat_user_tables where schemaname='raw' order by relname;"
    ;;

  psql)
    exec "$PGBIN/psql" -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d "$PGDB" "$@"
    ;;

  reload)
    is_up || die "база не запущена. Сначала: $0 start"
    echo "Внимание: схема raw будет пересоздана, все данные пропадут."
    psql_q -v ON_ERROR_STOP=1 -f "$ACAD/db/schema.sql"
    ( cd "$ACAD" && "$PGBIN/psql" -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d "$PGDB" \
        -v ON_ERROR_STOP=1 -f db/load.sql )
    ;;

  *)
    sed -n '2,12p' "$0"
    exit 1
    ;;
esac
