# Урок 10. Python для аналитика: psycopg2, pandas и A/B-тест

## Зачем Python, если есть SQL

SQL умеет достать и агрегировать. Python нужен, когда надо **посчитать то, чего нет в SQL**: статтесты,
сложные преобразования, графики, выгрузки в Excel, ML. В наших квестах Python нужен ровно один раз —
в q11, для A/B-теста. Но на собесе про него спросят, поэтому читай целиком.

## Подключение к базе

```python
import psycopg2

CONN = dict(host="127.0.0.1", port=5433, user="postgres", dbname="analytics")
conn = psycopg2.connect(**CONN)

with conn.cursor() as cur:
    cur.execute("select count(*) from raw.orders")
    print(cur.fetchall())      # [(44466,)]

conn.close()
```

Что тут важно:

- `conn` — соединение. Открыл → закрыл (`conn.close()`), иначе соединения кончатся.
- `cursor` — «ручка», через которую выполняешь запросы. `with` закрывает её автоматически.
- `execute(sql)` — выполнить. Параметры подставляй через `%s`, а не f-строками (иначе SQL-инъекция):
  ```python
  cur.execute("select * from raw.orders where order_id = %s", ("o-100500",))
  ```
- `fetchall()` — все строки, `fetchone()` — одна, `fetchmany(n)` — пачка.
- `conn.commit()` нужен только для `INSERT/UPDATE/DELETE`. Для `SELECT` не нужен.

## Какие типы возвращает psycopg2

| В базе | В Python |
|---|---|
| `text` | `str` |
| `integer` | `int` |
| `numeric` | `Decimal` (не float!) |
| `date` | `datetime.date` |
| `timestamp` | `datetime.datetime` |
| `NULL` | `None` |

`Decimal` — это чтобы деньги не теряли копейки. Для расчётов приводи: `float(x)`. Для вывода — `float` или `round`.

## pandas: таблица вместо списка кортежей

```python
import pandas as pd

df = pd.read_sql("select * from raw.orders limit 100", conn)
print(df.head())
print(df["status"].value_counts())
```

`pd.read_sql` сам превращает результат в DataFrame — удобно, когда нужен `groupby` или график.
Для одного-двух чисел проще `cursor.fetchall()`.

## Как устроен Python-квест (q11)

Проверялка импортирует твой файл `решения/q11.py`, берёт функцию `answer(conn)` и вызывает её,
передавая открытое соединение. Что вернёшь — то и сравнится с эталоном.

```python
# решения/q11.py
def answer(conn):
    with conn.cursor() as cur:
        cur.execute("select ...")
        rows = cur.fetchall()
    return [число1, число2, число3, число4]
```

Требования:

- функция называется **ровно** `answer`;
- возвращает **список из 4 чисел** в порядке `[conv_control_pct, conv_test_pct, uplift_pp, p_value]`;
- не печатает ничего лишнего (можно `print` для себя, но проверка смотрит только возврат);
- не закрывает `conn` — проверялка закроет сама.

Частая ошибка: вернуть `rows` (список кортежей) вместо списка чисел. Проверялка скажет «колонок не то».

## A/B-тест: что это и как считать

### Идея

Есть две группы пользователей: **control** (как было) и **test** (с изменением). Сравниваем метрику.
Вопрос: разница реальная или случайная?

В наших данных: `raw.experiments` (12 000 пользователей, `group_name` = control/test),
эксперимент `promo_feb_2026`, метрика — **конверсия в заказ в феврале 2026**.

### Шаг 1. Посчитать конверсию по группам

```
conv = покупатели / всего в группе
conv_pct = conv * 100
```

### Шаг 2. Понять, значима ли разница

Для долей (конверсия — это доля) используют **z-тест для двух долей**:

```
p1, p2      — конверсии в долях
n1, n2      — размеры групп
p_pool = (x1 + x2) / (n1 + n2)          # объединённая доля
se = sqrt( p_pool * (1 - p_pool) * (1/n1 + 1/n2) )
z  = (p2 - p1) / se
p_value = erfc( |z| / sqrt(2) )          # из math
```

`erfc` — функция из `math`, даёт двусторонний p-value для нормального распределения. Не надо таблиц.

### Шаг 3. Прочитать результат

- `p_value < 0.05` — разница статистически значима (с оговорками).
- `p_value >= 0.05` — **не доказано**, что есть эффект. Это не «эффекта нет», а «данных не хватило».
- `uplift_pp = (p2 - p1) * 100` — прирост в **процентных пунктах**, не в процентах.

Разница между «выросло на 10%» и «выросло на 10 п.п.» — любимая ловушка на собесе.

### Что важно помнить

- **MDE** — минимальный эффект, который тест способен заметить. Если эффект меньше MDE, тест его не увидит.
- **Мощность** (обычно 80%) — вероятность заметить эффект, если он есть.
- **Размер выборки** считается заранее, а не после.
- **Peeking** — подглядывать в результаты до конца теста нельзя, растут ложные срабатывания.
- **Ratio-метрики** (средний чек) считать сложнее, чем доли — там другая дисперсия.

## Полный скелет q11

```python
import math

def answer(conn):
    with conn.cursor() as cur:
        cur.execute("""
            WITH o AS (
                SELECT DISTINCT ON (order_id) order_id, user_id, lower(status) AS status,
                       CASE WHEN created_at ~ '^\d{2}\.\d{2}\.\d{4}'
                            THEN to_date(created_at, 'DD.MM.YYYY')
                            ELSE created_at::date END AS dt
                FROM raw.orders
                ORDER BY order_id
            ),
            feb AS (
                SELECT DISTINCT user_id FROM o
                WHERE dt BETWEEN DATE '2026-02-01' AND DATE '2026-02-28'
                  AND status IN ('delivered','shipped','paid')
            )
            SELECT e.group_name,
                   count(*) AS n,
                   count(*) FILTER (WHERE f.user_id IS NOT NULL) AS buyers
            FROM raw.experiments e
            LEFT JOIN feb f ON f.user_id = e.user_id
            WHERE e.experiment = 'promo_feb_2026'
            GROUP BY 1
        """)
        rows = cur.fetchall()

    d = {g: (n, b) for g, n, b in rows}
    n1, x1 = d["control"]
    n2, x2 = d["test"]

    p1, p2 = x1 / n1, x2 / n2
    p_pool = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p_pool * (1 - p_pool) * (1 / n1 + 1 / n2))
    z = (p2 - p1) / se if se else 0.0
    p_value = math.erfc(abs(z) / math.sqrt(2))

    return [round(p1 * 100, 2), round(p2 * 100, 2), round((p2 - p1) * 100, 2), round(p_value, 4)]
```

## Как дебажить

1. **Сначала SQL в DBeaver.** Пока запрос не даёт правильные `n` и `buyers`, в Python лезть бессмысленно.
2. Проверь, что `d` содержит обе группы: `print(d)`.
3. Проверь арифметику вручную на бумаге: `x1 / n1`.
4. Если результат «странный» — выведи промежуточные `p1, p2, se, z`.

## Ошибки, которые ты точно сделаешь

| Симптом | Причина |
|---|---|
| `TypeError: unsupported operand type(s) for /: 'Decimal' and 'int'` | забудь, что `numeric` → `Decimal`; приведи `float()` |
| Проверялка: «Колонок: ожидалось 4, получено 1» | вернул `rows` вместо чисел |
| `ZeroDivisionError` | группа пустая или `n = 0` |
| `NameError: answer is not defined` | функция названа иначе |
| Результат `0.0` везде | целочисленное деление или пустой `fetchall` |

## Как это спросят на собесе

- «Как посчитаете A/B?» → конверсии по группам, z-тест (или хи-квадрат), p-value, вывод.
- «p-value 0.2 — что скажете?» → «эффект не доказан, выборки/мощности не хватило».
- «Чем процентные пункты отличаются от процентов?» → 20% → 22% это +2 п.п. и +10% относительно.

## Упражнения

1. Выведи через psycopg2 число строк в каждой таблице.
2. Посчитай через Python конверсию в заказ по каналам привлечения за 2026 год.
3. Пересчитай q11, но с метрикой «выручка на пользователя» — что изменится в подходе?
4. Что вернёт `fetchall()`, если запрос не нашёл ни одной строки?

<details><summary>Ответы</summary>

1. ```python
   for t in ["orders","users","order_items","products","sessions","events"]:
       with conn.cursor() as cur:
           cur.execute(f"select count(*) from raw.{t}")
           print(t, cur.fetchone()[0])
   ```

2. Конверсия = доля пользователей канала с заказом. Считается через `count(DISTINCT user_id)` с заказом
   делённое на `count(DISTINCT user_id)` канала.

3. Для «выручки на пользователя» нужен t-тест для средних (или бутстрап), а не z-тест для долей:
   метрика непрерывная, дисперсия другая. Плюс выбросы.

4. Пустой список `[]`.
</details>
