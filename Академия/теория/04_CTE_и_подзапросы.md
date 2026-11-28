# Урок 4. CTE, подзапросы и дедупликация, без которой ты не аналитик

## Зачем

Реальный запрос — это не одна строчка, а пять шагов: почистить → склеить → сгруппировать → отфильтровать.
Если писать это вложенными подзапросами, получится матрёшка, которую через день не прочитает даже ты сам.
`WITH` (CTE) — это способ дать промежуточному результату имя и не сойти с ума.

## Как выглядит

```sql
WITH clean_orders AS (
    SELECT order_id, user_id, lower(status) AS status
    FROM raw.orders
)
SELECT status, count(*)
FROM clean_orders
GROUP BY status;
```

Читается сверху вниз, как код. Это и есть главный аргумент: **на ревью смотрят не на то, работает ли,
а на то, можно ли это поддерживать**. Матрёшка из подзапросов — минус на собесе.

## Несколько CTE подряд

```sql
WITH o AS (
    SELECT order_id, user_id FROM raw.orders
),
items AS (
    SELECT order_id, price * quantity AS amount FROM raw.order_items WHERE price > 0
),
joined AS (
    SELECT o.order_id, o.user_id, sum(i.amount) AS order_total
    FROM o JOIN items i ON i.order_id = o.order_id
    GROUP BY 1, 2
)
SELECT count(*) AS orders, round(avg(order_total), 2) AS avg_order
FROM joined;
```

Запятая между блоками, перед последним `SELECT` — нет. Забыл запятую — получил `syntax error`,
и это нормально, все через это проходят.

## Дедупликация: `DISTINCT ON` — главный инструмент

В наших данных заказы задвоены (выгрузка из двух систем). Наивный `count(*)` считает дубли.

```sql
SELECT count(*) FROM raw.orders;                       -- 44 466
SELECT count(DISTINCT order_id) FROM raw.orders;       -- 44 307
```

Как оставить по одной строке на заказ:

```sql
SELECT DISTINCT ON (order_id) *
FROM raw.orders
ORDER BY order_id;
```

`DISTINCT ON (order_id)` + `ORDER BY order_id` — обязательная пара: база берёт первую строку в порядке
сортировки для каждого `order_id`. Если нужна «самая ранняя», сортируй `ORDER BY order_id, created_at`.

**Чем `DISTINCT ON` лучше `SELECT DISTINCT *`:** `DISTINCT *` сравнивает все колонки. Если строки
отличаются хоть одним символом (пробел, регистр) — дубль не склеится. `DISTINCT ON` гарантированно
оставит одну строку на ключ.

## Подзапросы: три вида

```sql
-- 1) скалярный (одно значение)
SELECT order_id FROM raw.order_items
WHERE price > (SELECT avg(price) FROM raw.order_items);

-- 2) табличный (много строк)
SELECT * FROM (SELECT user_id, count(*) AS n FROM raw.orders GROUP BY 1) t WHERE n > 5;

-- 3) коррелированный (зависит от внешней строки — осторожно, может быть медленным)
SELECT u.user_id FROM raw.users u
WHERE (SELECT count(*) FROM raw.orders o WHERE o.user_id = u.user_id) > 3;
```

Коррелированный подзапрос в `SELECT` на 25 тысячах пользователей — это 25 тысяч отдельных запросов
внутри одного. Работает, но медленно. `JOIN` + `GROUP BY` обычно быстрее.

## `EXISTS` и `NOT EXISTS`

```sql
-- есть ли возврат у заказа
SELECT count(*) FROM raw.orders o
WHERE EXISTS (SELECT 1 FROM raw.returns r WHERE r.order_id = o.order_id);

-- пользователи без заказов
SELECT count(*) FROM raw.users u
WHERE NOT EXISTS (SELECT 1 FROM raw.orders o WHERE o.user_id = u.user_id);
```

`EXISTS` не тащит данные, он отвечает «есть/нет». На больших таблицах почти всегда лучше, чем `IN`.

## `NOT IN` + NULL = ловушка на час дебага

```sql
-- вернёт ПУСТО, если в подзапросе есть NULL
SELECT * FROM raw.users
WHERE user_id NOT IN (SELECT user_id FROM raw.orders);
```

Почему: `x NOT IN (a, b, NULL)` — это `x != a AND x != b AND x != NULL`, а последнее даёт `UNKNOWN`,
и вся строка отваливается. Лечится `NOT EXISTS` или `WHERE user_id IS NOT NULL` в подзапросе.

## Календарь: `generate_series`

В аналитике постоянно нужно «проверить, что за каждый день есть данные». В PostgreSQL это одна строка:

```sql
SELECT d::date AS day
FROM generate_series(DATE '2026-03-01', DATE '2026-03-31', INTERVAL '1 day') d
LIMIT 5;
```

Пропуски:

```sql
SELECT d::date
FROM generate_series(DATE '2026-03-01', DATE '2026-03-31', INTERVAL '1 day') d
WHERE d::date NOT IN (
    SELECT DISTINCT created_at::date FROM raw.orders
    WHERE created_at ~ '^\d{4}-\d{2}-\d{2}'
);
```

В SQLite для этого нужен рекурсивный CTE, в Postgres — `generate_series`. Запомни, это спрашивают.

## Материализация: тонкость, о которой мало кто знает

До PostgreSQL 12 CTE всегда материализовался (считался один раз). Сейчас планировщик может «вклеить»
CTE в основной запрос, если тот используется один раз. Если нужно принудительно:

```sql
WITH big AS MATERIALIZED (SELECT ...) SELECT ...;
```

На джуна это не спросят, но если услышишь на собесе «а почему у вас CTE тормозит» — теперь ты знаешь.

## Конструктор «чистый слой»

Так выглядит начало 80% аналитических запросов:

```sql
WITH o AS (
    SELECT DISTINCT ON (order_id)
           order_id, user_id, lower(status) AS status,
           CASE WHEN created_at ~ '^\d{2}\.\d{2}\.\d{4}'
                THEN to_date(created_at, 'DD.MM.YYYY')
                ELSE created_at::date END AS dt
    FROM raw.orders
    ORDER BY order_id
),
oi AS (
    SELECT order_id, product_id, quantity, price
    FROM raw.order_items
    WHERE price > 0 AND quantity > 0
)
SELECT ... FROM o JOIN oi USING (order_id) ...
```

Сделай себе шаблон и не пиши это каждый раз с нуля.

## Как это спросят

- «Зачем `WITH`?» — читаемость, переиспользование, разбиение логики. **Не** «для скорости».
- «Оптимизирует ли CTE запрос?» — в Postgres обычно нет, это про читаемость. Иногда даже мешает.
- «Чем `EXISTS` лучше `IN`?» — не тащит данные, корректно работает с NULL, обычно быстрее.
- «Как удалить дубли?» — `DISTINCT ON` или `ROW_NUMBER() OVER (PARTITION BY ...) = 1`.

## Запомни

1. `WITH` — для читаемости, не для магии.
2. `DISTINCT ON (key) ... ORDER BY key` — дедупликация.
3. `NOT IN` с NULL = пустой результат. `NOT EXISTS` безопаснее.
4. `generate_series` — календарь и проверка пропусков.
5. Коррелированный подзапрос в `SELECT` — медленно.
6. Шаблон «чистый слой» (o + oi) пригодится в каждом втором квесте.

## Упражнения

1. Через `WITH` посчитай выручку по статусам заказов.
2. Найди пользователей без заказов двумя способами (`NOT EXISTS` и `LEFT JOIN ... IS NULL`).
3. Сколько уникальных заказов после `DISTINCT ON`? Совпадает с `count(DISTINCT order_id)`?
4. Найди все дни марта 2026, за которые нет заказов.

<details><summary>Ответы</summary>

```sql
WITH o AS (SELECT order_id, lower(status) AS status FROM raw.orders),
     i AS (SELECT order_id, price * quantity AS amount FROM raw.order_items WHERE price > 0)
SELECT o.status, ROUND(SUM(i.amount), 2) AS revenue
FROM o JOIN i ON i.order_id = o.order_id GROUP BY 1 ORDER BY 2 DESC;

SELECT count(*) FROM raw.users u WHERE NOT EXISTS (SELECT 1 FROM raw.orders o WHERE o.user_id = u.user_id);
SELECT count(*) FROM raw.users u LEFT JOIN raw.orders o ON o.user_id = u.user_id WHERE o.order_id IS NULL;

SELECT count(*) FROM (SELECT DISTINCT ON (order_id) order_id FROM raw.orders ORDER BY order_id) t;
-- 44 307, совпадает с count(DISTINCT order_id)

SELECT d::date FROM generate_series(DATE '2026-03-01', DATE '2026-03-31', INTERVAL '1 day') d
WHERE d::date NOT IN (SELECT DISTINCT created_at::date FROM raw.orders WHERE created_at ~ '^\d{4}-\d{2}-\d{2}');
```
</details>
