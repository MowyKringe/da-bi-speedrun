# Урок 9. Функции, без которых не сдаются квесты: даты, NULL, числа, CASE

Это справочник, а не «почитать раз». Держи открытым, когда пишешь запрос. Каждая функция — с примером
на нашей базе и указанием, в каком квесте она нужна.

---

## 1. Даты: главная боль аналитика

В `raw` почти все даты — **текст**. Поэтому есть два шага: сначала получить настоящую дату, потом
работать с ней.

### `to_date` — разобрать текст в дату по шаблону

```sql
SELECT to_date('15.09.2025', 'DD.MM.YYYY');   -- 2025-09-15
SELECT to_date('15.09.2025 18:30', 'DD.MM.YYYY');  -- время отбрасывается, 2025-09-15
```

Нужна в: **q01, q02, q04, q05, q06, q07, q10, q13, q14, q15, q17** — везде, где фильтруем по дате.

### `::date` — каст ISO-строки

```sql
SELECT '2025-09-15 10:00:00'::date;   -- 2025-09-15
SELECT '15.09.2025'::date;            -- ОШИБКА: не ISO
```

Работает **только** для `YYYY-MM-DD`. На `ДД.ММ.ГГГГ` падает — поэтому в наших квестах всегда
`CASE WHEN created_at ~ '^\d{2}\.\d{2}\.\d{4}' THEN to_date(...) ELSE created_at::date END`.

### `to_char` — превратить дату в строку по шаблону

```sql
SELECT to_char(DATE '2025-09-15', 'YYYY-MM');   -- '2025-09'
SELECT to_char(DATE '2025-09-15', 'YYYY-MM-DD');
SELECT to_char(DATE '2025-09-15', 'DD.MM.YYYY');
```

Нужна в: **q02** (месяц), **q10** (когорта `YYYY-MM`).

### `date_trunc` — обрезать до начала периода

```sql
SELECT date_trunc('day',   TIMESTAMP '2025-09-15 18:30');  -- 2025-09-15 00:00:00
SELECT date_trunc('week',  DATE '2025-09-15');             -- 2025-09-15 (понедельник этой недели)
SELECT date_trunc('month', DATE '2025-09-15');             -- 2025-09-01
```

С `::date` для красоты: `date_trunc('week', dt)::date` → просто дата понедельника.

**В PostgreSQL неделя начинается с понедельника** — это важно, в других базах бывает воскресенье.

Нужна в: **q05** (недельный отчёт). `date_trunc('month', dt)::date` — для месячных агрегатов.

### `EXTRACT` — вытащить часть даты

```sql
SELECT EXTRACT(YEAR  FROM DATE '2025-09-15');  -- 2025
SELECT EXTRACT(MONTH FROM DATE '2025-09-15');  -- 9
SELECT EXTRACT(DOW   FROM DATE '2025-09-15');  -- 1 (0 = воскресенье)
```

В квестах не обязательна, но на собесе спросят «как найти заказы по выходным».

### `INTERVAL` и арифметика дат

```sql
SELECT DATE '2025-09-15' + INTERVAL '1 day';    -- 2025-09-16 00:00:00
SELECT DATE '2025-09-15' + INTERVAL '1 month';  -- 2025-10-15
SELECT DATE '2025-10-15' - DATE '2025-09-15';   -- 30 (число дней!)
```

**Дата минус дата = целое число дней.** Это подарок: не нужны никакие `julianday`, как в SQLite.

```sql
-- сколько дней между первым и вторым заказом
SELECT d2 - d1 AS days_between FROM ...
```

Нужна в: **q10** (`cohort::date + INTERVAL '1 month'`), **q11** (разница дат не нужна, но пригодится),
**q04** (`generate_series(..., INTERVAL '1 day')`).

### `generate_series` — календарь

```sql
SELECT d::date
FROM generate_series(DATE '2026-03-01', DATE '2026-03-31', INTERVAL '1 day') d;
```

Нужна в: **q04** (найти пропущенные дни).

---

## 2. NULL: `COALESCE` и `NULLIF`

### `COALESCE(a, b, ...)` — первое не-NULL

```sql
SELECT COALESCE(NULL, NULL, 5);            -- 5
SELECT COALESCE(SUM(x), 0) FROM ...;       -- 0 вместо NULL на пустом множестве
```

Зачем: `SUM` по пустой выборке = `NULL`, а в отчёте нужен 0.

Нужна в: **q07** (канал без заказов), **q13** (категория без возвратов), **q14**.

### `NULLIF(a, b)` — вернуть NULL, если `a = b`

Главное применение — **защита от деления на ноль**:

```sql
-- если заказов 0, будет ошибка division by zero
SELECT revenue / orders;

-- если заказов 0, будет NULL, а не ошибка
SELECT revenue / NULLIF(orders, 0);
```

Логика: `NULLIF(0, 0)` → `NULL`, а `x / NULL` → `NULL`. Красиво и без `CASE`.

Нужна в: **q07** (CAC по каналу без заказов), **q09** (конверсия шага, где может быть 0),
**q14** (LTV/CAC).

---

## 3. Числа: округление и деление

### `numeric` и `ROUND`

```sql
SELECT ROUND(123.4567, 2);        -- 123.46
SELECT ROUND(123.4567);           -- 123
SELECT 100::numeric / 3;          -- 33.3333...
```

`ROUND(x, 2)` — два знака. Проверялка сравнивает с допуском, но округляй как в брифе — иначе сюрпризы.

### Целочисленное деление — классическая ловушка

```sql
SELECT 1 / 3;            -- 0  (оба целые!)
SELECT 1::numeric / 3;   -- 0.3333
SELECT 100.0 * 1 / 3;    -- 33.33
```

В процентах всегда пиши `100.0 *`, а не `100 *`. Иначе получишь нули и будешь искать баг там, где его нет.

Нужна в: **q03, q06, q09, q10, q13, q14, q15**.

### Деньги — `numeric`, не `float`

```sql
SELECT 0.1::float8 + 0.2::float8;   -- 0.30000000000000004
SELECT 0.1::numeric + 0.2::numeric; -- 0.3
```

В нашей базе `price`, `cost`, `amount`, `spend` — уже `numeric`. Не кастуй их во `float` без причины.

---

## 4. `CASE`: условия внутри запроса

Два вида:

```sql
-- простой: сравнение с набором значений
CASE status WHEN 'delivered' THEN 'ok' ELSE 'other' END

-- поисковый: любые условия
CASE WHEN price > 10000 THEN 'дорого'
     WHEN price > 1000  THEN 'средне'
     ELSE 'дешево' END
```

Условия проверяются **сверху вниз**, срабатывает первое подходящее. Поэтому порядок важен.

### Корзины (бакеты) — то, что нужно в q15

```sql
CASE WHEN discount_pct < 10 THEN '0-9'
     WHEN discount_pct < 20 THEN '10-19'
     ELSE '20+' END AS discount_bucket
```

Обрати внимание: `< 20`, а не `BETWEEN 10 AND 19` — иначе 19.5 попадёт не туда.

Нужна в: **q15** (корзины скидок), **q01/q05/q10** (условные агрегаты, если не используешь `FILTER`).

### `CASE` внутри агрегата

```sql
SELECT SUM(CASE WHEN status = 'returned' THEN 1 ELSE 0 END) AS returned
FROM raw.orders;
```

Работает, но `COUNT(*) FILTER (WHERE status = 'returned')` читается лучше. `FILTER` — урок 3.

---

## 5. Строки: минимум

```sql
SELECT lower('Delivered');        -- 'delivered'  ← q01: статусы в двух регистрах
SELECT upper('delivered');
SELECT trim('  Москва  ');        -- 'Москва'
SELECT length('2025-09-15');      -- 10          ← профилирование (урок 8)
SELECT 'a' || '-' || 'b';         -- 'a-b'
SELECT position('.' in '15.09.2025');  -- 3
```

`lower(status)` — обязательный приём в наших данных: 516 заказов записаны как `Delivered`.

---

## 6. Шпаргалка «функция → квест»

| Функция | Зачем | Квест |
|---|---|---|
| `to_date` | разобрать `ДД.ММ.ГГГГ` | q01, q02, q04, q05, q06, q07, q10, q13–q15, q17 |
| `::date` | каст ISO | везде |
| `to_char(..., 'YYYY-MM')` | месяц-строка | q02, q10 |
| `date_trunc('week', ...)` | понедельник недели | q05 |
| `date_trunc('month', ...)` | начало месяца | по желанию |
| `INTERVAL` | +день/+месяц | q04, q10 |
| дата − дата | разница в днях | q10, боссы |
| `generate_series` | календарь | q04 |
| `COALESCE` | NULL → 0 | q07, q13 |
| `NULLIF` | защита от /0 | q07, q09, q14 |
| `ROUND(x,2)` | округление | почти все |
| `100.0 *` | проценты | q03, q06, q09, q10, q13, q14, q15 |
| `CASE` | корзины, категории | q15, q01 |
| `lower` | регистр статусов | q01, q06, q13 |

---

## Упражнения

1. Выведи месяц (`YYYY-MM`) и число заказов за 2026 год.
2. Для 2026 года посчитай выручку по неделям (понедельник — начало недели).
3. Найди заказы, где доставка заняла больше 7 дней, и посчитай их долю.
4. Посчитай средний чек по месяцам, защитившись от деления на ноль.
5. Разложи заказы по корзинам: до 1000 ₽, 1000–9999 ₽, от 10 000 ₽.

<details><summary>Ответы</summary>

```sql
-- 1
SELECT to_char(created_at::date, 'YYYY-MM') AS month, count(*) AS orders
FROM raw.orders
WHERE created_at ~ '^\d{4}-' AND created_at >= DATE '2026-01-01'
GROUP BY 1 ORDER BY 1;

-- 2 (осторожно: берём только ISO-строки, чтобы не упасть)
SELECT date_trunc('week', created_at::date)::date AS week_start,
       ROUND(SUM(i.price * i.quantity), 2) AS revenue
FROM raw.orders o
JOIN raw.order_items i ON i.order_id = o.order_id AND i.price > 0
WHERE created_at ~ '^\d{4}-' AND created_at >= DATE '2026-01-01'
GROUP BY 1 ORDER BY 1;

-- 3
SELECT ROUND(100.0 * count(*) FILTER (WHERE delivery_days > 7) / count(*), 2) AS late_pct
FROM raw.orders;

-- 4
SELECT to_char(created_at::date, 'YYYY-MM') AS month,
       ROUND(SUM(price * quantity) / NULLIF(count(DISTINCT order_id), 0), 2) AS aov
FROM raw.orders o
JOIN raw.order_items i ON i.order_id = o.order_id
WHERE created_at ~ '^\d{4}-'
GROUP BY 1 ORDER BY 1;

-- 5
SELECT CASE WHEN price * quantity < 1000 THEN 'до 1000'
            WHEN price * quantity < 10000 THEN '1000-9999'
            ELSE 'от 10000' END AS bucket,
       count(*) AS items
FROM raw.order_items
GROUP BY 1 ORDER BY 1;
```
</details>
