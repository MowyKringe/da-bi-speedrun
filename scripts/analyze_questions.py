# -*- coding: utf-8 -*-
"""Мульти-лейбл разметка: какие темы реально встречаются в тестовых и в вопросах собеседований."""
import os
import re
import json
from collections import Counter, defaultdict

ROOT = r"C:\Users\Molbert\Documents\Спидран на аналитика"
OUT = os.path.join(ROOT, "Ресерч_по_материалам")
data = json.load(open(os.path.join(OUT, "corpus.json"), encoding="utf-8"))
items = [d for d in data if d["chars"] >= 300 and d["group"] != "mat_data"]

CONCEPTS = {
    "SQL": r"\bsql\b|select\s|join\s|group\s+by|оконн|\bcte\b|\bwith\s+\w+\s+as",
    "Excel": r"\bexcel\b|эксель|сводн|впр|power\s*query|формул",
    "Python/pandas": r"\bpython\b|pandas|numpy|dataframe|groupby",
    "Статистика": r"p-value|p\s*value|доверительн|гипотез|распределен|дисперси|статист|цпт|корреляц",
    "A/B-тесты": r"a/b|а/б|сплит|эксперимент|контрольн(ая|ой) групп|тестов(ая|ой) групп",
    "Продуктовые метрики": r"retention|\bltv\b|\bcac\b|\barpu\b|churn|воронк|когорт|юнит-эконом|\bdau\b|\bmau\b|конверси",
    "BI/дашборды": r"power\s*bi|powerbi|tableau|дашборд|datalens|визуализац|\bdax\b",
    "ETL/DWH": r"\betl\b|\bdwh\b|витрин|хранилищ|airflow|\bolap\b",
    "Системный анализ": r"bpmn|\buml\b|требован|use\s*case|user\s*story|swagger|openapi|\brest\b|\bapi\b",
    "Логика/кейсы": r"логик|кейс|сколько\s|найдит|объяснит|посчита(й|ть)",
    "Веб-аналитика": r"яндекс\s*метрик|google\s*analytics|\butm\b|веб-аналит",
}
RX = {k: re.compile(v, re.I) for k, v in CONCEPTS.items()}


def topics_of(text, min_hits=2):
    out = {}
    for k, rx in RX.items():
        n = len(rx.findall(text))
        if n >= min_hits:
            out[k] = n
    return out


test_groups = {"test_sql", "test_excel", "test_company", "test_other"}
tests = [d for d in items if d["group"] in test_groups]
tests.sort(key=lambda d: -d["chars"])

print(f"=== ТЕСТОВЫЕ ФАЙЛЫ: {len(tests)} ===")
topic_files = Counter()
for d in tests:
    tp = topics_of(d["text"])
    for k in tp:
        topic_files[k] += 1
    top = ", ".join(sorted(tp, key=tp.get, reverse=True)[:4]) or "—"
    print(f"  {d['chars']:>7}  {top:60}  {d['path'].split(chr(92))[-1][:50]}")

print("\n=== В СКОЛЬКИХ ТЕСТОВЫХ ФАЙЛАХ ВСТРЕЧАЕТСЯ ТЕМА ===")
for k, n in topic_files.most_common():
    print(f"  {k:24} {n:>3} из {len(tests)}")

iv = [d for d in items if d["group"] == "mat_interview"]
print(f"\n=== ВОПРОСЫ СОБЕСЕДОВАНИЙ: {len(iv)} файлов, {sum(d['chars'] for d in iv):,} символов ===")
conc = Counter()
for d in iv:
    for k, rx in RX.items():
        conc[k] += len(rx.findall(d["text"]))
total = sum(conc.values())
print("  доля упоминаний темы (в % от всех упоминаний концептов):")
for k, n in conc.most_common():
    print(f"  {k:24} {n:>4}  {100*n/total:5.1f}%")

print("\n=== ПРИМЕРЫ НАЙДЕННЫХ ВОПРОСОВ (по файлам) ===")
for d in iv[:4]:
    qs = re.findall(r"[A-ZА-ЯЁ][^?\n]{12,120}\?", d["text"])
    print(f"\n  --- {d['path'].split(chr(92))[-1]} ({len(qs)} вопросов) ---")
    for q in qs[:6]:
        print("   •", q.strip()[:110])

json.dump({"test_topic_files": dict(topic_files), "test_count": len(tests),
           "interview_concepts": dict(conc), "interview_total": total},
          open(os.path.join(OUT, "stats2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
