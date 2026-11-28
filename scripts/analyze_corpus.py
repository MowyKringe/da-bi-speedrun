# -*- coding: utf-8 -*-
"""Анализ собранных материалов: инструменты, темы тестовых, темы собеседований."""
import os
import re
import json
from collections import Counter, defaultdict

ROOT = r"C:\Users\Molbert\Documents\Спидран на аналитика"
OUTDIR = os.path.join(ROOT, "Ресерч_по_материалам")
CORPUS = os.path.join(OUTDIR, "corpus.json")

data = json.load(open(CORPUS, encoding="utf-8"))
# убираем шум: огромный csv и служебные
items = [d for d in data if d["chars"] >= 300 and d["group"] != "mat_data"]

GROUPS_RU = {
    "resume_da_bi": "Резюме DA/BI (25)",
    "resume_pa": "Резюме продукт (8)",
    "resume_sa": "Резюме SA (36)",
    "resume_ds_de": "Резюме DS/DE (4)",
    "test_sql": "Тесты SQL (7)",
    "test_excel": "Тесты Excel (4)",
    "test_company": "Тесты компаний (19)",
    "test_other": "Тесты прочие (21)",
    "vacancy": "Вакансии (5)",
    "mat_ab": "Материалы A/B (8)",
    "mat_sql": "Материалы SQL (3)",
    "mat_interview": "Собеседования (10)",
    "mat_sa": "Материалы SA (11)",
    "mat_career": "Карьера (5)",
}

TOOLS = {
    "SQL": r"\bsql\b",
    "Python": r"\bpython\b|питон",
    "Excel": r"\bexcel\b|эксель",
    "Power BI": r"power\s*bi|powerbi",
    "Tableau": r"tableau",
    "Qlik": r"qlik",
    "Superset": r"superset",
    "DataLens": r"datalens",
    "ClickHouse": r"clickhouse",
    "PostgreSQL": r"postgre",
    "Oracle": r"\boracle\b",
    "Greenplum": r"greenplum",
    "Airflow": r"airflow",
    "dbt": r"\bdbt\b",
    "Spark": r"\bspark\b",
    "Hadoop/Hive": r"hadoop|\bhive\b",
    "Kafka": r"kafka",
    "Docker": r"docker",
    "Git": r"\bgit\b|github|gitlab",
    "Jira": r"\bjira\b",
    "Confluence": r"confluence",
    "BPMN": r"bpmn",
    "UML": r"\buml\b",
    "REST API": r"\brest\b|rest\s*api",
    "SOAP": r"\bsoap\b",
    "Postman": r"postman",
    "Swagger/OpenAPI": r"swagger|openapi",
    "1С": r"\b1[сc]\b|1с:",
    "DAX": r"\bdax\b",
    "Power Query": r"power\s*query",
    "pandas": r"pandas",
    "Jupyter": r"jupyter|ноутбук",
    "A/B-тесты": r"a/b|а/б|ab[- ]тест|а-б тест|сплит-тест",
    "Машинное обучение": r"машинн|\bml\b|machine\s*learning",
    "Статистика": r"статист",
    "Продуктовые метрики": r"retention|\bltv\b|\bcac\b|\barpu\b|churn|воронк|когорт|юнит-эконом",
    "Метрики/конверсия": r"метрик|\bdau\b|\bmau\b|конверси",
    "DWH/витрины/ETL": r"\bdwh\b|витрин|хранилищ|\betl\b|\bolap\b",
    "Selenium/автотесты": r"selenium|автотест",
}

compiled = {k: re.compile(v, re.I) for k, v in TOOLS.items()}

def has(text, key):
    return bool(compiled[key].search(text))

# ---------------------------------------------------------------- инструменты по группам
by_group = defaultdict(list)
for d in items:
    by_group[d["group"]].append(d)

groups_order = ["resume_da_bi", "resume_pa", "resume_sa", "test_sql", "test_excel",
                "test_company", "test_other", "vacancy", "mat_interview"]

share = {}
counts = {}
for g in groups_order:
    files = by_group.get(g, [])
    if not files:
        continue
    counts[g] = len(files)
    share[g] = {t: sum(1 for f in files if has(f["text"], t)) / len(files) * 100 for t in TOOLS}

print("=== ФАЙЛОВ В ГРУППЕ ===")
for g in groups_order:
    if g in counts:
        print(f"  {GROUPS_RU.get(g,g):24} {counts[g]}")

print("\n=== ИНСТРУМЕНТЫ: % файлов, где упомянут ===")
hdr = ["резюме DA/BI", "резюме PA", "резюме SA", "тесты SQL", "тесты комп.", "тесты прочие", "собесы"]
cols = ["resume_da_bi", "resume_pa", "resume_sa", "test_sql", "test_company", "test_other", "mat_interview"]
print(f"{'инструмент':22}" + "".join(f"{h[:13]:>15}" for h in hdr))
rows = []
for t in TOOLS:
    vals = [share.get(g, {}).get(t, None) for g in cols]
    if all(v is None for v in vals):
        continue
    rows.append((t, vals))
rows.sort(key=lambda r: -(r[1][0] or 0))
for t, vals in rows:
    line = f"{t:22}"
    for v in vals:
        line += f"{'—':>15}" if v is None else f"{v:>14.0f}%"
    print(line)

# ---------------------------------------------------------------- темы тестовых
TOPICS = {
    "SQL-запросы": r"\bselect\b|\bjoin\b|group\s*by|оконн|with\s+\w+\s+as",
    "Excel/таблицы": r"сводн|впр|power\s*query|формул|excel",
    "Python/pandas": r"pandas|numpy|python|dataframe|\.groupby",
    "A/B и статистика": r"a/b|а/б|p-value|значим|гипотез|доверительн|статисти",
    "Продуктовые метрики": r"retention|\bltv\b|\bcac\b|воронк|юнит-эконом|когорт",
        "Метрики/конверсия": r"метрик|\bdau\b|\bmau\b|конверси",
    "BI/дашборд": r"дашборд|дашбор|power\s*bi|tableau|визуализ|отчёт|отчет",
    "ETL/DWH": r"\betl\b|\bdwh\b|витрин|airflow|хранилищ",
    "Системный анализ": r"требован|bpmn|uml|api|сценари|user\s*story|use\s*case|rest",
    "Логика/кейсы": r"кейс|логик|задач[аи] на|сколько|найдит|объяснит",
    "Веб-аналитика": r"яндекс\s*метрик|google\s*analytics|utm|воронк[аи] сайт",
}
TOPICS_C = {k: re.compile(v, re.I) for k, v in TOPICS.items()}

def classify(text):
    scores = {k: len(rx.findall(text)) for k, rx in TOPICS_C.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] >= 3 else "другое", scores

print("\n=== ТЕМЫ ТЕСТОВЫХ ЗАДАНИЙ (по доминирующей теме) ===")
test_groups = ["test_sql", "test_excel", "test_company", "test_other"]
topic_counts = Counter()
file_topics = []
for g in test_groups:
    for f in by_group.get(g, []):
        t, scores = classify(f["text"])
        topic_counts[t] += 1
        file_topics.append({"path": f["path"], "group": g, "topic": t, "scores": scores,
                            "chars": f["chars"]})
for f in file_topics:
    print("   ", f["topic"].ljust(22), f["path"].split("\\")[-1][:60])
print("---")
for t, n in topic_counts.most_common():
    print(f"  {t:24} {n}")

print("\n=== ТЕМЫ ВОПРОСОВ НА СОБЕСЕДОВАНИЯХ ===")
iv = by_group.get("mat_interview", []) + by_group.get("mat_sa", [])
iv_topic = Counter()
for f in iv:
    for k, rx in TOPICS_C.items():
        iv_topic[k] += len(rx.findall(f["text"]))
for t, n in iv_topic.most_common():
    print(f"  {t:24} {n}")

# ---------------------------------------------------------------- вопросы: частые паттерны
print("\n=== ЧАСТЫЕ ВОПРОСЫ (по всем материалам собеседований) ===")
all_iv = "\n".join(f["text"] for f in by_group.get("mat_interview", []))
qs = re.findall(r"[A-ZА-ЯЁ][^?\n]{15,140}\?", all_iv)
top_q = Counter(q.strip() for q in qs)
# фильтр мусора
clean = [(q, n) for q, n in top_q.most_common(200) if len(q) > 20]
for q, n in clean[:25]:
    print(f"  [{n}] {q[:120]}")

json.dump({"share": share, "counts": counts, "topics": dict(topic_counts),
           "file_topics": file_topics, "iv_topics": dict(iv_topic)},
          open(os.path.join(OUTDIR, "stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nсохранено:", os.path.join(OUTDIR, "stats.json"))

