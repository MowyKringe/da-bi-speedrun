# -*- coding: utf-8 -*-
"""Параметры подключения к учебной базе PostgreSQL."""

CONN = dict(
    host="127.0.0.1",
    port=5433,
    user="postgres",
    dbname="analytics",
)

# Для вывода в подсказках и документации
DSN_HUMAN = "host=127.0.0.1 port=5433 user=postgres dbname=analytics"
