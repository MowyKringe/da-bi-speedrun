# -*- coding: utf-8 -*-
"""Дополнительные материалы: шаблоны, боссы, стартовый ноутбук."""
import os, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "Академия")


def w(rel, text):
    path = os.path.join(A, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


w("шаблоны/шаблон_записки.md", """# Записка для [роль] · [тема] · [дата]

**Главный вывод (1 предложение).** Например: «В Q4 выручка выросла на 18%, но маржа упала на 3 п.п. из-за роста доли скидок 20%+».

## Что происходит (3–5 фактов с цифрами)

1. Факт — **цифра** — источник (какой запрос/файл).
2. Факт — **цифра** — источник.
3. Факт — **цифра** — источник.

## Почему так (гипотезы и проверка)

| Гипотеза | Как проверил | Результат |
|---|---|---|
| ... | запрос / срез | подтвердилась / нет |

## Что предлагаю (3 рекомендации)

1. **Действие** — ожидаемый эффект — кто владелец — срок.
2. ...
3. ...

## Чего я не знаю / риски

- Каких данных не хватает.
- Что может пойти не так.
""")

w("шаблоны/шаблон_дашборд_спеки.md", """# Спека дашборда: [название] · для [роль]

## Зачем
Какой вопрос человек решает утром и какое решение принимает.

## Страница 1 — «[название]»
- **Вопрос:** ...
- **Метрики:** `revenue`, `orders`, `AOV`, `...` (формула каждой)
- **Визуалы:** 3–5 (тип + что показывает)
- **Фильтры:** период, регион, ...
- **Пороги:** что считается «плохо» (например, AOV < 15 000 ₽ — красный)

## Страница 2 — «[название]»
(то же)

## Страница 3 — «[название]»
(то же)

## Что НЕ вошло и почему
1. ...
2. ...

## Как поймём, что дашборд удался
- Какое решение принимается по нему.
- Кто и как часто открывает.
""")

w("шаблоны/шаблон_отчёта.md", """# Отчёт: [период] · [компания]

## Сводка (для тех, кто читает 30 секунд)
| Метрика | Значение | Δ к прошлому периоду |
|---|---|---|
| Выручка | | |
| Заказы | | |
| AOV | | |
| Возвраты, % | | |

## Динамика по неделям
(таблица или график + 3 комментария)

## Разрезы
- Категории:
- Каналы:
- Города:

## Аномалии и объяснения
1. Что заметил → чем проверил → вывод.

## Что делать
1–3 действия.
""")

w("решения/_ШАБЛОН.sql", """-- Квест qXX. Пиши один запрос. Комментарии можно оставлять.
-- Проверка: python проверка\\check.py qXX

WITH o AS (
    SELECT *
    FROM orders
    WHERE rowid IN (SELECT MIN(rowid) FROM orders GROUP BY order_id)
)
SELECT 1;
""")

w("решения/_ШАБЛОН.py", '''# Квест qXX (Python). Нужна функция answer(conn) -> DataFrame | list | число.
# conn — соединение с data/shop.db (sqlite3).
# Проверка: python проверка\\check.py qXX

def answer(conn):
    rows = conn.execute("SELECT 1").fetchall()
    return rows
''')

w("сдачи/README.md", """# Сюда кладутся «человеческие» квесты

Формат имени: `qNN_тема.md` или папка `qNN/` для файлов проекта.

- `q08_дашборд.md` — спека дашборда
- `q12_инцидент.md` — разбор инцидента
- `q16_записка.md` — записка директору
- `q18_решения.sql` — SQL-дуэль
- `q19_тестовое.md` — тестовое Ozon-style
- `q20/` — дашборд + записка (Самокат-style)
- `q21_самооценка.md` — самооценка собеседования
- `q22_портфолио.md` — ссылка на GitHub

После того как файл готов: `python проверка\\check.py --done qNN`
""")

# ---------------------------------------------------------------- q18
w("брифы/q18_задачи.md", """# q18. SQL-дуэль: 5 задач за 45 минут

Поставь таймер. Реши в `сдачи/q18_решения.sql` (пять запросов подряд с комментариями `-- 1`, `-- 2` и т.д.).
База: `data/shop.db`. Не подглядывай в разбор, пока таймер не закончится.

---

**Задача 1 (5 минут).** Средний чек (`AOV`) по месяцам 2026 года.
Колонки: `month` (`YYYY-MM`), `aov`.

**Задача 2 (8 минут).** Топ-3 продавца по выручке за 2026 год.
Колонки: `seller_id`, `revenue`.

**Задача 3 (8 минут).** Доля заказов с промокодом по месяцам 2026 года.
Колонки: `month`, `promo_share_pct`.

**Задача 4 (10 минут).** Сколько пользователей сделали 3 и более заказов и при этом не имеют ни одного возврата.
Колонка: `users_cnt`.

**Задача 5 (14 минут).** Доля пользователей, сделавших второй заказ в течение 7 дней после первого.
Колонка: `repeat_7d_pct`.

---

**Правила:** можно использовать CTE, оконные функции, подзапросы. Нельзя — подсматривать.
Если застрял на задаче дольше 7 минут — пиши частичное решение и иди дальше.

Разбор: `брифы/q18_разбор.md` (открывай после таймера).
""")

w("брифы/q18_разбор.md", """# q18. Разбор SQL-дуэли

Ниже — рабочие варианты. Твоё решение может быть другим: важно, чтобы числа совпали.

```sql
-- 1. AOV по месяцам 2026
WITH o AS (
  SELECT order_id, CASE WHEN created_at LIKE '__.__.____%'
        THEN date(substr(created_at,7,4)||'-'||substr(created_at,4,2)||'-'||substr(created_at,1,2))
        ELSE date(created_at) END AS dt
  FROM orders
  WHERE rowid IN (SELECT MIN(rowid) FROM orders GROUP BY order_id)
)
SELECT substr(o.dt,1,7) AS month,
       ROUND(SUM(i.price*i.quantity)/COUNT(DISTINCT o.order_id), 2) AS aov
FROM o
JOIN users u ON u.user_id = o.user_id AND u.is_test = 0
JOIN order_items i ON i.order_id = o.order_id AND i.price > 0 AND i.quantity > 0
WHERE o.dt >= '2026-01-01' AND o.dt < '2026-11-01'
  AND o.status IN ('delivered','shipped','paid')
GROUP BY 1 ORDER BY 1;

-- 2. Топ-3 продавца по выручке 2026
WITH o AS (
  SELECT order_id, CASE WHEN created_at LIKE '__.__.____%'
        THEN date(substr(created_at,7,4)||'-'||substr(created_at,4,2)||'-'||substr(created_at,1,2))
        ELSE date(created_at) END AS dt
  FROM orders
  WHERE rowid IN (SELECT MIN(rowid) FROM orders GROUP BY order_id)
)
SELECT p.seller_id, ROUND(SUM(i.price*i.quantity), 2) AS revenue
FROM o
JOIN order_items i ON i.order_id = o.order_id AND i.price > 0
JOIN products p ON p.product_id = i.product_id
WHERE o.dt >= '2026-01-01' AND o.status IN ('delivered','shipped','paid')
GROUP BY 1 ORDER BY revenue DESC LIMIT 3;

-- 3. Доля заказов с промокодом
SELECT month, ROUND(100.0*SUM(CASE WHEN promo_code <> '' AND promo_code IS NOT NULL THEN 1 ELSE 0 END)/COUNT(*), 2) AS promo_share_pct
FROM (
  SELECT order_id, promo_code, substr(CASE WHEN created_at LIKE '__.__.____%'
        THEN substr(created_at,7,4)||'-'||substr(created_at,4,2)||'-'||substr(created_at,1,2)
        ELSE substr(created_at,1,10) END, 1, 7) AS month
  FROM orders WHERE rowid IN (SELECT MIN(rowid) FROM orders GROUP BY order_id)
)
WHERE month >= '2026-01'
GROUP BY 1 ORDER BY 1;

-- 4. 3+ заказа и ноль возвратов
WITH per_user AS (
  SELECT o.user_id, COUNT(DISTINCT o.order_id) AS orders_cnt
  FROM orders o
  WHERE o.rowid IN (SELECT MIN(rowid) FROM orders GROUP BY order_id)
  GROUP BY 1
),
rets AS (SELECT DISTINCT o.user_id FROM orders o JOIN returns r ON r.order_id = o.order_id)
SELECT COUNT(*) AS users_cnt
FROM per_user p LEFT JOIN rets r ON r.user_id = p.user_id
WHERE p.orders_cnt >= 3 AND r.user_id IS NULL;

-- 5. Повторный заказ в течение 7 дней
WITH o AS (
  SELECT order_id, user_id, CASE WHEN created_at LIKE '__.__.____%'
        THEN date(substr(created_at,7,4)||'-'||substr(created_at,4,2)||'-'||substr(created_at,1,2))
        ELSE date(created_at) END AS dt
  FROM orders WHERE rowid IN (SELECT MIN(rowid) FROM orders GROUP BY order_id)
),
firsts AS (SELECT user_id, MIN(dt) AS d1 FROM o GROUP BY 1),
seconds AS (SELECT user_id, MIN(dt) AS d2 FROM o GROUP BY 1 HAVING MIN(dt) > (SELECT MIN(dt) FROM o o2 WHERE o2.user_id = o.user_id))
SELECT ROUND(100.0 * SUM(CASE WHEN julianday(s.d2) - julianday(f.d1) <= 7 THEN 1 ELSE 0 END) / COUNT(*), 2) AS repeat_7d_pct
FROM firsts f LEFT JOIN seconds s ON s.user_id = f.user_id;
```

Если твои числа отличаются на 1–2% — скорее всего дело в дедупликации, тестовых пользователях или трактовке «второго заказа». Это нормально: на интервью важно объяснить, что и почему ты исключил.
""")

# ---------------------------------------------------------------- q19
w("брифы/q19_задания.md", """# q19. Тестовое Ozon-style · 90 минут

Четыре блока. Не открывай разбор раньше времени. Пиши ответы в `сдачи/q19_тестовое.md`.

## Блок A. Матстат и базы данных (12 вопросов, ~20 минут)

1. Что такое p-value? Сформулируй одним предложением.
2. Что такое ЦПТ и зачем он нужен на практике?
3. Чем медиана отличается от среднего и когда нужна каждая?
4. Что такое доверительный интервал?
5. В каких единицах измеряется дисперсия?
6. Что такое MDE?
7. Чем `RANK` отличается от `DENSE_RANK`?
8. Что вернёт `COUNT(*)` для таблицы с 100 строками, из которых 20 содержат NULL в колонке A? А `COUNT(A)`?
9. Чем `WHERE` отличается от `HAVING`?
10. Что такое нормализация? Зачем нужна?
11. Что такое индекс и почему он ускоряет запрос?
12. Почему `WHERE date(created_at) = '2026-01-01'` может тормозить?

## Блок B. Python: что выведет код (5 фрагментов, ~15 минут)

```python
# 1
x = [1, 2, 3]
y = x
y.append(4)
print(len(x))
```

```python
# 2
print(sum([i for i in range(5) if i % 2 == 0]))
```

```python
# 3
d = {}
for k in ["a", "b", "a"]:
    d[k] = d.get(k, 0) + 1
print(d)
```

```python
# 4
import pandas as pd
df = pd.DataFrame({"a": [1, 1, 2], "b": [10, 20, 30]})
print(df.groupby("a")["b"].sum().to_dict())
```

```python
# 5
def f(x, acc=None):
    if acc is None:
        acc = []
    acc.append(x)
    return acc
print(f(1), f(2))
```

## Блок C. SQL (1 задача, ~20 минут)

Найди категории, у которых в 2026 году доля возвратов выше 10%, и выведи категорию, число заказов,
число возвратов и процент возврата.

## Блок D. Аналитика по данным (1 задача, ~35 минут)

Маркетинг спрашивает: «Можно ли масштабировать канал `paid_search`?» Напиши ответ на основе данных:
динамика затрат и заказов, CAC и ROAS по месяцам, есть ли ухудшение, что бы ты проверил дополнительно.

Формат: 5–7 предложений + таблица с 3–5 цифрами. Вывод обязателен.
""")

# ---------------------------------------------------------------- q21
w("брифы/q21_вопросы.md", """# q21. Собеседование вслух · 20 вопросов

Включи диктофон. На каждый вопрос — не больше 2 минут. Потом прослушай и поставь себе балл:
**2** — ответил уверенно и по делу, **1** — с запинками или неполно, **0** — не ответил.

## SQL (1–5)
1. Чем `WHERE` отличается от `HAVING`?
2. Может ли `LEFT JOIN` вернуть меньше строк, чем в левой таблице? Почему?
3. Что делает `ROW_NUMBER() OVER (PARTITION BY x ORDER BY y)`?
4. Почему запрос с `OR` в `WHERE` может работать медленно?
5. Как найти дубликаты в таблице?

## Статистика и A/B (6–10)
6. Что такое p-value и чего оно НЕ означает?
7. Что такое мощность теста и как она связана с размером выборки?
8. Что такое peeking и почему это проблема?
9. В тесте конверсия выросла на 2%, p-value = 0,3. Твой вывод?
10. Как проверить, что группы в A/B сопоставимы?

## BI и данные (11–14)
11. Чем мера отличается от вычисляемого столбца в Power BI?
12. Что такое модель «звезда» и почему она лучше «снежинки» для отчётности?
13. Дашборд грузится 40 секунд. Что делаешь?
14. Что такое идемпотентность загрузки и зачем она нужна?

## Airflow и ETL (15–16)
15. Что такое DAG и как бы ты организовал ежедневную загрузку из API в витрину?
16. Задача упала ночью. Твои действия по шагам?

## Бизнес-кейсы (17–20)
17. DAU упал на 15% за неделю. Как будешь разбираться?
18. Конверсия в покупку упала на 10%. Твои первые три проверки?
19. Продакт просит «подтвердить, что фича работает». Что делаешь?
20. Как ты измеряешь успех дашборда?

---

**Самооценка:** сумма ≥ 30 из 40 — ты готов к интервью на junior+. 20–29 — закрывай провалы по 2–3 темам.
Меньше 20 — вернись к квестам актов I–III.
""")

# ---------------------------------------------------------------- ноутбук
def md(s):
    return {"cell_type": "markdown", "metadata": {}, "source": s.splitlines(keepends=True)}


def code(s):
    return {"cell_type": "code", "metadata": {}, "execution_count": None,
            "outputs": [], "source": s.splitlines(keepends=True)}


nb = {
    "cells": [
        md("# Знакомство с данными маркетплейса «Северный»\n\n"
           "Цель: за 30 минут понять, что в данных, где они врут и какие метрики вообще можно считать.\n\n"
           "База: `../data/shop.db` (SQLite)."),
        code("import sqlite3\nimport pandas as pd\nimport matplotlib.pyplot as plt\n\n"
             "conn = sqlite3.connect('../data/shop.db')\n"
             "pd.read_sql('SELECT name FROM sqlite_master WHERE type=\"table\"', conn)"),
        md("## 1. Размеры таблиц\n\nСразу видно, где основные данные, а где справочники."),
        code("tables = ['users','sellers','products','orders','order_items','payments','returns',"
             "'sessions','events','marketing_costs','support_tickets','experiments']\n"
             "for t in tables:\n"
             "    n = pd.read_sql(f'SELECT COUNT(*) n FROM {t}', conn)['n'][0]\n"
             "    print(f'{t:18} {n:>8}')"),
        md("## 2. Первый взгляд на заказы\n\nОбрати внимание на `created_at`: часть строк — текст другого формата."),
        code("orders = pd.read_sql('SELECT * FROM orders LIMIT 1000', conn)\norders.head()"),
        code("orders['created_at'].str.slice(0, 10).value_counts().head(10)"),
        md("## 3. Проверка «грязи»\n\nСколько дублей, сколько тестовых, сколько битых дат."),
        code("q = '''\nSELECT\n  (SELECT COUNT(*) FROM orders) AS rows_all,\n"
             "  (SELECT COUNT(DISTINCT order_id) FROM orders) AS rows_uniq,\n"
             "  (SELECT COUNT(*) FROM orders WHERE created_at LIKE '__.__.____%') AS bad_dates,\n"
             "  (SELECT COUNT(*) FROM users WHERE is_test = 1) AS test_users\n'''\npd.read_sql(q, conn)"),
        md("## 4. Первая метрика\n\nВыручка по месяцам — уже с очисткой (дубли, тестовые, формат дат)."),
        code("sql = '''\nWITH o AS (\n"
             "  SELECT order_id, user_id, status,\n"
             "         CASE WHEN created_at LIKE '__.__.____%'\n"
             "              THEN date(substr(created_at,7,4)||'-'||substr(created_at,4,2)||'-'||substr(created_at,1,2))\n"
             "              ELSE date(created_at) END AS dt\n"
             "  FROM orders WHERE rowid IN (SELECT MIN(rowid) FROM orders GROUP BY order_id)\n"
             ")\n"
             "SELECT substr(o.dt,1,7) AS month, ROUND(SUM(i.price*i.quantity),0) AS revenue\n"
             "FROM o JOIN users u ON u.user_id=o.user_id AND u.is_test=0\n"
             "JOIN order_items i ON i.order_id=o.order_id AND i.price>0 AND i.quantity>0\n"
             "WHERE o.status IN ('delivered','shipped','paid')\n"
             "GROUP BY 1 ORDER BY 1\n'''\n"
             "rev = pd.read_sql(sql, conn)\n"
             "rev"),
        code("rev.plot(x='month', y='revenue', kind='bar', figsize=(12,4), legend=False,\n"
             "        title='Выручка по месяцам, ₽');\nplt.tight_layout()"),
        md("## 5. Что дальше\n\n"
           "1. Открой `брифы/q01.md` и сдай первый квест.\n"
           "2. Дальше по карте: `python проверка\\\\check.py --map`.\n"
           "3. Свои запросы сохраняй в `решения/` — они станут портфолио."),
    ],
    "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                 "language_info": {"name": "python", "version": "3.12"}},
    "nbformat": 4,
    "nbformat_minor": 5,
}
w("ноутбуки/01_знакомство_с_данными.ipynb", json.dumps(nb, ensure_ascii=False, indent=1))

print("OK: шаблоны, боссы и ноутбук готовы")
