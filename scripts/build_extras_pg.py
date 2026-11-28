# -*- coding: utf-8 -*-
"""Обновляет шаблоны решений и стартовый ноутбук под PostgreSQL."""
import json
import os

A = r"C:\Users\Molbert\Documents\Спидран на аналитика\Академия"

open(os.path.join(A, "решения", "_ШАБЛОН.sql"), "w", encoding="utf-8").write("""-- Квест qXX. Один запрос. Комментарии можно оставлять.
-- Проверка (из папки Академия):  python проверка\\check.py qXX

WITH o AS (
    SELECT DISTINCT ON (order_id) *
    FROM raw.orders
    ORDER BY order_id
)
SELECT 1;
""")

open(os.path.join(A, "решения", "_ШАБЛОН.py"), "w", encoding="utf-8").write('''# Квест qXX (Python). Нужна функция answer(conn) -> DataFrame | list | число.
# conn — соединение psycopg2 с базой analytics (см. проверка/db_config.py).
# Проверка: python проверка\\check.py qXX

def answer(conn):
    with conn.cursor() as cur:
        cur.execute("select count(*) from raw.orders")
        return cur.fetchall()
''')


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.splitlines(keepends=True)}


cells = [
    md("""# Знакомство с данными: маркетплейс «Северный»

Цель: за 30 минут понять, что в данных, где они врут и какие метрики вообще можно считать.

Подключение — PostgreSQL `127.0.0.1:5433`, база `analytics`, схема `raw`.
Перед запуском подними базу: `db/start.ps1`."""),
    code("""import psycopg2
import pandas as pd
import matplotlib.pyplot as plt

CONN = dict(host="127.0.0.1", port=5433, user="postgres", dbname="analytics")
conn = psycopg2.connect(**CONN)
print("connected")"""),
    md("## 1. Размеры таблиц"),
    code("""q = '''
select c.relname as table_name, s.n_live_tup as rows_est
from pg_class c
join pg_namespace n on n.oid = c.relnamespace
left join pg_stat_user_tables s on s.relid = c.oid
where n.nspname = 'raw' and c.relkind = 'r'
order by s.n_live_tup desc nulls last
'''
pd.read_sql(q, conn)"""),
    md("## 2. Первый взгляд на заказы\n\nОбрати внимание на `created_at`: часть строк — текст в формате `ДД.ММ.ГГГГ`."),
    code("""pd.read_sql("select * from raw.orders limit 5", conn)"""),
    md("## 3. Проверка «грязи»\n\nДубли, битые даты, тестовые аккаунты, боты."),
    code("""q = '''
select 'rows_all' as metric, count(*)::text as value from raw.orders
union all select 'rows_unique', count(distinct order_id)::text from raw.orders
union all select 'bad_dates', count(*)::text from raw.orders
          where created_at ~ '^\\d{2}\\.\\d{2}\\.\\d{4}'
union all select 'test_users', count(*)::text from raw.users where is_test = 1
union all select 'bot_sessions', count(*)::text from raw.sessions where is_bot = 1
'''
pd.read_sql(q, conn)"""),
    md("## 4. Первая метрика: выручка по месяцам (уже с очисткой)"),
    code("""sql = '''
WITH o AS (
    SELECT DISTINCT ON (order_id)
           order_id, user_id, lower(status) AS status,
           CASE WHEN created_at ~ '^\\d{2}\\.\\d{2}\\.\\d{4}'
                THEN to_date(created_at, 'DD.MM.YYYY')
                ELSE created_at::date END AS dt
    FROM raw.orders
    ORDER BY order_id
)
SELECT to_char(o.dt, 'YYYY-MM') AS month,
       ROUND(SUM(i.price * i.quantity), 0) AS revenue
FROM o
JOIN raw.users u ON u.user_id = o.user_id AND u.is_test = 0
JOIN raw.order_items i ON i.order_id = o.order_id AND i.price > 0 AND i.quantity > 0
WHERE o.status IN ('delivered','shipped','paid')
GROUP BY 1
ORDER BY 1
'''
rev = pd.read_sql(sql, conn)
rev"""),
    code("""rev.plot(x="month", y="revenue", kind="bar", figsize=(12, 4), legend=False,
        title="Выручка по месяцам, руб.")
plt.tight_layout()"""),
    md("""## 5. Что дальше

1. Открой `брифы/q01.md` и сдай первый квест.
2. Карта кампании: `python проверка\\check.py --map`.
3. Свои запросы сохраняй в `решения/` — они станут портфолио."""),
]

nb = {
    "cells": cells,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.12"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}
json.dump(nb, open(os.path.join(A, "ноутбуки", "01_знакомство_с_данными.ipynb"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("OK: шаблоны и ноутбук обновлены")
