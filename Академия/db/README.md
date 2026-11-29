# Запуск учебной базы PostgreSQL (локальный кластер на порту 5433)

```powershell
powershell -ExecutionPolicy Bypass -File db\start.ps1
```

## Linux

Аналог всех скриптов — `linux.sh` (кластер живёт в `<корень репозитория>/.pgdata`):

```bash
./db/linux.sh init     # один раз: создать кластер, базу и залить CSV
./db/linux.sh start
./db/linux.sh status
./db/linux.sh psql
./db/linux.sh stop
./db/linux.sh reload
```

Дальше можно работать:

- **DBeaver**: New connection → PostgreSQL → host `127.0.0.1`, port `5433`, database `analytics`,
  user `postgres`, пароль пустой (локальная trust-аутентификация).
- **psql** в терминале: `db\psql.ps1` или полный путь
  `& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -h 127.0.0.1 -p 5433 -U postgres -d analytics`.

## Что где лежит

| Файл | Назначение |
|---|---|
| `start.ps1` | поднять сервер (если ещё не запущен) |
| `stop.ps1` | остановить сервер |
| `status.ps1` | проверить, что сервер жив, и посмотреть размеры таблиц |
| `psql.ps1` | зайти в psql к учебной базе |
| `reload.ps1` | пересоздать схему `raw` и заново залить CSV (все данные сбросятся) |
| `create_db.sql` | создать базу `analytics` |
| `schema.sql` | DDL: схема `raw`, 12 таблиц, индексы |
| `load.sql` | `\copy` из `data/raw/*.csv` |

## Схема данных

Все таблицы лежат в схеме `raw` — это слой «как пришло из источника»: даты текстом,
статусы в разном регистре, дубли строк. Именно поэтому задачи начинаются с очистки.

```
raw.users, raw.orders, raw.order_items, raw.products, raw.sellers,
raw.payments, raw.returns, raw.sessions, raw.events,
raw.marketing_costs, raw.support_tickets, raw.experiments
```

## Если сервер не поднимается

1. Посмотри лог: `%LOCALAPPDATA%\analytics-pg\server.log`.
2. Проверь, не занят ли порт 5433: `Test-NetConnection 127.0.0.1 -Port 5433`.
3. Пересоздай кластер: закрой VS Code, удали `%LOCALAPPDATA%\analytics-pg` и запусти
   `powershell -ExecutionPolicy Bypass -File db\init_cluster.ps1` (создаст заново), затем `db\reload.ps1`.

## Важно

Это **отдельный** кластер, он не трогает твой основной PostgreSQL 18 на порту 5432.
Остановить: `db\stop.ps1`. Автозапуска нет — после перезагрузки компьютера запускай `db\start.ps1`.
