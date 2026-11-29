# -*- coding: utf-8 -*-
"""
Проверка окружения: что установлено, поднята ли база, работает ли проверялка.

Запуск (из папки Академия):
    python проверка_окружения.py
"""
import os
import sys
import subprocess

if os.name == "nt":
    os.system("chcp 65001 > nul")
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "проверка"))
try:
    from db_config import CONN
except Exception:
    CONN = dict(host="127.0.0.1", port=5433, user="postgres", dbname="analytics")

OK, NO = "[+]", "[-]"
rows = []

# ---------------------------------------------------------------- python и пакеты
v = sys.version_info
rows.append((OK if v >= (3, 9) else NO, f"Python {v.major}.{v.minor}.{v.micro}", "нужен для проверялки и Python-квестов"))

for pkg in ["psycopg2", "pandas", "numpy", "matplotlib"]:
    try:
        __import__(pkg)
        rows.append((OK, pkg, "есть"))
    except Exception:
        rows.append((NO, pkg, f"python -m pip install {pkg}"))

# ---------------------------------------------------------------- приложения
def exists(*paths):
    for p in paths:
        if os.path.exists(os.path.expandvars(p)):
            return p
    return None

apps = {
    "psql": [rf"C:\Program Files\PostgreSQL\{v}\bin\psql.exe" for v in (18, 17, 16, 15)],
    "DBeaver": [r"%LOCALAPPDATA%\DBeaver\dbeaver.exe", r"C:\Program Files\DBeaver\dbeaver.exe"],
    "VS Code": [r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"],
    "Power BI Desktop": [r"C:\Program Files\Microsoft Power BI Desktop\bin\PBIDesktop.exe"],
    "Git": [r"C:\Program Files\Git\cmd\git.exe"],
}
if os.name == "nt":
    for name, paths in apps.items():
        found = exists(*paths)
        rows.append((OK if found else NO, name, found or "не найден"))
else:
    import shutil
    for name, binary in {"psql": "psql", "DBeaver": "dbeaver",
                         "VS Code": "code", "Git": "git"}.items():
        found = shutil.which(binary)
        rows.append((OK if found else NO, name, found or "не найден"))
    rows.append((NO, "Power BI Desktop", "нет версии для Linux"))

# ---------------------------------------------------------------- база
db_up = False
try:
    import socket
    s = socket.create_connection(("127.0.0.1", CONN["port"]), timeout=2)
    s.close()
    db_up = True
except Exception:
    db_up = False

_db_hint = "запусти db\\start.ps1" if os.name == "nt" else "запусти db/linux.sh start"
rows.append((OK if db_up else NO, f"PostgreSQL на порту {CONN['port']}", "работает" if db_up else _db_hint))

if db_up:
    try:
        import psycopg2
        c = psycopg2.connect(**CONN)
        cur = c.cursor()
        cur.execute("select count(*) from raw.orders")
        n_orders = cur.fetchone()[0]
        cur.execute("select count(*) from information_schema.tables where table_schema='raw'")
        n_tables = cur.fetchone()[0]
        c.close()
        rows.append((OK, f"база {CONN['dbname']}", f"{n_tables} таблиц, {n_orders} заказов"))
    except Exception as e:
        rows.append((NO, "данные в базе", f"не читаются: {e}"))

# ---------------------------------------------------------------- вывод
print()
print("=" * 74)
print("  ПРОВЕРКА ОКРУЖЕНИЯ · Академия аналитика (PostgreSQL)")
print("=" * 74)
for st, name, note in rows:
    print(f"  {st} {name:<26} {note}")
print("=" * 74)

if not db_up:
    hint = "powershell -ExecutionPolicy Bypass -File db\\start.ps1" if os.name == "nt" else "db/linux.sh start"
    print(f"  Следующий шаг: {hint}")
elif not os.path.exists(os.path.join(ROOT, "проверка", "эталоны.py")):
    print("  Нет папки проверки — проверь, что распакован весь архив Академии.")
else:
    print("  Всё готово. Открой VS Code и читай брифы/q01.md.")
print()
