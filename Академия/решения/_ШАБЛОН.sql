-- Квест qXX. Один запрос. Комментарии можно оставлять.
-- Проверка (из папки Академия):  python проверка\check.py qXX

WITH o AS (
    SELECT DISTINCT ON (order_id) *
    FROM raw.orders
    ORDER BY order_id
)
SELECT 1;
