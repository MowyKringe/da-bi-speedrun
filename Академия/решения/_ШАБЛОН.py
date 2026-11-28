# Квест qXX (Python). Нужна функция answer(conn) -> DataFrame | list | число.
# conn — соединение psycopg2 с базой analytics (см. проверка/db_config.py).
# Проверка: python проверка\check.py qXX

def answer(conn):
    with conn.cursor() as cur:
        cur.execute("select count(*) from raw.orders")
        return cur.fetchall()
