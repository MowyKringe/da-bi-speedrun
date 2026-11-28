# Урок 2. JOIN: где рождаются дубли, потери и бессонница

## Зачем

Данные разложены по таблицам: заказы, пользователи, товары. Чтобы посчитать «выручку по городам»,
тебе нужно склеить заказы с пользователями и с позициями. Это делает `JOIN`. И именно на нём
новички теряют строки, а потом не понимают, почему выручка не сходится.

## Как это выглядит

```sql
SELECT o.order_id, u.city
FROM raw.orders o
JOIN raw.users u ON u.user_id = o.user_id
LIMIT 5;
```

`o` и `u` — алиасы. Лень писать `raw.orders.order_id` — и правильно, никто так не пишет.

## Четыре вида (на самом деле три с половиной)

```sql
-- INNER JOIN: только совпадения. Заказы без пользователя — выкинуты.
SELECT count(*) FROM raw.orders o JOIN raw.users u ON u.user_id = o.user_id;

-- LEFT JOIN: все заказы + пользователь, если есть. Нет — NULL.
SELECT count(*) FROM raw.orders o LEFT JOIN raw.users u ON u.user_id = o.user_id;

-- RIGHT JOIN: все пользователи + заказы. Зеркало LEFT.
SELECT count(*) FROM raw.users u RIGHT JOIN raw.orders o ON o.user_id = u.user_id;

-- FULL JOIN: все с обеих сторон.
```

**`FULL JOIN` в аналитике нужен редко.** Если он тебе понадобился в отчёте — скорее всего, ты
пытаешься понять, что сломалось в данных, а не посчитать метрику.

## Главная ловушка: LEFT JOIN + фильтр в WHERE

```sql
-- ХОТЕЛИ: все заказы + признак «тестовый/нет»
SELECT count(*)
FROM raw.orders o
LEFT JOIN raw.users u ON u.user_id = o.user_id
WHERE u.is_test = 0;      -- ← вот здесь LEFT сдох
```

Что произошло: для заказов без пользователя `u.is_test` = `NULL`, условие `NULL = 0` даёт `UNKNOWN`,
строка отваливается. **`LEFT JOIN` превратился в `INNER JOIN`.** Классика, на которой валят.

Правильно — условие в `ON`:

```sql
LEFT JOIN raw.users u ON u.user_id = o.user_id AND u.is_test = 0
```

**Правило:** фильтр по правой таблице — в `ON`; фильтр по левой — можно в `WHERE`.

## Размножение строк: почему «стало больше»

```sql
SELECT count(*) FROM raw.orders;                                              -- 44 466
SELECT count(*) FROM raw.orders o JOIN raw.payments p ON p.order_id = o.order_id;  -- больше!
```

Причина: у одного заказа может быть несколько платежей (в том числе дублей из выгрузки). Джойн
«размножил» заказ. Если после этого ты сделал `SUM`, ты посчитал деньги дважды.

**Правило:** после каждого `JOIN` проверяй `count(*)`. Не выросло ли? Почему?

Как лечить:

```sql
-- вариант 1: сначала агрегировать, потом джойнить
WITH pay AS (SELECT order_id, sum(amount) AS paid FROM raw.payments GROUP BY 1)
SELECT ... FROM raw.orders o LEFT JOIN pay p ON p.order_id = o.order_id;

-- вариант 2: DISTINCT ON, если нужна одна строка
```

## Кардинальность: слово, которое надо знать

Кардинальность — это «сколько уникальных значений в колонке».

- `user_id` — высокая кардинальность (25 тысяч значений на 44 тысячи строк).
- `status` — низкая (5-7 значений).

Зачем это знать: по высококардинальным колонкам индексы работают хорошо, по низкокардинальным — почти
бесполезны. И планировщик выбирает, как джойнить, тоже по кардинальности.

## Как база джойнит (чтобы понимать EXPLAIN)

- **Nested Loop** — для каждой строки левой таблицы ищет в правой. Хорошо, когда справа индекс и мало строк.
- **Hash Join** — строит хеш-таблицу по меньшей стороне. Хорошо для больших таблиц без индексов.
- **Merge Join** — обе стороны отсортированы по ключу. Хорошо, когда обе большие и отсортированы.

Тебе это нужно не чтобы писать руками, а чтобы читать план и не охуевать от `Nested Loop` на 44 тысячах
строк без индекса.

## JOIN по грязному ключу — отдельный вид боли

```sql
-- не сработает, если в users.user_id есть пробелы или другой регистр
JOIN raw.users u ON u.user_id = o.user_id
```

В проде ключи часто грязные: `'u000001 '`, `'U000001'`, `'u-000001'`. Лечится `trim()`, `lower()`,
или (правильно) — на этапе загрузки в `dwh`, а не в каждом запросе.

**На собесе спросят:** «сколько строк вернёт `LEFT JOIN`, если в правой таблице нет совпадений?» —
столько же, сколько в левой, с `NULL` справа. И «сколько вернёт `INNER JOIN`?» — ноль.

## EXISTS / IN / JOIN: когда что

```sql
-- есть ли у пользователя возврат
SELECT DISTINCT o.user_id
FROM raw.orders o
WHERE EXISTS (SELECT 1 FROM raw.returns r WHERE r.order_id = o.order_id);
```

- `EXISTS` — «есть ли хоть одна строка». Не размножает, выходит на первом совпадении.
- `IN (SELECT ...)` — удобно, но осторожно с NULL.
- `JOIN` — когда нужны колонки из второй таблицы.

**Ловушка `NOT IN`:** если подзапрос вернул хотя бы один `NULL`, `NOT IN` вернёт **пусто**.
Не «ничего не нашёл», а пустой результат, который ты будешь дебажить час. Используй `NOT EXISTS`
или `LEFT JOIN ... WHERE right.id IS NULL`.

## Как это спросят

- «Разница между `INNER` и `LEFT`?» — `INNER` только совпадения, `LEFT` все левые.
- «Может ли `LEFT JOIN` вернуть меньше строк, чем в левой таблице?» — **да**, если в `WHERE` фильтр
  по правой таблице (см. ловушку) или если джойн по неуникальному ключу с последующей агрегацией.
- «Почему выручка задвоилась?» — джойн на таблицу с несколькими строками на ключ.
- «Как найти пользователей без заказов?» — `LEFT JOIN ... WHERE o.order_id IS NULL` или `NOT EXISTS`.

## Запомни

1. Фильтр по правой таблице — в `ON`, не в `WHERE`.
2. После каждого `JOIN` — `count(*)`. Выросло? Ищи причину.
3. `LEFT JOIN` + `WHERE right.x = ...` = `INNER JOIN`.
4. `NOT IN` с NULL = пустой результат. `NOT EXISTS` безопаснее.
5. Кардинальность ключа определяет, задвоится джойн или нет.

## Упражнения

1. Сколько заказов у пользователей из Москвы?
2. Выведи 5 заказов с категорией товара (orders → order_items → products).
3. Найди, задвоится ли джойн orders × payments: сравни `count(*)`.
4. Сколько пользователей не сделали ни одного заказа?

<details><summary>Ответы</summary>

```sql
SELECT count(*) FROM raw.orders o JOIN raw.users u ON u.user_id = o.user_id WHERE u.city = 'Москва';

SELECT o.order_id, p.category
FROM raw.orders o
JOIN raw.order_items i ON i.order_id = o.order_id
JOIN raw.products p ON p.product_id = i.product_id
LIMIT 5;

SELECT (SELECT count(*) FROM raw.orders) AS orders,
       (SELECT count(*) FROM raw.orders o JOIN raw.payments p ON p.order_id = o.order_id) AS joined;

SELECT count(*) FROM raw.users u
WHERE NOT EXISTS (SELECT 1 FROM raw.orders o WHERE o.user_id = u.user_id);
```
</details>
