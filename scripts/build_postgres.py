# -*- coding: utf-8 -*-
"""
Готовит SQL-скрипты для загрузки учебных данных в PostgreSQL.
Типы колонок определяются по фактическим значениям в CSV (а не по догадкам pandas).
"""
import os
import glob
import re
import pandas as pd

ROOT = r"C:\Users\Molbert\Documents\Спидран на аналитика"
ACAD = os.path.join(ROOT, "Академия")
RAW = os.path.join(ACAD, "data", "raw")
DB = os.path.join(ACAD, "db")
os.makedirs(DB, exist_ok=True)

INT_RE = re.compile(r"^-?\d+$")
NUM_RE = re.compile(r"^-?\d+(\.\d+)?$")


def pg_type(values):
    vals = [v for v in values if v not in ("", None)]
    if not vals:
        return "text"
    if all(INT_RE.match(v) for v in vals):
        return "integer"
    if all(NUM_RE.match(v) for v in vals):
        return "numeric(14,2)"
    return "text"


tables = {}
for path in sorted(glob.glob(os.path.join(RAW, "*.csv"))):
    name = os.path.splitext(os.path.basename(path))[0]
    df = pd.read_csv(path, encoding="utf-8-sig", dtype=str, nrows=20000, keep_default_na=False, na_filter=False)
    tables[name] = (path, df)

lines = ["-- Схема учебной базы «Маркетплейс Северный». Слой raw — как пришло из источника.",
         "-- Пересоздаёт схему целиком: все данные пропадут.",
         "DROP SCHEMA IF EXISTS raw CASCADE;",
         "CREATE SCHEMA raw;",
         ""]
for name, (path, df) in tables.items():
    cols = [f'    "{c}" {pg_type(df[c].tolist())}' for c in df.columns]
    lines.append(f"CREATE TABLE raw.{name} (")
    lines.append(",\n".join(cols))
    lines.append(");")
    lines.append("")

lines += [
    "-- Индексы по ключам, которые нужны в задачах",
    "CREATE INDEX ix_orders_order ON raw.orders(order_id);",
    "CREATE INDEX ix_orders_user ON raw.orders(user_id);",
    "CREATE INDEX ix_items_order ON raw.order_items(order_id);",
    "CREATE INDEX ix_items_product ON raw.order_items(product_id);",
    "CREATE INDEX ix_users_id ON raw.users(user_id);",
    "CREATE INDEX ix_products_id ON raw.products(product_id);",
    "CREATE INDEX ix_events_session ON raw.events(session_id);",
    "CREATE INDEX ix_sessions_id ON raw.sessions(session_id);",
    "CREATE INDEX ix_returns_order ON raw.returns(order_id);",
    "CREATE INDEX ix_payments_order ON raw.payments(order_id);",
    "",
]
open(os.path.join(DB, "schema.sql"), "w", encoding="utf-8").write("\n".join(lines))

load = ["-- Загрузка CSV в raw. Запускать из папки Академия:",
        "--   psql -h 127.0.0.1 -p 5433 -U postgres -d analytics -f db/load.sql",
        "\\set ON_ERROR_STOP on",
        ""]
for name in tables:
    load.append(f"\\copy raw.{name} FROM 'data/raw/{name}.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')")
    load.append(f"SELECT '{name}' AS table_name, count(*) AS rows FROM raw.{name};")
open(os.path.join(DB, "load.sql"), "w", encoding="utf-8").write("\n".join(load))

open(os.path.join(DB, "create_db.sql"), "w", encoding="utf-8").write(
    "DROP DATABASE IF EXISTS analytics;\nCREATE DATABASE analytics ENCODING 'UTF8' TEMPLATE template0;\n")

print("Таблиц:", len(tables))
for name, (path, df) in tables.items():
    types = ", ".join(f"{c}:{pg_type(df[c].tolist())}" for c in df.columns)
    print(f"  raw.{name:18} {types}")

