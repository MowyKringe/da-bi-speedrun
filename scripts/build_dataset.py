# -*- coding: utf-8 -*-
"""
Генератор учебного датасета «Маркетплейс Северный».
Создаёт реалистичные, но намеренно грязные данные + SQLite-базу + скрипты загрузки в PostgreSQL.

Запуск:  python scripts\build_dataset.py
Результат: папка Академия/data/
"""
import os, json, sqlite3, random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "Академия", "data")
RAW = os.path.join(OUT, "raw")
SQL = os.path.join(OUT, "sql")
for d in (OUT, RAW, SQL):
    os.makedirs(d, exist_ok=True)

rng = np.random.default_rng(20261123)
random.seed(20261123)


def parse_dt(s: pd.Series) -> pd.Series:
    """Разбирает даты двух форматов: ISO (YYYY-MM-DD) и DD.MM.YYYY. Возвращает datetime64."""
    s = s.astype(str)
    is_dd = s.str.match(r"^\d{2}\.\d{2}\.\d{4}")
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    if (~is_dd).any():
        out.loc[~is_dd] = pd.to_datetime(s[~is_dd].str.slice(0, 10), format="%Y-%m-%d", errors="coerce")
    if is_dd.any():
        out.loc[is_dd] = pd.to_datetime(s[is_dd].str.slice(0, 10), format="%d.%m.%Y", errors="coerce")
    return out

START = datetime(2025, 9, 1)
END = datetime(2026, 10, 31)
MONTHS = pd.date_range("2025-09-01", "2026-10-01", freq="MS")

CITIES = ["Москва", "Санкт-Петербург", "Екатеринбург", "Новосибирск", "Казань",
          "Нижний Новгород", "Краснодар", "Самара", "Ростов-на-Дону", "Уфа"]
CITY_P = np.array([0.30, 0.12, 0.07, 0.06, 0.06, 0.05, 0.05, 0.04, 0.04, 0.03]) / 0.82
REGION = {"Москва": "Центр", "Санкт-Петербург": "Северо-Запад", "Екатеринбург": "Урал",
          "Новосибирск": "Сибирь", "Казань": "Поволжье", "Нижний Новгород": "Поволжье",
          "Краснодар": "Юг", "Самара": "Поволжье", "Ростов-на-Дону": "Юг", "Уфа": "Поволжье"}

CHANNELS = ["organic", "paid_search", "social", "referral", "email", "blogger"]
CHANNEL_P = [0.38, 0.24, 0.14, 0.08, 0.09, 0.07]

CATS = {
    "Электроника": (12000, 45000, ["Смартфоны", "Наушники", "Ноутбуки", "Аксессуары"]),
    "Одежда": (1500, 7000, ["Верхняя одежда", "Обувь", "Джинсы", "Аксессуары"]),
    "Дом": (800, 9000, ["Посуда", "Текстиль", "Хранение", "Декор"]),
    "Красота": (400, 4500, ["Уход за лицом", "Парфюм", "Макияж", "Волосы"]),
    "Спорт": (900, 12000, ["Тренажёры", "Одежда", "Питание", "Аксессуары"]),
    "Детям": (300, 6000, ["Игрушки", "Одежда", "Коляски", "Творчество"]),
    "Зоотовары": (200, 3500, ["Корма", "Аксессуары", "Игрушки", "Уход"]),
    "Книги": (300, 1800, ["Художественная", "Бизнес", "Детская", "Учебная"]),
}
BRANDS = ["Nord", "Arctic", "Sibir", "Tundra", "Volga", "Ural", "Neva", "Ladoga", "Taiga", "Oka"]

# ---------------------------------------------------------------- продавцы
n_sellers = 60
sellers = pd.DataFrame({
    "seller_id": [f"s{i:03d}" for i in range(1, n_sellers + 1)],
    "seller_name": [f"ИП {random.choice(['Иванов','Петров','Сидоров','Кузнецов','Смирнов','Орлов','Зайцев','Морозов'])} {i:02d}" for i in range(1, n_sellers + 1)],
    "seller_region": rng.choice(CITIES, n_sellers, p=CITY_P),
    "rating": np.round(rng.normal(4.4, 0.35, n_sellers).clip(2.5, 5.0), 2),
})

# ---------------------------------------------------------------- товары
n_products = 900
prod_rows = []
for i in range(1, n_products + 1):
    cat = random.choices(list(CATS), weights=[0.18, 0.22, 0.18, 0.14, 0.10, 0.08, 0.06, 0.04])[0]
    lo, hi, subs = CATS[cat]
    price = float(round(np.exp(rng.uniform(np.log(lo), np.log(hi))), -1))
    cost = float(round(price * rng.uniform(0.55, 0.82), -1))
    prod_rows.append({
        "product_id": f"p{i:04d}",
        "title": f"{random.choice(BRANDS)} {subs[0] if i % 3 else subs[1]} {i}",
        "category": cat,
        "subcategory": random.choice(subs),
        "brand": random.choice(BRANDS),
        "price_list": price,
        "cost": cost,
        "seller_id": f"s{random.randint(1, n_sellers):03d}",
    })
products = pd.DataFrame(prod_rows)

# ---------------------------------------------------------------- пользователи
n_users = 25000
signup = pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 669, n_users), unit="D") \
         + pd.to_timedelta(rng.integers(0, 86400, n_users), unit="s")
users = pd.DataFrame({
    "user_id": [f"u{i:06d}" for i in range(1, n_users + 1)],
    "signup_ts": signup.strftime("%Y-%m-%d %H:%M:%S"),
    "city": rng.choice(CITIES, n_users, p=CITY_P),
    "age": rng.integers(18, 66, n_users).astype(float),
    "gender": rng.choice(["m", "f"], n_users, p=[0.46, 0.54]),
    "acquisition_channel": rng.choice(CHANNELS, n_users, p=CHANNEL_P),
    "device_first": rng.choice(["web", "ios", "android"], n_users, p=[0.45, 0.22, 0.33]),
    "is_test": 0,
})
users.loc[rng.choice(n_users, int(n_users * 0.01), replace=False), "is_test"] = 1
users.loc[rng.choice(n_users, int(n_users * 0.15), replace=False), "age"] = np.nan
users.loc[rng.choice(n_users, int(n_users * 0.03), replace=False), "city"] = np.nan
region_map = users["city"].map(REGION).fillna("Неизвестно")
users.insert(6, "region", region_map)

# ---------------------------------------------------------------- заказы
# сезонность: ноябрь/декабрь — пик, январь — провал, лето — спад
season = {9: 0.95, 10: 1.05, 11: 1.45, 12: 1.55, 1: 0.75, 2: 0.95, 3: 1.00,
          4: 0.95, 5: 0.90, 6: 0.85, 7: 0.80, 8: 0.90}
n_orders = 45000
months, weights = [], []
for d in pd.date_range(START, END, freq="D"):
    months.append(d)
    weights.append(season[d.month] * (1.0 + 0.0009 * (d - START).days))
weights = np.array(weights) / np.sum(weights)
order_dates = pd.to_datetime(rng.choice(months, n_orders, p=weights))
order_dates = order_dates + pd.to_timedelta(rng.integers(0, 86400, n_orders), unit="s")

user_ids = users["user_id"].to_numpy()
order_users = rng.choice(user_ids, n_orders)
statuses = rng.choice(["delivered", "cancelled", "returned", "shipped", "paid"],
                      n_orders, p=[0.78, 0.08, 0.07, 0.05, 0.02])
delivery = rng.integers(1, 12, n_orders)
promo = np.where(rng.random(n_orders) < 0.12, rng.choice(["PROMO5", "PROMO10", "FREESHIP", "WELCOME"], n_orders), "")

orders = pd.DataFrame({
    "order_id": [f"o-{100000+i}" for i in range(n_orders)],
    "user_id": order_users,
    "created_at": order_dates.strftime("%Y-%m-%d %H:%M:%S"),
    "status": statuses,
    "city": rng.choice(CITIES, n_orders, p=CITY_P),
    "delivery_days": delivery,
    "promo_code": promo,
    "channel": users.set_index("user_id").loc[order_users, "acquisition_channel"].to_numpy(),
})

# ГРЯЗЬ 1: часть дат в формате DD.MM.YYYY
bad_idx = rng.choice(n_orders, int(n_orders * 0.04), replace=False)
orders.loc[bad_idx, "created_at"] = [
    datetime.strptime(s, "%Y-%m-%d %H:%M:%S").strftime("%d.%m.%Y %H:%M")
    for s in orders.loc[bad_idx, "created_at"]
]
# ГРЯЗЬ 2: дубли строк (выгрузка из двух систем)
dup_idx = rng.choice(n_orders, 160, replace=False)
orders = pd.concat([orders, orders.loc[dup_idx]], ignore_index=True)
# ГРЯЗЬ 3: статус в разном регистре
case_idx = rng.choice(len(orders), int(len(orders) * 0.015), replace=False)
orders.loc[case_idx, "status"] = orders.loc[case_idx, "status"].str.capitalize()
# ГРЯЗЬ 4: пустой город
orders.loc[rng.choice(len(orders), int(len(orders) * 0.02), replace=False), "city"] = np.nan
# ГРЯЗЬ 5: заказы тестовых пользователей (is_test=1)
test_users = set(users.loc[users["is_test"] == 1, "user_id"])
orders = orders.sort_values("created_at").reset_index(drop=True)

# ---------------------------------------------------------------- позиции заказа
items_rows = []
for oid, price_total in zip(orders["order_id"], rng.uniform(800, 25000, len(orders))):
    k = rng.integers(1, 4)
    for _ in range(k):
        pid = f"p{random.randint(1, n_products):04d}"
        base = float(products.loc[int(pid[1:]) - 1, "price_list"])
        qty = int(rng.integers(1, 3))
        disc = float(rng.choice([0, 0, 0, 5, 10, 15, 20, 30]))
        price = round(base * (1 - disc / 100), 2)
        items_rows.append({"order_id": oid, "product_id": pid, "quantity": qty,
                           "price": price, "discount_pct": disc})
order_items = pd.DataFrame(items_rows)
# ГРЯЗЬ 6: отрицательная цена (ошибка интеграции)
neg = rng.choice(len(order_items), 40, replace=False)
order_items.loc[neg, "price"] = -order_items.loc[neg, "price"]
# ГРЯЗЬ 7: нулевое количество
order_items.loc[rng.choice(len(order_items), 25, replace=False), "quantity"] = 0

# ---------------------------------------------------------------- платежи
paid_orders = orders[orders["status"].isin(["delivered", "shipped", "paid", "returned"])]
pay_status = rng.choice(["success", "failed", "pending"], len(paid_orders), p=[0.96, 0.03, 0.01])
amount = (order_items.merge(orders[["order_id"]], on="order_id")
          .assign(sum=lambda d: d["price"] * d["quantity"])
          .groupby("order_id")["sum"].sum())
payments = pd.DataFrame({
    "payment_id": [f"pay-{i:06d}" for i in range(1, len(paid_orders) + 1)],
    "order_id": paid_orders["order_id"].to_numpy(),
    "paid_at": (parse_dt(paid_orders["created_at"]).reset_index(drop=True)
                  + pd.to_timedelta(rng.integers(1, 600, len(paid_orders)), unit="m")
                  ).dt.strftime("%Y-%m-%d %H:%M:%S"),
    "amount": [round(float(amount.get(o, 0)), 2) for o in paid_orders["order_id"]],
    "method": rng.choice(["card", "sbp", "cash"], len(paid_orders), p=[0.62, 0.33, 0.05]),
    "status": pay_status,
}).reset_index(drop=True)
# ГРЯЗЬ 8: дубли платежей
pay_dup = rng.choice(len(payments), 220, replace=False)
payments = pd.concat([payments, payments.loc[pay_dup]], ignore_index=True)

# ---------------------------------------------------------------- возвраты
ret_orders = orders[orders["status"] == "returned"]
returns = pd.DataFrame({
    "return_id": [f"r-{i:05d}" for i in range(1, len(ret_orders) + 1)],
    "order_id": ret_orders["order_id"].to_numpy(),
    "created_at": (parse_dt(ret_orders["created_at"]).reset_index(drop=True)
                   + pd.to_timedelta(rng.integers(1, 30, len(ret_orders)), unit="D")
                   ).dt.strftime("%Y-%m-%d %H:%M:%S"),
    "reason": rng.choice(["не подошёл размер", "брак", "не соответствует описанию",
                          "передумал", "долгая доставка", "Не подошел размер", "БРАК"],
                         len(ret_orders), p=[0.30, 0.18, 0.17, 0.20, 0.08, 0.04, 0.03]),
    "amount": [round(float(amount.get(o, 0)), 2) for o in ret_orders["order_id"]],
}).reset_index(drop=True)

# ---------------------------------------------------------------- сессии и события
n_sessions = 120000
sess_users = rng.choice(user_ids, n_sessions)
sess_start = pd.to_datetime(START) + pd.to_timedelta(rng.integers(0, (END - START).days * 86400, n_sessions), unit="s")
sessions = pd.DataFrame({
    "session_id": [f"s-{i:07d}" for i in range(1, n_sessions + 1)],
    "user_id": sess_users,
    "started_at": sess_start.strftime("%Y-%m-%d %H:%M:%S"),
    "platform": rng.choice(["web", "android", "ios"], n_sessions, p=[0.45, 0.33, 0.22]),
    "utm_source": rng.choice(CHANNELS + ["none"], n_sessions, p=[0.2, 0.18, 0.12, 0.07, 0.08, 0.05, 0.30]),
    "is_bot": 0,
})
bot_idx = rng.choice(n_sessions, int(n_sessions * 0.015), replace=False)
sessions.loc[bot_idx, "is_bot"] = 1

ev_rows = []
eid = 0
for sid, st, plat, bot in zip(sessions["session_id"], sess_start, sessions["platform"], sessions["is_bot"]):
    if bot == 1:
        n_ev = int(rng.integers(80, 400))
        types = ["view_item"] * n_ev
    else:
        r = rng.random()
        if r < 0.45:   types = ["view_item"]
        elif r < 0.72: types = ["view_item", "view_item"]
        elif r < 0.86: types = ["view_item", "add_to_cart"]
        elif r < 0.95: types = ["view_item", "add_to_cart", "checkout_start"]
        else:          types = ["view_item", "add_to_cart", "checkout_start", "purchase"]
    t = st
    for et in types:
        t = t + pd.Timedelta(seconds=int(rng.integers(5, 240)))
        eid += 1
        ev_rows.append((f"e-{eid:08d}", sid, et, t.strftime("%Y-%m-%d %H:%M:%S")))
events = pd.DataFrame(ev_rows, columns=["event_id", "session_id", "event_type", "ts"])

# ---------------------------------------------------------------- маркетинг
mc_rows = []
for d in pd.date_range(START, END, freq="D"):
    for ch in ["paid_search", "social", "blogger", "email"]:
        base = {"paid_search": 55000, "social": 32000, "blogger": 18000, "email": 4000}[ch]
        spend = base * season[d.month] * rng.uniform(0.75, 1.25)
        clicks = spend / rng.uniform(12, 35)
        mc_rows.append({"dt": d.strftime("%Y-%m-%d"), "channel": ch,
                        "spend": round(spend, 2), "impressions": int(clicks * rng.uniform(35, 60)),
                        "clicks": int(clicks)})
marketing = pd.DataFrame(mc_rows)

# ---------------------------------------------------------------- обращения в поддержку
n_tickets = 5000
t_start = pd.to_datetime(START) + pd.to_timedelta(rng.integers(0, (END - START).days * 86400, n_tickets), unit="s")
tickets = pd.DataFrame({
    "ticket_id": [f"t-{i:05d}" for i in range(1, n_tickets + 1)],
    "user_id": rng.choice(user_ids, n_tickets),
    "created_at": t_start.strftime("%Y-%m-%d %H:%M:%S"),
    "topic": rng.choice(["доставка", "возврат", "оплата", "качество", "приложение"],
                        n_tickets, p=[0.34, 0.22, 0.14, 0.18, 0.12]),
    "resolution_hours": np.round(rng.gamma(2.0, 6.0, n_tickets), 1),
    "csat": rng.choice([1, 2, 3, 4, 5], n_tickets, p=[0.06, 0.09, 0.18, 0.34, 0.33]),
})

# ---------------------------------------------------------------- A/B тест (февраль 2026)
feb_users = users[(pd.to_datetime(users["signup_ts"]) < "2026-02-01")]["user_id"].to_numpy()
ab_users = rng.choice(feb_users, 12000, replace=False)
group = np.where(rng.random(len(ab_users)) < 0.5, "test", "control")
experiments = pd.DataFrame({"user_id": ab_users, "experiment": "promo_feb_2026",
                            "group_name": group, "assigned_at": "2026-02-01 10:00:00"})

# ---------------------------------------------------------------- чистим «дыру» в данных (инцидент)
gap_days = pd.date_range("2026-03-10", "2026-03-16")
def drop_gap(df, col):
    d = parse_dt(df[col]).dt.normalize()
    return df[~d.isin(gap_days)].reset_index(drop=True)

orders = drop_gap(orders, "created_at")
payments = drop_gap(payments, "paid_at")
events = drop_gap(events, "ts")

# ---------------------------------------------------------------- сохраняем CSV
tables = {
    "users": users, "sellers": sellers, "products": products,
    "orders": orders, "order_items": order_items, "payments": payments,
    "returns": returns, "sessions": sessions, "events": events,
    "marketing_costs": marketing, "support_tickets": tickets, "experiments": experiments,
}
for name, df in tables.items():
    df.to_csv(os.path.join(RAW, f"{name}.csv"), index=False, encoding="utf-8-sig")

# ---------------------------------------------------------------- SQLite (отключено)
# Учебная база теперь PostgreSQL: см. scripts/build_postgres.py и папку Академия/db.
# SQLite-файл больше не создаётся, чтобы не было двух источников правды.

# ---------------------------------------------------------------- PostgreSQL
type_map = {"int64": "BIGINT", "float64": "NUMERIC(14,2)", "object": "TEXT", "bool": "BOOLEAN"}
lines = ["-- Схема для PostgreSQL. Загрузи CSVs из data/raw командой \\copy.",
         "DROP TABLE IF EXISTS experiments, support_tickets, marketing_costs, events, sessions, returns, payments, order_items, orders, products, sellers, users CASCADE;", ""]
for name, df in tables.items():
    cols = []
    for c, t in zip(df.columns, df.dtypes.astype(str)):
        cols.append(f'  "{c}" {type_map.get(t, "TEXT")}')
    lines.append(f'CREATE TABLE {name} (\n' + ",\n".join(cols) + "\n);")
    lines.append("")
with open(os.path.join(SQL, "schema_postgres.sql"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

copy_lines = ["-- Загрузка данных (psql -f load_postgres.sql из папки Академия/data)",
              "\\set ON_ERROR_STOP on"]
for name in tables:
    copy_lines.append(f"\\copy {name} FROM 'raw/{name}.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')")
with open(os.path.join(SQL, "load_postgres.sql"), "w", encoding="utf-8") as f:
    f.write("\n".join(copy_lines))

# ---------------------------------------------------------------- справочник
def human(n):
    return f"{n:,}".replace(",", " ")

meta = []
for name, df in tables.items():
    meta.append((name, len(df), ", ".join(df.columns)))
md = ["# Справочник данных «Маркетплейс Северный»", "",
      "Период: 01.09.2025 — 31.10.2026. Все суммы — в рублях.", "",
      "| Таблица | Строк | Колонки |", "|---|---|---|"]
for name, n, cols in meta:
    md.append(f"| `{name}` | {human(n)} | {cols} |")
md += ["", "## Что важно знать заранее", "",
       "- `orders.created_at` и часть других дат — текст. ~4% строк записаны в формате `ДД.ММ.ГГГГ ЧЧ:МИН`.",
       "- В `orders` есть полные дубли строк (выгрузка из двух систем).",
       "- Часть пользователей — тестовые (`users.is_test = 1`), их заказы в продакшн-метрики не входят.",
       "- В `order_items` есть отрицательные цены и нулевые количества.",
       "- В `payments` есть дубли и неуспешные платежи.",
       "- Период 10–16 марта 2026 отсутствует во всех таблицах (сбой загрузки).",
       "- В `sessions` есть боты (`is_bot = 1`), они дают всплеск событий.",
       "- `returns.reason` — свободный текст с разными регистрами и опечатками.",
       "", "## Как подключиться", "",
       "- SQLite: файл `data/shop.db`, открыть в DBeaver (драйвер SQLite) или через Python `sqlite3`.",
       "- PostgreSQL: `psql -f data/sql/schema_postgres.sql`, затем `psql -f data/sql/load_postgres.sql`.",
       "", "## Подсказка по «грязным» датам (SQLite)", "```sql",
       "CASE WHEN created_at LIKE '__.__.____%'",
       "     THEN date(substr(created_at,7,4) || '-' || substr(created_at,4,2) || '-' || substr(created_at,1,2))",
       "     ELSE date(created_at) END AS dt", "```"]
with open(os.path.join(OUT, "СПРАВОЧНИК_ДАННЫХ.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(md))

# ---------------------------------------------------------------- факты для квестов
facts = {
    "orders_rows": int(len(orders)),
    "orders_unique": int(orders["order_id"].nunique()),
    "dup_rows": int(len(orders) - orders["order_id"].nunique()),
    "test_orders": int(orders["user_id"].isin(test_users).sum()),
    "bad_date_rows": int(orders["created_at"].str.match(r"^\d{2}\.\d{2}\.\d{4}").sum()),
    "gap_days": [d.strftime("%Y-%m-%d") for d in gap_days],
    "bot_sessions": int(sessions["is_bot"].sum()),
    "pay_dups": int(len(payments) - payments["payment_id"].nunique()),
    "neg_prices": int((order_items["price"] < 0).sum()),
    "users": int(len(users)),
    "tables": list(tables),
}
with open(os.path.join(OUT, "_facts.json"), "w", encoding="utf-8") as f:
    json.dump(facts, f, ensure_ascii=False, indent=2)

print("OK. Таблиц:", len(tables), "| заказов:", len(orders), "| событий:", len(events))
print("Факты:", json.dumps(facts, ensure_ascii=False)[:400])




