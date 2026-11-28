# -*- coding: utf-8 -*-
"""Строит инфографику по собранным материалам."""
import os
import re
import json
import base64
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np

ROOT = r"C:\Users\Molbert\Documents\Спидран на аналитика"
OUT = os.path.join(ROOT, "Ресерч_по_материалам")
CH = os.path.join(OUT, "charts")
os.makedirs(CH, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.edgecolor": "#BFBFBF",
    "axes.labelcolor": "#333333",
    "text.color": "#222222",
    "xtick.color": "#555555",
    "ytick.color": "#555555",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

NAVY = "#1F3864"
BLUE = "#2E75B6"
LIGHT = "#9DC3E6"
ORANGE = "#C55A11"
SAND = "#F4B183"
GRAY = "#7F7F7F"
GREEN = "#548235"
RED = "#A61C00"

data = json.load(open(os.path.join(OUT, "corpus.json"), encoding="utf-8"))
items = [d for d in data if d["chars"] >= 300 and d["group"] != "mat_data"]


def has(text, rx):
    return bool(rx.search(text))


TOOLS = {
    "SQL": r"\bsql\b",
    "Python": r"\bpython\b|питон",
    "pandas": r"pandas",
    "PostgreSQL": r"postgre",
    "Power BI": r"power\s*bi|powerbi",
    "Tableau": r"tableau",
    "Excel": r"\bexcel\b|эксель",
    "ClickHouse": r"clickhouse",
    "Airflow": r"airflow",
    "A/B-тесты": r"a/b|а/б|ab[- ]тест|а-б тест|сплит-тест",
    "Статистика": r"статист",
    "DWH/ETL": r"\bdwh\b|витрин|хранилищ|\betl\b",
    "Git": r"\bgit\b|github|gitlab",
    "Jupyter": r"jupyter|ноутбук",
    "DataLens": r"datalens",
    "Greenplum": r"greenplum",
    "Docker": r"docker",
    "Oracle": r"\boracle\b",
    "Spark": r"\bspark\b",
    "Kafka": r"kafka",
    "BPMN": r"bpmn",
    "UML": r"\buml\b",
    "REST API": r"\brest\b|rest\s*api",
    "Postman": r"postman",
    "Swagger/OpenAPI": r"swagger|openapi",
    "Jira": r"\bjira\b",
}
TOOLS_RX = {k: re.compile(v, re.I) for k, v in TOOLS.items()}
ROLES = [("resume_da_bi", "DA / BI", 25), ("resume_pa", "Продуктовый", 8), ("resume_sa", "Системный", 33)]

role_share = {}
for g, label, n in ROLES:
    files = [d for d in items if d["group"] == g]
    role_share[label] = {t: 100 * sum(1 for f in files if has(f["text"], rx)) / len(files)
                         for t, rx in TOOLS_RX.items()}

# ---------------------------------------------------------------- 1. Хитмап ролей
order = sorted(TOOLS, key=lambda t: -(role_share["DA / BI"][t] + role_share["Продуктовый"][t] * 0.5))
order = [t for t in order if max(role_share[l][t] for _, l, _ in ROLES) >= 10][:20]

mat = np.array([[role_share[l][t] for _, l, _ in ROLES] for t in order])

fig, ax = plt.subplots(figsize=(9.5, 9))
im = ax.imshow(mat, cmap="Blues", vmin=0, vmax=100, aspect="auto")
ax.set_xticks(range(len(ROLES)))
ax.set_xticklabels([f"{l}\n(n={n})" for _, l, n in ROLES], fontsize=11)
ax.set_yticks(range(len(order)))
ax.set_yticklabels(order, fontsize=11)
for i in range(len(order)):
    for j in range(len(ROLES)):
        v = mat[i, j]
        ax.text(j, i, f"{v:.0f}%", ha="center", va="center", fontsize=10.5,
                color="white" if v > 55 else "#1F3864", fontweight="bold" if v >= 50 else "normal")
fig.suptitle("Один навык — три профессии", x=0.035, y=0.985, ha="left", fontsize=17, fontweight="bold", color=NAVY)
fig.text(0.035, 0.948, "доля резюме, где навык упомянут", fontsize=10.5, color="#666666")

ax.set_xticks(np.arange(-.5, len(ROLES), 1), minor=True)
ax.set_yticks(np.arange(-.5, len(order), 1), minor=True)
ax.grid(which="minor", color="white", linewidth=1.5)
ax.tick_params(which="minor", length=0)
for s in ax.spines.values():
    s.set_visible(False)
fig.text(0.01, 0.012, "Источник: 66 резюме из собранной подборки (DA/BI — 25, продуктовые — 8, системные — 33). "
                      "Навык засчитан, если упомянут хотя бы раз.",
         fontsize=8.5, color=GRAY)
fig.tight_layout(rect=[0, 0.03, 1, 0.925])
fig.savefig(os.path.join(CH, "01_три_стека.png"), dpi=150)
plt.close(fig)

# ---------------------------------------------------------------- 2. Топ навыков DA/BI
top = sorted(((t, role_share["DA / BI"][t]) for t in TOOLS), key=lambda x: -x[1])[:16]
top = [(t, v) for t, v in top if v > 0]

fig, ax = plt.subplots(figsize=(10.5, 7))
labels = [t for t, _ in top][::-1]
vals = [v for _, v in top][::-1]
colors = [NAVY if v >= 70 else BLUE if v >= 40 else LIGHT for v in vals]
bars = ax.barh(labels, vals, color=colors, height=0.66)
for b, v in zip(bars, vals):
    ax.text(v + 1.2, b.get_y() + b.get_height() / 2, f"{v:.0f}%", va="center", fontsize=10.5,
            color=NAVY, fontweight="bold")
ax.set_xlim(0, 112)
ax.set_xlabel("Доля резюме, где навык упомянут, %")
ax.set_title("Что пишут в резюме аналитика данных / BI-аналитика", fontsize=15, fontweight="bold",
             color=NAVY, loc="left", pad=16)
ax.axvline(50, color=ORANGE, linestyle="--", linewidth=1.2, alpha=.8)
ax.text(51.5, 0.35, "порог «обязательно»", color=ORANGE, fontsize=9,
        bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
ax.grid(axis="x", color="#E6E6E6")
ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.text(0.01, 0.012, "Источник: 25 резюме аналитиков данных и BI из подборки. "
                      "Это «предложение» рынка — то, чем кандидаты себя продают.",
         fontsize=8.5, color=GRAY)
fig.tight_layout(rect=[0, 0.03, 1, 1])
fig.savefig(os.path.join(CH, "02_навыки_DA_BI.png"), dpi=150)
plt.close(fig)

# ---------------------------------------------------------------- 3. Темы тестовых
CONCEPTS = {
    "SQL и базы данных": r"\bsql\b|select\s|join\s|group\s+by|оконн|\bwith\s+\w+\s+as|индекс",
    "Логика и кейсы": r"логик|кейс|сколько\s|найдит|объяснит|посчита(й|ть)|вероятн",
    "Статистика": r"p-value|доверительн|гипотез|распределен|дисперси|статист|цпт|корреляц",
    "A/B-тесты": r"a/b|а/б|сплит|эксперимент|контрольн(ая|ой) групп|тестов(ая|ой) групп",
    "Python / pandas": r"\bpython\b|pandas|numpy|dataframe|groupby",
    "Системный анализ": r"bpmn|\buml\b|требован|use\s*case|user\s*story|swagger|openapi|\brest\b|\bapi\b",
    "Excel и таблицы": r"\bexcel\b|эксель|сводн|впр|power\s*query|формул",
    "Продуктовые метрики": r"retention|\bltv\b|\bcac\b|воронк|когорт|\bdau\b|\bmau\b|конверси",
    "ETL / DWH": r"\betl\b|\bdwh\b|витрин|хранилищ|airflow",
    "BI и дашборды": r"power\s*bi|powerbi|tableau|дашборд|datalens|\bdax\b",
}
CRX = {k: re.compile(v, re.I) for k, v in CONCEPTS.items()}
test_files = [d for d in items if d["group"] in ("test_sql", "test_excel", "test_company", "test_other")]
topic_n = Counter()
for d in test_files:
    for k, rx in CRX.items():
        if len(rx.findall(d["text"])) >= 2:
            topic_n[k] += 1

labels = [k for k, _ in topic_n.most_common()]
vals = [topic_n[k] for k in labels]
fig, ax = plt.subplots(figsize=(10.5, 6.6))
bars = ax.barh(labels[::-1], vals[::-1], color=[ORANGE if v >= 15 else SAND for v in vals[::-1]], height=0.66)
for b, v in zip(bars, vals[::-1]):
    ax.text(v + 0.25, b.get_y() + b.get_height() / 2, str(v), va="center", fontsize=11,
            color=NAVY, fontweight="bold")
ax.set_xlim(0, max(vals) + 3)
ax.set_xlabel(f"Сколько тестовых файлов затрагивают тему (всего {len(test_files)} файлов)")
ax.set_title("Из чего состоят тестовые задания", fontsize=15, fontweight="bold", color=NAVY, loc="left", pad=16)
ax.grid(axis="x", color="#E6E6E6")
ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.text(0.01, 0.012, "Источник: 38 тестовых заданий с распознанным текстом (SQL, Excel, задания компаний, прочие). "
                      "Одно задание может относиться к нескольким темам.",
         fontsize=8.5, color=GRAY)
fig.tight_layout(rect=[0, 0.03, 1, 1])
fig.savefig(os.path.join(CH, "03_темы_тестов.png"), dpi=150)
plt.close(fig)

# ---------------------------------------------------------------- 4. Компании × темы
COMPANY_FILES = {
    "Ozon": "Ozon bank tech (1).txt",
    "Т-Банк": "Т-банк Техничка (2).pdf",
    "hh.ru": "hh_tech.txt",
    "МТС Финтех": "мтс финтех 2.txt",
    "Wildberries": "ВБ Тех часть.txt",
    "X5": "x5retail.txt",
}
THEMES = {
    "SQL / БД": r"\bsql\b|select\s|join|group\s+by|оконн|индекс|view|партици|ddl|drop",
    "Статистика": r"цпт|статист|доверительн|гипотез|распределен|критери|p-value|дисперси",
    "A/B": r"a/b|а/б|эксперимент|контрольн|тестов(ая|ой) групп|cuped|ratio-?метр",
    "Python / алгоритмы": r"\bpython\b|pandas|асимптот|алгоритм|def\s|list|dict|массив",
    "Вероятность": r"вероятн|кубик|монет|байес|рулетк",
    "Метрики / продукт": r"метрик|retention|воронк|конверси|ltv",
    "Требования / SA": r"требован|bpmn|uml|rest|api|swagger",
}
TRX = {k: re.compile(v, re.I) for k, v in THEMES.items()}
by_name = {os.path.basename(d["path"]): d for d in items}
cm = []
for comp, fn in COMPANY_FILES.items():
    d = by_name.get(fn)
    text = d["text"] if d else ""
    cm.append([len(TRX[t].findall(text)) for t in THEMES])

cm = np.array(cm, dtype=float)
norm = cm / np.maximum(cm.sum(axis=1, keepdims=True), 1) * 100

fig, ax = plt.subplots(figsize=(11.5, 5.6))
palette_t = [NAVY, BLUE, LIGHT, ORANGE, SAND, GREEN, GRAY]
names = list(COMPANY_FILES)
ypos = np.arange(len(names))[::-1]
left = np.zeros(len(names))
for j, theme in enumerate(THEMES):
    vals = norm[:, j]
    ax.barh(ypos, vals, left=left, color=palette_t[j % len(palette_t)], height=0.62, label=theme)
    for k, v in enumerate(vals):
        if v >= 11:
            ax.text(left[k] + v / 2, ypos[k], f"{v:.0f}%", ha="center", va="center",
                    color="white", fontsize=9.5, fontweight="bold")
    left += vals
ax.set_yticks(ypos)
ax.set_yticklabels(names, fontsize=11)
ax.set_xlim(0, 100)
ax.set_xlabel("Доля внимания в разборе собеса, %")
ax.set_title("Профиль технического собеса: на что тратят время", fontsize=15, fontweight="bold",
             color=NAVY, loc="left", pad=16)
ax.legend(ncol=4, frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.16))
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.text(0.01, 0.012, "Источник: 6 разборов техсобесов из подборки. Проценты — доля упоминаний темы "
                      "от всех упоминаний в документе, поэтому профили компаний сравнимы между собой.",
         fontsize=8.5, color=GRAY)
fig.tight_layout(rect=[0, 0.08, 1, 1])
fig.savefig(os.path.join(CH, "04_компании_темы.png"), dpi=150)
plt.close(fig)

# ---------------------------------------------------------------- 5. Резюме vs вакансии
resume = {"SQL": 100, "Python": 100, "pandas": 80, "PostgreSQL": 84, "Power BI": 76, "Tableau": 72,
          "Excel": 68, "ClickHouse": 68, "Airflow": 68, "A/B-тесты": 68, "Статистика": 76,
          "DWH/ETL": 84, "Git": 76}
vac = {"SQL": 47.6, "Python": 33.0, "pandas": 10.1, "PostgreSQL": 11.1, "Power BI": 22.8, "Tableau": 9.0,
       "Excel": 40.0, "ClickHouse": 9.4, "Airflow": 10.8, "A/B-тесты": 4.1, "Статистика": 14.3,
       "DWH/ETL": 12.8, "Git": 7.1}
keys = sorted(resume, key=lambda k: -resume[k])
y = np.arange(len(keys))
h = 0.38
fig, ax = plt.subplots(figsize=(11, 7))
b1 = ax.barh(y + h / 2, [resume[k] for k in keys], height=h, color=BLUE, label="В резюме кандидатов, %")
b2 = ax.barh(y - h / 2, [vac[k] for k in keys], height=h, color=SAND, label="В вакансиях hh.ru, % (ноябрь 2026)")
ax.set_yticks(y)
ax.set_yticklabels(keys)
ax.invert_yaxis()
ax.set_xlabel("%")
ax.set_xlim(0, 108)
for bars in (b1, b2):
    for b in bars:
        v = b.get_width()
        ax.text(v + 1, b.get_y() + b.get_height() / 2, f"{v:.0f}", va="center", fontsize=9, color="#333333")
ax.legend(loc="lower right", frameon=False, fontsize=10)
ax.set_title("Чем хвастаются в резюме — и как часто это реально просят", fontsize=15, fontweight="bold",
             color=NAVY, loc="left", pad=16)
ax.grid(axis="x", color="#E6E6E6")
ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.text(0.01, 0.012, "Источник: 25 резюме DA/BI («навык упомянут») и 1 009 вакансий hh.ru Москва («слово встречается в тексте»). "
                      "Это разные единицы: резюме — заявка кандидата, вакансии — нижняя граница спроса.",
         fontsize=8.5, color=GRAY)
fig.tight_layout(rect=[0, 0.03, 1, 1])
fig.savefig(os.path.join(CH, "05_резюме_vs_вакансии.png"), dpi=150)
plt.close(fig)

# ---------------------------------------------------------------- 6. Структура подборки
counts = Counter(d["group"] for d in data)
struct = {
    "Резюме": counts["resume_da_bi"] + counts["resume_pa"] + counts["resume_sa"] + counts["resume_ds_de"],
    "Тестовые задания": counts["test_sql"] + counts["test_excel"] + counts["test_company"] + counts["test_other"],
    "Вакансии": counts["vacancy"],
    "Материалы": counts["mat_ab"] + counts["mat_sql"] + counts["mat_interview"] + counts["mat_sa"] + counts["mat_career"] + counts["mat_data"],
}
fig, ax = plt.subplots(figsize=(10.5, 3.2))
left = 0
palette = [NAVY, BLUE, LIGHT, SAND]
for (k, v), c in zip(struct.items(), palette):
    ax.barh([0], [v], left=left, color=c, height=0.55)
    if v >= 40:
        ax.text(left + v / 2, 0, f"{k}\n{v}", ha="center", va="center",
                color="white" if c in (NAVY, BLUE) else NAVY, fontsize=11, fontweight="bold")
    else:
        ax.text(left + v / 2, 0.42, f"{k}\n{v}", ha="center", va="bottom", color=NAVY,
                fontsize=9.5, fontweight="bold")
    left += v
ax.set_xlim(0, left)
ax.set_ylim(-0.6, 1.15)
ax.axis("off")
ax.set_title("Из чего состоит подборка: 168 файлов", fontsize=14, fontweight="bold", color=NAVY, loc="left", pad=14)
fig.text(0.01, 0.02, "Источник: папки 01_резюме, 02_тестовые_задания, 03_материалы. "
                     "Архивы и сканы без текста в анализ не вошли.", fontsize=8.5, color=GRAY)
fig.tight_layout(rect=[0, 0.06, 1, 1])
fig.savefig(os.path.join(CH, "06_структура.png"), dpi=150)
plt.close(fig)

summary = {
    "role_share": role_share,
    "test_topics": dict(topic_n),
    "test_files": len(test_files),
    "company_matrix": {c: dict(zip(THEMES, [int(x) for x in row])) for c, row in zip(COMPANY_FILES, cm)},
    "structure": struct,
}
json.dump(summary, open(os.path.join(OUT, "charts_data.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("Готово. Графики в", CH)
for f in sorted(os.listdir(CH)):
    print("  ", f)




