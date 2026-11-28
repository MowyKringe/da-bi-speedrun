# -*- coding: utf-8 -*-
"""
АКАДЕМИЯ АНАЛИТИКА — движок игры (PostgreSQL).

Команды (из папки Академия):
    python проверка\\check.py                  статус: уровень, XP, следующий квест
    python проверка\\check.py --map            карта кампании
    python проверка\\check.py q03              проверить решения\\q03.sql
    python проверка\\check.py --hint q03       подсказка (стоит -5 XP)
    python проверка\\check.py --done q08       сдать «человеческий» квест
    python проверка\\check.py --selftest       проверка эталонов (для куратора)
    python проверка\\check.py --reset          обнулить прогресс

Решение кладётся в папку решения\\:
    q01.sql  — один запрос, сохранённый из DBeaver
    q11.py   — функция answer(conn) для Python-квестов (conn — psycopg2)
"""
import os
import sys
import json
import math
import datetime as dt
import importlib.util

if os.name == "nt":
    os.system("chcp 65001 > nul")
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SOL = os.path.join(ROOT, "решения")
PROG_DIR = os.path.join(ROOT, "прогресс")
PROG = os.path.join(PROG_DIR, "progress.json")
LOG = os.path.join(PROG_DIR, "ЖУРНАЛ.md")

sys.path.insert(0, HERE)
import эталоны  # noqa: E402
from db_config import CONN, DSN_HUMAN  # noqa: E402

# ------------------------------------------------------------------ квесты
QUESTS = [
    dict(id="q01", act=1, xp=60,  type="sql",    title="Первый день: цифры за сентябрь"),
    dict(id="q02", act=1, xp=70,  type="sql",    title="Даты двух форматов: разбор по месяцам"),
    dict(id="q03", act=1, xp=70,  type="sql",    title="Кто портит статистику: тесты и боты"),
    dict(id="q04", act=1, xp=80,  type="sql",    title="Пропавшая неделя: найти дыру в данных"),
    dict(id="q05", act=2, xp=90,  type="sql",    title="Недельный отчёт за Q4 2025"),
    dict(id="q06", act=2, xp=90,  type="sql",    title="Топ-5 категорий по выручке"),
    dict(id="q07", act=2, xp=100, type="sql",    title="Отчёт для маркетинга: CAC и ROAS"),
    dict(id="q08", act=2, xp=100, type="manual", title="Спека дашборда на 3 страницы"),
    dict(id="q09", act=3, xp=100, type="sql",    title="Воронка без ботов"),
    dict(id="q10", act=3, xp=120, type="sql",    title="Когортный retention"),
    dict(id="q11", act=3, xp=130, type="py",     title="A/B-тест промокода"),
    dict(id="q12", act=3, xp=120, type="manual", title="Инцидент 12 марта: разбор"),
    dict(id="q13", act=4, xp=100, type="sql",    title="Возвраты по категориям"),
    dict(id="q14", act=4, xp=120, type="sql",    title="Юнит-экономика: LTV/CAC"),
    dict(id="q15", act=4, xp=110, type="sql",    title="Маржа и скидки"),
    dict(id="q16", act=4, xp=110, type="manual", title="Записка директору на 1 страницу"),
    dict(id="q17", act=5, xp=120, type="sql",    title="Дубли в продажах: сколько стоит ошибка"),
    dict(id="q18", act=5, xp=200, type="manual", title="БОСС: SQL-дуэль (5 задач за 45 минут)"),
    dict(id="q19", act=5, xp=250, type="manual", title="БОСС: тестовое Ozon-style (90 минут)"),
    dict(id="q20", act=5, xp=250, type="manual", title="БОСС: тестовое Самокат-style (дашборд + записка)"),
    dict(id="q21", act=5, xp=150, type="manual", title="БОСС: собеседование вслух (20 вопросов)"),
    dict(id="q22", act=5, xp=300, type="manual", title="БОСС: портфолио — проект в GitHub"),
]
BY_ID = {q["id"]: q for q in QUESTS}

ACTS = {
    1: ("АКТ I. Данные", "Тебе дали доступ к базе. Разберись, что в таблицах и где они врут."),
    2: ("АКТ II. Отчётность", "Бизнес просит цифры. Каждую неделю, каждую категорию, каждого канала."),
    3: ("АКТ III. Продукт", "Воронка, retention, эксперименты. Здесь начинается аналитика, а не отчёты."),
    4: ("АКТ IV. Бизнес", "Деньги: маржа, возвраты, юнит-экономика. Тут тебя начинают ценить."),
    5: ("АКТ V. Боссы", "Тестовые и собеседования. Проверка на реальных условиях."),
}

LEVELS = [
    (0, "Стажёр"), (100, "Стажёр+"), (250, "Младший аналитик"), (450, "Младший аналитик+"),
    (700, "Аналитик"), (1000, "Аналитик+"), (1350, "Уверенный аналитик"), (1700, "Средний аналитик"),
    (2050, "Средний аналитик+"), (2400, "Сильный мидл"), (2700, "Почти сеньор"), (3000, "Оффер!"),
]

ACHIEVEMENTS = {
    "first_blood": "Первая кровь — сдан первый квест",
    "clean_data": "Чистюля — разобрался с грязными данными",
    "sql_master": "SQL-мастер — сданы все SQL-квесты актов I–II",
    "pythonista": "Питонист — сдан A/B-квест на Python",
    "boss_down": "Босс повержен — сдан любой босс",
    "streak3": "Серия 3 дня", "streak7": "Серия 7 дней", "streak14": "Серия 14 дней",
    "night_owl": "Полуночник — сдал квест после 23:00",
    "early_bird": "Ранняя птица — сдал квест до 08:00",
    "no_hints": "Без подсказок — квест сдан с первой попытки и без hint",
}

HINTS = {
    "q01": [
        "Выручка — это SUM(price * quantity) по raw.order_items, а не COUNT(*) по orders.",
        "Дубли: DISTINCT ON (order_id) ... ORDER BY order_id. Или ROW_NUMBER() OVER (PARTITION BY order_id).",
        "Даты: CASE WHEN created_at ~ '^\\d{2}\\.\\d{2}\\.\\d{4}' THEN to_date(created_at,'DD.MM.YYYY') ELSE created_at::date END. Тестовые: users.is_test = 0. Статусы приведи к lower().",
    ],
    "q02": [
        "Посмотри, что даёт substr(created_at,1,7) — часть строк даст мусор вида '01.01.2'.",
        "Сначала нормализуй дату (CASE + to_date), потом to_char(dt,'YYYY-MM').",
        "Дедупликация: DISTINCT ON (order_id). Месяцев должно быть 14.",
    ],
    "q03": [
        "Доля тестовых — по строкам raw.orders с join на raw.users.",
        "Доля ботов — по raw.sessions, поле is_bot.",
        "Проценты: 100.0 * часть / целое, ROUND(...,2).",
    ],
    "q04": [
        "В PostgreSQL удобно generate_series(DATE '2026-03-01', DATE '2026-03-31', INTERVAL '1 day').",
        "Найди даты из generate_series, которых нет среди нормализованных дат заказов.",
        "Выведи COUNT(*) и MIN(dt) — количество и первую пропущенную дату.",
    ],
    "q05": [
        "Начало недели: date_trunc('week', dt)::date (в Postgres неделя начинается с понедельника).",
        "AOV = выручка / COUNT(DISTINCT order_id), округли до 2 знаков.",
        "Оставь только полные недели: week_start BETWEEN '2025-10-06' AND '2025-12-29'.",
    ],
    "q06": [
        "Категория в raw.products, выручка в raw.order_items.",
        "Доля — оконная функция: ROUND(100.0*revenue / SUM(revenue) OVER (), 2).",
        "Топ-5 по выручке, статусы delivered/shipped/paid за 2026.",
    ],
    "q07": [
        "Затраты — raw.marketing_costs (поле dt, канал channel), заказы — raw.orders, канал — users.acquisition_channel.",
        "CAC = spend / orders, ROAS = revenue / spend.",
        "LEFT JOIN от spend, чтобы не потерять канал без заказов. NULLIF от деления на ноль.",
    ],
    "q09": [
        "Считай DISTINCT session_id по типам событий, а не события.",
        "В Postgres удобно FILTER (WHERE event_type = 'add_to_cart').",
        "Боты исключаются: session_id NOT IN (SELECT session_id FROM raw.sessions WHERE is_bot=1).",
    ],
    "q10": [
        "Когорта = месяц первого заказа: MIN(to_char(dt,'YYYY-MM')).",
        "M1 — активность в следующем месяце: to_char(cohort::date + INTERVAL '1 month', 'YYYY-MM').",
        "COUNT(DISTINCT user_id) FILTER (WHERE ...) и процент от размера когорты.",
    ],
    "q11": [
        "Конверсия = доля пользователей группы с заказом в феврале 2026.",
        "z-тест для долей: p_pool, se = sqrt(p_pool*(1-p_pool)*(1/n1+1/n2)), z, p_value = erfc(|z|/sqrt(2)).",
        "Верни [conv_control_pct, conv_test_pct, uplift_pp, p_value] — числа, не строки.",
    ],
    "q13": [
        "База — заказы delivered и returned по категориям.",
        "Возвраты — raw.returns, категория через raw.order_items → raw.products.",
        "return_rate = возвраты / (delivered + returned) * 100.",
    ],
    "q14": [
        "ARPU = выручка / число покупателей канала.",
        "CAC = затраты канала / число покупателей.",
        "ltv_cac = ARPU / CAC, сортировка по убыванию.",
    ],
    "q15": [
        "Корзины: CASE WHEN discount_pct < 10 THEN '0-9' WHEN < 20 THEN '10-19' ELSE '20+'.",
        "Маржа = (price - cost) * quantity, cost из raw.products.",
        "Маржинальность = маржа / выручка * 100.",
    ],
    "q17": [
        "Дубли: COUNT(*) - COUNT(DISTINCT order_id) по raw.orders.",
        "Завышение = сумма позиций с join на raw.orders минус сумма с join на SELECT DISTINCT order_id.",
        "Два числа в одной строке: dup_rows, inflated_revenue.",
    ],
}

# ------------------------------------------------------------------ прогресс
def load_progress():
    if os.path.exists(PROG):
        with open(PROG, encoding="utf-8") as f:
            return json.load(f)
    return {"xp": 0, "completed": {}, "attempts": {}, "hints": {}, "streak": 0,
            "best_streak": 0, "last_day": "", "achievements": [], "history": []}


def save_progress(p):
    os.makedirs(PROG_DIR, exist_ok=True)
    with open(PROG, "w", encoding="utf-8") as f:
        json.dump(p, f, ensure_ascii=False, indent=2)


def level_of(xp):
    lvl, name = 1, LEVELS[0][1]
    for i, (t, n) in enumerate(LEVELS, start=1):
        if xp >= t:
            lvl, name = i, n
    return lvl, name


def bar(done, total, width=24):
    filled = int(round(width * done / total)) if total else 0
    return "[" + "#" * filled + "-" * (width - filled) + "]"


def next_level_gap(xp):
    for t, n in LEVELS:
        if xp < t:
            return t - xp, n
    return 0, LEVELS[-1][1]


# ------------------------------------------------------------------ подключение
def connect():
    try:
        import psycopg2
    except ImportError:
        print("Нет psycopg2. Установи: python -m pip install psycopg2-binary")
        sys.exit(1)
    try:
        return psycopg2.connect(**CONN)
    except Exception as e:
        print("\n[X] Не удалось подключиться к базе.")
        print(f"    {DSN_HUMAN}")
        print(f"    {e}")
        print("\n    Что делать: запусти базу командой")
        print("      powershell -ExecutionPolicy Bypass -File db\\start.ps1")
        print("    и проверь статус: db\\status.ps1\n")
        sys.exit(1)


# ------------------------------------------------------------------ сравнение
def canon(x):
    if x is None:
        return None
    if hasattr(x, "itertuples"):
        return [tuple(r) for r in x.itertuples(index=False, name=None)]
    if isinstance(x, (list, tuple)):
        if len(x) == 0:
            return []
        if all(isinstance(i, (list, tuple)) for i in x):
            return [tuple(i) for i in x]
        return [tuple(x)]
    return [[x]]


def _norm(v):
    import decimal
    if isinstance(v, decimal.Decimal):
        return float(v)
    if isinstance(v, (dt.date, dt.datetime)):
        return v.isoformat()[:10]
    return v


def _num(v):
    v = _norm(v)
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    return None


def close(a, b):
    a, b = _norm(a), _norm(b)
    na, nb = _num(a), _num(b)
    if na is not None and nb is not None:
        if math.isnan(na) and math.isnan(nb):
            return True
        return abs(na - nb) <= max(1e-6, 2e-3 * max(abs(na), abs(nb), 1.0))
    return str(a).strip() == str(b).strip()


def compare(exp, act):
    e, a = canon(exp), canon(act)
    if a is None:
        return False, "Пустой ответ: запрос ничего не вернул."
    if len(e) != len(a):
        return False, f"Строк: ожидалось {len(e)}, получено {len(a)}."
    if e and len(e[0]) != len(a[0]):
        return False, f"Колонок: ожидалось {len(e[0])}, получено {len(a[0])}."
    try:
        e2 = sorted(e, key=lambda r: tuple(str(x) for x in r))
        a2 = sorted(a, key=lambda r: tuple(str(x) for x in r))
    except Exception:
        e2, a2 = e, a
    for i, (re_, ra) in enumerate(zip(e2, a2), start=1):
        for j, (x, y) in enumerate(zip(re_, ra), start=1):
            if not close(x, y):
                return False, (f"Строка {i}, колонка {j}: у тебя {y!r}, а должно быть по-другому. "
                               f"Проверь фильтры и округление.")
    return True, "Совпало с эталоном."


# ------------------------------------------------------------------ запуск решения
def run_sql(conn, qid):
    path = os.path.join(SOL, f"{qid}.sql")
    if not os.path.exists(path):
        return None, f"Нет файла решения\\{qid}.sql — сохрани свой запрос из DBeaver туда."
    with open(path, encoding="utf-8-sig") as f:
        sql = f.read().strip().lstrip("\ufeff").rstrip(";")
    if not sql:
        return None, f"Файл решения\\{qid}.sql пустой."
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
            if cur.description is None:
                return None, "Запрос ничего не возвращает (нет SELECT)."
            cols = [d[0] for d in cur.description]
            rows = [tuple(r) for r in cur.fetchall()]
        return rows, None
    except Exception as ex:
        conn.rollback()
        return None, f"SQL не выполнился: {ex}".strip()


def run_py(conn, qid):
    path = os.path.join(SOL, f"{qid}.py")
    if not os.path.exists(path):
        return None, f"Нет файла решения\\{qid}.py"
    spec = importlib.util.spec_from_file_location(f"sol_{qid}", path)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception as ex:
        return None, f"Ошибка в файле: {ex}"
    fn = getattr(mod, "answer", None)
    if fn is None:
        return None, "В файле нет функции answer(conn)."
    try:
        return fn(conn), None
    except Exception as ex:
        conn.rollback()
        return None, f"Ошибка выполнения answer(): {ex}"


# ------------------------------------------------------------------ ачивки
def check_achievements(p):
    new = []
    done = set(p["completed"])

    def add(code):
        if code not in p["achievements"]:
            p["achievements"].append(code)
            new.append(code)

    if done:
        add("first_blood")
    if done & {"q02", "q04", "q17"}:
        add("clean_data")
    if {"q01", "q05", "q06", "q07"} <= done:
        add("sql_master")
    if "q11" in done:
        add("pythonista")
    if done & {"q18", "q19", "q20", "q21", "q22"}:
        add("boss_down")
    if p["streak"] >= 3:
        add("streak3")
    if p["streak"] >= 7:
        add("streak7")
    if p["streak"] >= 14:
        add("streak14")
    first_try_no_hint = [q for q in done if p["attempts"].get(q, 0) <= 1 and p["hints"].get(q, 0) == 0]
    if len(first_try_no_hint) >= 5:
        add("no_hints")
    return new


def touch_streak(p):
    today = dt.date.today().isoformat()
    last = p.get("last_day", "")
    if last == today:
        return
    if last:
        try:
            prev = dt.date.fromisoformat(last)
            p["streak"] = p["streak"] + 1 if (dt.date.today() - prev).days == 1 else 1
        except Exception:
            p["streak"] = 1
    else:
        p["streak"] = 1
    p["last_day"] = today
    p["best_streak"] = max(p.get("best_streak", 0), p["streak"])


# ------------------------------------------------------------------ вывод
def header():
    print()
    print("=" * 68)
    print("   АКАДЕМИЯ АНАЛИТИКА · PostgreSQL · маркетплейс «Северный»")
    print("=" * 68)


def show_status():
    p = load_progress()
    lvl, name = level_of(p["xp"])
    total_xp = sum(q["xp"] for q in QUESTS)
    header()
    print(f"  Уровень {lvl:>2} · {name}")
    print(f"  XP: {p['xp']} / {total_xp}   {bar(p['xp'], total_xp)}")
    gap, nxt = next_level_gap(p["xp"])
    print(f"  До следующего уровня: {gap} XP · {nxt}")
    print(f"  Квестов сдано: {len(p['completed'])} / {len(QUESTS)} · серия: {p['streak']} дн. (рекорд {p['best_streak']})")
    if p["achievements"]:
        print("  Ачивки: " + ", ".join(p["achievements"]))
    nxt_q = next((q for q in QUESTS if q["id"] not in p["completed"]), None)
    print("-" * 68)
    if nxt_q:
        print(f"  Следующий квест: {nxt_q['id']} — {nxt_q['title']} ({nxt_q['xp']} XP)")
        print(f"  Бриф: брифы\\{nxt_q['id']}.md")
    else:
        print("  Все квесты сданы. Ты готов к офферу — иди на hh.")
    print("  База: " + DSN_HUMAN)
    print("=" * 68)
    print()


def show_map():
    p = load_progress()
    header()
    for act in sorted(ACTS):
        name, desc = ACTS[act]
        print(f"\n  {name}")
        print(f"  {desc}")
        print("  " + "-" * 64)
        for q in QUESTS:
            if q["act"] != act:
                continue
            mark = "[x]" if q["id"] in p["completed"] else "[ ]"
            kind = {"sql": "SQL   ", "py": "Python", "manual": "сдать "}[q["type"]]
            print(f"   {mark} {q['id']}  {kind}  {q['xp']:>3} XP  {q['title']}")
    print()


def hint(qid):
    if qid not in BY_ID:
        print(f"Нет квеста {qid}. Список: --map")
        return
    hs = HINTS.get(qid, [])
    p = load_progress()
    if qid in p["completed"]:
        print("Квест уже сдан — подсказки не нужны.")
        return
    p["hints"][qid] = p["hints"].get(qid, 0) + 1
    save_progress(p)
    n = min(p["hints"][qid], len(hs))
    print(f"\nПодсказка {n}/{len(hs)} по {qid}:")
    for h in hs[:n]:
        print("  • " + h)
    print("\n  (-5 XP за каждую подсказку — плата за скорость)\n")


def complete(qid, silent=False):
    p = load_progress()
    q = BY_ID[qid]
    if qid not in p["completed"]:
        p["completed"][qid] = dt.datetime.now().isoformat(timespec="seconds")
        penalty = min(p["hints"].get(qid, 0) * 5, q["xp"] // 2)
        gained = q["xp"] - penalty
        p["xp"] += gained
        touch_streak(p)
        now = dt.datetime.now()
        if now.hour >= 23 or now.hour < 5:
            if "night_owl" not in p["achievements"]:
                p["achievements"].append("night_owl")
        if now.hour < 8:
            if "early_bird" not in p["achievements"]:
                p["achievements"].append("early_bird")
        new_ach = check_achievements(p)
        save_progress(p)
        lvl_before = level_of(p["xp"] - gained)[0]
        lvl_after, name_after = level_of(p["xp"])
        print(f"\n  [OK] {qid} сдан: +{gained} XP" + (" (минус за подсказки)" if penalty else ""))
        if lvl_after > lvl_before:
            print(f"\n  *** УРОВЕНЬ {lvl_after}: {name_after} ***")
        for a in new_ach:
            print(f"  [ачивка] {ACHIEVEMENTS[a]}")
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"- {dt.datetime.now():%d.%m.%Y %H:%M} · {qid} · +{gained} XP · {q['title']}\n")
    elif not silent:
        print(f"  {qid} уже сдан ранее. XP не начисляется повторно.")
    print(f"  Всего XP: {p['xp']} · уровень {level_of(p['xp'])[0]} ({level_of(p['xp'])[1]})\n")


def run_quest(qid):
    if qid not in BY_ID:
        print(f"Нет квеста {qid}. Список: --map")
        return
    q = BY_ID[qid]
    p = load_progress()
    if q["type"] == "manual":
        print(f"\n  {qid} — «человеческий» квест: {q['title']}")
        print("  Сдаётся файлом в папке сдачи\\ (отчёт, спека, записка).")
        print(f"  Когда сделал — выполни: python проверка\\check.py --done {qid}\n")
        return

    conn = connect()
    try:
        exp = эталоны.run_ref(qid, conn)
        act, err = (run_sql(conn, qid) if q["type"] == "sql" else run_py(conn, qid))
    finally:
        conn.close()

    p["attempts"][qid] = p["attempts"].get(qid, 0) + 1
    save_progress(p)

    header()
    print(f"  Квест {qid}: {q['title']} ({q['xp']} XP)")
    print("-" * 68)
    if err:
        print(f"  [X] {err}\n")
        return
    ok, msg = compare(exp, act)
    print("  Твой результат (первые 10 строк):")
    rows = canon(act) or []
    for r in rows[:10]:
        print("    " + " | ".join(str(_norm(v)) for v in r))
    if len(rows) > 10:
        print(f"    ... ещё {len(rows) - 10} строк")
    print("-" * 68)
    if ok:
        complete(qid)
    else:
        print(f"  [X] {msg}")
        print(f"  Попытка №{p['attempts'][qid]}. Подсказка: python проверка\\check.py --hint {qid}\n")


def selftest():
    print("Самопроверка эталонов...")
    conn = connect()
    bad = 0
    for q in QUESTS:
        if q["type"] == "manual":
            continue
        try:
            ref = эталоны.run_ref(q["id"], conn)
            ok, msg = compare(ref, ref)
            rows = len(canon(ref) or [])
            print(f"  {q['id']}  эталон ок, строк {rows:>2}  {'OK' if ok else 'FAIL'}")
            bad += 0 if ok else 1
        except Exception as ex:
            conn.rollback()
            print(f"  {q['id']}  ОШИБКА: {ex}")
            bad += 1
    conn.close()
    print(f"\nИтог: {'всё работает' if bad == 0 else f'проблем: {bad}'}")


def reset():
    if os.path.exists(PROG):
        os.remove(PROG)
    print("Прогресс обнулён. Уровень 1, XP 0.")


def main():
    args = sys.argv[1:]
    if not args:
        show_status()
        return
    a = args[0]
    if a in ("--map", "-m"):
        show_map()
    elif a in ("--hint", "-h") and len(args) > 1:
        hint(args[1])
    elif a in ("--done", "-d") and len(args) > 1:
        if args[1] not in BY_ID:
            print(f"Нет квеста {args[1]}")
            return
        p = load_progress()
        p["attempts"][args[1]] = p["attempts"].get(args[1], 0) + 1
        save_progress(p)
        complete(args[1])
    elif a == "--selftest":
        selftest()
    elif a == "--reset":
        reset()
    elif a.startswith("q"):
        run_quest(a)
    else:
        print("Команды: --map | --hint q01 | --done q08 | --selftest | --reset | q01")


if __name__ == "__main__":
    main()

