# -*- coding: utf-8 -*-
"""Теория, часть 2: уроки 04-07."""
import os

T = os.path.join(r"C:\Users\Molbert\Documents\Спидран на аналитика", "Академия", "теория")
os.makedirs(T, exist_ok=True)


def w(name, text):
    open(os.path.join(T, name), "w", encoding="utf-8").write(text.strip() + "\n")


w("04_CTE_и_подзапросы.md", r"""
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
""")

w("05_Оконные_функции.md", r"""
# Урок 5. Оконные функции: то, без чего ты — не аналитик, а человек с GROUP BY

## Зачем

`GROUP BY` сворачивает строки и **теряет их**. А тебе часто нужно и посчитать по группе, и сохранить
строки: «пронумеруй заказы пользователя», «покажи долю категории от общей выручки», «найди второй заказ»,
«посчитай нарастающий итог». Вот это — оконные функции.

Спросят почти на каждом собесе на junior+. Без них ты просто не проходишь.

## Как это устроено

```sql
SELECT order_id, user_id, created_at,
       ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY created_at) AS order_num
FROM raw.orders
LIMIT 10;
```

Читается так: «внутри каждого `user_id` (`PARTITION BY`) отсортируй по `created_at` (`ORDER BY` в окне)
и пронумеруй (`ROW_NUMBER`)».

Ключевое отличие от `GROUP BY`: **строки не схлопываются**. У тебя остаются все заказы, но у каждого
появляется номер в рамках его пользователя.

## Три функции нумерации — их путают все

| Функция | Результат на значениях 10, 20, 20, 30 |
|---|---|
| `ROW_NUMBER()` | 1, 2, 3, 4 |
| `RANK()` | 1, 2, 2, 4 |
| `DENSE_RANK()` | 1, 2, 2, 3 |

- `ROW_NUMBER` — всегда уникальный номер. Для «взять одну строку из группы» — это он.
- `RANK` — одинаковым значениям одинаковый ранг, следующий пропускается. Так считают места в спорте.
- `DENSE_RANK` — без пропусков. Так считают «топ категорий», где важно количество позиций.

## `LAG` / `LEAD`: посмотреть на соседнюю строку

```sql
SELECT order_id, user_id, created_at,
       LAG(created_at) OVER (PARTITION BY user_id ORDER BY created_at) AS prev_order,
       created_at::date - LAG(created_at) OVER (PARTITION BY user_id ORDER BY created_at)::date AS days_between
FROM raw.orders
LIMIT 20;
```

`LAG` — предыдущая строка, `LEAD` — следующая. Так считают «сколько дней между заказами», «изменение
к прошлому месяцу», «был ли отток».

Можно задать дефолт: `LAG(x, 1, 0)` — если предыдущей строки нет, вернёт 0 вместо NULL.

## `SUM() OVER`: нарастающий итог и доля

Нарастающий итог:

```sql
SELECT to_char(created_at::date, 'YYYY-MM') AS month,
       count(*) AS orders,
       SUM(count(*)) OVER (ORDER BY to_char(created_at::date, 'YYYY-MM')) AS running_total
FROM raw.orders
WHERE created_at ~ '^\d{4}-'
GROUP BY 1
ORDER BY 1;
```

Доля от целого:

```sql
SELECT category, revenue,
       ROUND(100.0 * revenue / SUM(revenue) OVER (), 2) AS share_pct
FROM (
    SELECT p.category, SUM(i.price * i.quantity) AS revenue
    FROM raw.order_items i
    JOIN raw.products p ON p.product_id = i.product_id
    WHERE i.price > 0
    GROUP BY 1
) t
ORDER BY revenue DESC;
```

`OVER ()` без `PARTITION BY` — «окно = весь результат». Именно так считают долю.

## Рамки окна: `ROWS` vs `RANGE`

По умолчанию, если есть `ORDER BY`, окно — «от начала до текущей строки» (`RANGE UNBOUNDED PRECEDING`).
Хочешь скользящее среднее за 7 строк:

```sql
SELECT dt,
       AVG(revenue) OVER (ORDER BY dt ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS ma7
FROM daily_revenue;
```

- `ROWS` — считает **строки**.
- `RANGE` — считает **значения** (и может захватить несколько строк с одинаковым значением).

На джуна глубоко не спросят, но знать разницу — плюс в карму.

## Топ-N в каждой группе

Классика собесов: «топ-3 товара в каждой категории».

```sql
WITH ranked AS (
    SELECT p.category, i.product_id,
           SUM(i.price * i.quantity) AS revenue,
           ROW_NUMBER() OVER (PARTITION BY p.category ORDER BY SUM(i.price * i.quantity) DESC) AS rn
    FROM raw.order_items i
    JOIN raw.products p ON p.product_id = i.product_id
    WHERE i.price > 0
    GROUP BY 1, 2
)
SELECT category, product_id, revenue
FROM ranked
WHERE rn <= 3
ORDER BY category, revenue DESC;
```

Обрати внимание: `ROW_NUMBER` считается **после** `GROUP BY` (в `OVER` можно агрегат). Это норм.

## Почему оконную функцию нельзя в `WHERE`

```sql
-- ПАДАЕТ
SELECT order_id FROM raw.orders
WHERE ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY created_at) = 2;
```

Потому что `WHERE` выполняется **до** окон. Окна считаются на этапе `SELECT`, после группировки.
Поэтому — обёртка:

```sql
SELECT * FROM (
    SELECT order_id, ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY created_at) AS rn
    FROM raw.orders
) t
WHERE rn = 2;
```

Это один из любимых вопросов на собесе: «почему нельзя фильтровать по `ROW_NUMBER`?».

## Производительность

Оконные функции требуют **сортировки** по `PARTITION BY` + `ORDER BY`. На 44 тысячах строк — мгновенно.
На 44 миллионах — может положить запрос. Признак в плане: `WindowAgg` + `Sort` с большим объёмом.

Что делать: фильтровать до окна (сузить данные), не тащить окно на всю таблицу, если можно сначала
агрегировать.

## Как это спросят

- «Чем `RANK` от `ROW_NUMBER`?» — см. таблицу выше.
- «Как найти второй заказ пользователя?» — `ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY created_at) = 2`.
- «Как посчитать retention?» — окна + `LAG`/дата первого заказа.
- «Как посчитать долю?» — `SUM(x) OVER ()`.
- «Почему нельзя `WHERE ROW_NUMBER()...`?» — порядок выполнения.

## Запомни

1. Окно = «считай по группе, но не схлопывай строки».
2. `PARTITION BY` — группы, `ORDER BY` в окне — порядок внутри.
3. `ROW_NUMBER` уникален, `RANK` с пропусками, `DENSE_RANK` без.
4. `OVER ()` без `PARTITION BY` — доля от целого.
5. Окно нельзя в `WHERE` — оборачивай в подзапрос/CTE.
6. Окна = сортировка = потенциальные тормоза.

## Упражнения

1. Пронумеруй заказы каждого пользователя по дате.
2. Найди второй заказ каждого пользователя.
3. Доля выручки каждой категории от общей.
4. Нарастающий итог выручки по месяцам 2026.
5. Средний чек за 7 дней (скользящее окно).

<details><summary>Ответы</summary>

```sql
SELECT order_id, user_id, created_at,
       ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY created_at) AS n
FROM raw.orders LIMIT 10;

SELECT * FROM (
    SELECT order_id, user_id, created_at,
           ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY created_at) AS n
    FROM raw.orders) t
WHERE n = 2 LIMIT 10;

SELECT category, revenue, ROUND(100.0 * revenue / SUM(revenue) OVER (), 2) AS share_pct
FROM (SELECT p.category, SUM(i.price * i.quantity) AS revenue
      FROM raw.order_items i JOIN raw.products p ON p.product_id = i.product_id
      WHERE i.price > 0 GROUP BY 1) t
ORDER BY revenue DESC;

SELECT month, revenue, SUM(revenue) OVER (ORDER BY month) AS running_total
FROM (SELECT to_char(created_at::date, 'YYYY-MM') AS month, SUM(price * quantity) AS revenue
      FROM raw.order_items i JOIN raw.orders o ON o.order_id = i.order_id
      WHERE created_at ~ '^\d{4}-' AND created_at >= DATE '2026-01-01'
      GROUP BY 1) t
ORDER BY month;
```
</details>
""")

w("06_Разбор_q01.md", r"""
# Разбор q01: как думает аналитик, когда ему дают задачу

## Вводная

Задача: «две цифры за сентябрь 2025 — сколько заказов и какая выручка». Звучит как хуйня на пять минут.
Именно так и выглядят 90% задач от бизнеса. А внутри — четыре ловушки, на которых ты потеряешь деньги
в отчёте, если не включишь голову.

## Шаг 1. Посмотри, с чем работаешь

Не пиши запрос сразу. Сначала:

```sql
SELECT * FROM raw.orders LIMIT 5;
SELECT count(*) FROM raw.orders;
```

Что видишь: даты — `text`, половина в формате `2026-03-01 10:00`, часть в `15.09.2025 18:30`.
Статусы — `delivered`, `Delivered`. Это не повод ныть, это твоя работа.

## Шаг 2. Наивный запрос и почему он врёт

```sql
SELECT count(*) FROM raw.orders WHERE created_at LIKE '2025-09%';
```

Три пиздеца разом:

1. **Дубли.** В `orders` 44 466 строк, а уникальных заказов 44 307. `count(*)` считает строки, а не заказы.
2. **Формат дат.** Строки вида `15.09.2025` не начинаются с `2025-09` — они выпадают из фильтра.
3. **Статусы и тесты.** В «выручке» не должно быть отменённых и тестовых аккаунтов.

Любой из этих пунктов = отчёт неверен. Поэтому наивное число не «примерно верное», оно **просто неверное**.

## Шаг 3. Дедупликация

```sql
SELECT DISTINCT ON (order_id) *
FROM raw.orders
ORDER BY order_id;
```

`DISTINCT ON` оставляет по одной строке на `order_id`. Почему не `SELECT DISTINCT *`? Потому что `DISTINCT *`
сравнивает все колонки: если дубль отличается пробелом — не склеится. `DISTINCT ON` склеит по ключу
гарантированно.

## Шаг 4. Даты: два формата

```sql
CASE WHEN created_at ~ '^\d{2}\.\d{2}\.\d{4}'
     THEN to_date(created_at, 'DD.MM.YYYY')
     ELSE created_at::date
END AS dt
```

- `~ '^\d{2}\.\d{2}\.\d{4}'` — регулярка: «начинается с двух цифр, точки, двух цифр, точки, четырёх цифр».
- `to_date(created_at, 'DD.MM.YYYY')` — разобрать как `ДД.ММ.ГГГГ`.
- `created_at::date` — каст ISO-строки в дату.

**Почему нельзя просто `created_at::date`?** На строке `15.09.2025` Postgres скажет
`invalid input syntax for type date` и уронит весь запрос. А если попадётся мусор — тем более.

## Шаг 5. Статусы: `lower()`

```sql
lower(status) AS status
```

`Delivered` и `delivered` для базы — разные строки. Один `lower()` — и у тебя один статус вместо двух.
Если бы ты фильтровал `status = 'delivered'`, ты бы потерял 516 заказов. Посчитай сам — охуеешь.

## Шаг 6. Тестовые аккаунты

```sql
JOIN raw.users u ON u.user_id = o.user_id AND u.is_test = 0
```

Условие в `ON`, а не в `WHERE` — на случай, если захочешь `LEFT JOIN`. С `INNER JOIN` разницы нет,
но привычка правильная.

## Шаг 7. Выручка

```sql
JOIN raw.order_items i ON i.order_id = o.order_id AND i.price > 0 AND i.quantity > 0
```

- Выручка = `SUM(i.price * i.quantity)`, а не `SUM(orders.total)` — потому что в `orders` нет суммы.
- `price > 0` — в данных есть отрицательные цены (ошибка интеграции).
- `quantity > 0` — есть нулевые количества (тоже мусор).

## Шаг 8. Финальный запрос

```sql
WITH o AS (
    SELECT DISTINCT ON (order_id)
           order_id, user_id, lower(status) AS status,
           CASE WHEN created_at ~ '^\d{2}\.\d{2}\.\d{4}'
                THEN to_date(created_at, 'DD.MM.YYYY')
                ELSE created_at::date END AS dt
    FROM raw.orders
    ORDER BY order_id
)
SELECT count(DISTINCT o.order_id) AS orders_cnt,
       ROUND(SUM(i.price * i.quantity), 2) AS revenue
FROM o
JOIN raw.users u ON u.user_id = o.user_id AND u.is_test = 0
JOIN raw.order_items i ON i.order_id = o.order_id AND i.price > 0 AND i.quantity > 0
WHERE o.dt BETWEEN DATE '2025-09-01' AND DATE '2025-09-30'
  AND o.status IN ('delivered','shipped','paid');
```

## Шаг 9. Проверь себя (главное)

Это то, что отличает «списал ответ» от «понял»:

| Убери условие | Что должно произойти |
|---|---|
| `u.is_test = 0` | заказов станет больше примерно на 460 |
| разбор дат (`to_date`) | заказов станет меньше — сентябрьские `15.09.2025` выпадут |
| `DISTINCT ON` | выручка вырастет на несколько миллионов (дубли посчитаются дважды) |
| `lower(status)` | часть заказов «потеряется» из-за `Delivered` |

Если ты предсказал все четыре — ты понял механику. Именно это спросят на собесе в виде «а что будет, если…».

## Как это спросят на собеседовании

- «Как посчитаете выручку?» — «по позициям заказа, `price * quantity`, только успешные статусы,
  без тестовых, без дублей».
- «А если в данных дубли?» — «дедуплицирую по `order_id` через `DISTINCT ON`».
- «А если даты в разных форматах?» — «нормализую через `CASE` + `to_date`, потому что каст упадёт».
- «Почему не `count(*)`?» — «потому что считает строки, а не заказы».

## Что было бы в проде

В нормальной компании ты бы не писал `CASE` с `to_date` в каждом отчёте. Ты бы один раз сделал слой
`dwh.orders`, где всё почищено, и дальше считал по нему. Это называется **ELT** и **витрины**.
У нас `raw` — потому что так приходит из источника, и потому что тебе надо научиться чистить.

## Запомни

1. Наивный запрос — всегда сначала. Он показывает, что данных «больше», чем ожидаешь.
2. Дедупликация — `DISTINCT ON`, не `DISTINCT *`.
3. Даты — `CASE` + `to_date`, каст без проверки падает.
4. Статусы — `lower()`.
5. Выручка — только по позициям с `price > 0` и `quantity > 0`.
6. Проверка «убери условие и предскажи» — твой главный тест понимания.
""")

w("07_Грязь_в_данных.md", r"""
# Урок 7. Грязные данные: почему ты будешь чистить, а не анализировать

## Зачем

Тебе рассказывали, что аналитик «строит дашборды и находит инсайты». Правда: 60–70% времени — это
разбор говна в данных. Дубли, битые даты, тестовые аккаунты, боты, пропавшие дни, статусы в двух
регистрах, отрицательные цены. Кто умеет это находить быстро — тот и ценится. Кто не умеет — тот
делает красивые дашборды по неверным числам и потом краснеет на совещании.

## Чек-лист из 10 пунктов (прогоняй перед любым отчётом)

### 1. Дубли

```sql
SELECT count(*) AS rows_all, count(DISTINCT order_id) AS uniq FROM raw.orders;
```

Разница есть → дедуплицируй `DISTINCT ON (order_id)`.

### 2. Даты в разных форматах

```sql
SELECT count(*) FROM raw.orders WHERE created_at !~ '^\d{4}-\d{2}-\d{2}';
```

Не ноль → нужен `CASE` + `to_date`.

### 3. Регистр и опечатки в статусах

```sql
SELECT status, count(*) FROM raw.orders GROUP BY 1 ORDER BY 2 DESC;
```

`Delivered` и `delivered` — разные. Лечится `lower()`.

### 4. Тестовые аккаунты

```sql
SELECT is_test, count(*) FROM raw.users GROUP BY 1;
```

В отчёт не идут.

### 5. Боты

```sql
SELECT is_bot, count(*) FROM raw.sessions GROUP BY 1;

SELECT max(cnt) FROM (SELECT session_id, count(*) cnt FROM raw.events GROUP BY 1) t;
```

Если у сессии 300 событий за минуту — это не человек. В воронке его быть не должно.

### 6. Отрицательные и нулевые значения

```sql
SELECT count(*) FROM raw.order_items WHERE price <= 0 OR quantity <= 0;
```

Это ошибки интеграции, а не «скидка 100%».

### 7. Пропуски в календаре

```sql
SELECT d::date
FROM generate_series(DATE '2026-03-01', DATE '2026-03-31', INTERVAL '1 day') d
WHERE d::date NOT IN (
    SELECT DISTINCT created_at::date FROM raw.orders
    WHERE created_at ~ '^\d{4}-\d{2}-\d{2}'
);
```

Если дней нет — это не «спрос упал», это сломалась загрузка.

### 8. Заказы без позиций

```sql
SELECT count(*) FROM raw.orders o
WHERE NOT EXISTS (SELECT 1 FROM raw.order_items i WHERE i.order_id = o.order_id);
```

Такие заказы дадут нулевую выручку.

### 9. NULL в ключах

```sql
SELECT count(*) FROM raw.orders WHERE user_id IS NULL;
```

Выпадут из `JOIN` и молча исчезнут из отчёта.

### 10. Сходится ли с источником

Всегда есть второй источник правды: `raw.orders` против `raw.payments`. Если расхождение 5% —
кто-то из них врёт, и это надо найти до того, как отдашь отчёт.

## Один запрос на всё

```sql
SELECT 'duplicates'    AS check_name, (SELECT count(*)-count(DISTINCT order_id) FROM raw.orders) AS value
UNION ALL SELECT 'bad_dates',    (SELECT count(*) FROM raw.orders WHERE created_at !~ '^\d{4}-\d{2}-\d{2}')
UNION ALL SELECT 'test_orders',  (SELECT count(*) FROM raw.orders o JOIN raw.users u USING (user_id) WHERE u.is_test = 1)
UNION ALL SELECT 'bot_sessions', (SELECT count(*) FROM raw.sessions WHERE is_bot = 1)
UNION ALL SELECT 'bad_prices',   (SELECT count(*) FROM raw.order_items WHERE price <= 0 OR quantity <= 0)
UNION ALL SELECT 'dup_payments', (SELECT count(*)-count(DISTINCT payment_id) FROM raw.payments)
UNION ALL SELECT 'null_users',   (SELECT count(*) FROM raw.orders WHERE user_id IS NULL);
```

Держи его в закладках DBeaver. 30 секунд — и ты знаешь, где болит.

## «Метрика упала»: алгоритм, который ждут на собесе

1. **Данные вообще есть?** Пропуски по дням, свежесть, объём загрузки.
2. **Метрика та?** Может, поменяли определение или сломали фильтр.
3. **Сегменты:** платформа, канал, город, версия приложения, новый/старый пользователь.
4. **Внешние события:** праздники, релизы, маркетинговые акции, падение трафика.
5. **Технические причины:** упал сервис, ошибка оплаты, изменился трекинг событий.
6. **Только потом** — «изменилось поведение пользователей».

На собесе ценится именно этот порядок. Кандидат, который сразу говорит «упал спрос», — отсеивается.

## Data quality как процесс

В зрелых командах это не «аналитик глазами посмотрел», а тесты:

- **not null** на ключах,
- **unique** на `order_id`,
- **accepted values** на `status`,
- **freshness**: данные не старше N часов,
- **volume**: число строк в день не отличается от среднего больше чем на 30%.

В dbt это `dbt test`, в Airflow — отдельная таска. Если ты на собесе скажешь «сделал бы тесты
на уникальность ключа и свежесть» — это уровень мидла, не джуна.

## Как отвечать на собесе

- «Что делаете, если данные не сходятся?» — «сверяю с источником, ищу дубли, проверяю фильтры и период,
  смотрю, одинаковые ли определения метрики».
- «Как проверяете качество данных?» — чек-лист выше, плюс тесты.
- «Сколько времени тратите на чистку?» — «зависит от источника; в среднем больше половины, поэтому
  первый шаг — навести порядок в слое dwh, чтобы не чистить одно и то же каждый раз».

## Запомни

1. Грязь — не баг, а норма. Планируй время на неё.
2. Чек-лист из 10 пунктов прогоняй перед каждым отчётом.
3. «Метрика упала» начинается с проверки данных, а не гипотез.
4. Тесты качества (unique/not null/freshness) — признак зрелости.
5. Чистка в каждом запросе — костыль; правильное решение — слой dwh.

## Упражнения

1. Прогони чек-лист одним запросом — какие проблемы найдёшь?
2. Найди день с максимальным числом событий — это бот или реальный всплеск?
3. Сверь выручку из `orders` и `payments` за октябрь 2026 — расхождение большое? Почему?
""")

print("OK: уроки 04-07 обновлены")
