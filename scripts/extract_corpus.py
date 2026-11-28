# -*- coding: utf-8 -*-
"""Извлекает текст из собранных материалов (PDF/DOCX/TXT/MD/HTML/RTF/SQL/IPYNB) в JSON."""
import os
import re
import json
import sys

ROOT = r"C:\Users\Molbert\Documents\Спидран на аналитика"
OUT = os.path.join(ROOT, "Ресерч_по_материалам", "corpus.json")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

GROUPS = {
    "01_резюме/аналитик_данных_и_BI": "resume_da_bi",
    "01_резюме/продуктовый_аналитик": "resume_pa",
    "01_резюме/системный_аналитик": "resume_sa",
    "01_резюме/смежные_DS_DE": "resume_ds_de",
    "02_тестовые_задания/SQL": "test_sql",
    "02_тестовые_задания/Excel": "test_excel",
    "02_тестовые_задания/по_компаниям": "test_company",
    "02_тестовые_задания/прочие": "test_other",
    "02_тестовые_задания/вакансии_и_описания": "vacancy",
    "03_материалы/ab_тесты_и_статистика": "mat_ab",
    "03_материалы/sql_и_бд": "mat_sql",
    "03_материалы/собеседования": "mat_interview",
    "03_материалы/системный_аналитик": "mat_sa",
    "03_материалы/карьера_и_развитие": "mat_career",
    "03_материалы/данные_и_ноутбуки": "mat_data",
}


def group_of(rel):
    rel = rel.replace("/", "\\")
    for prefix, g in GROUPS.items():
        if rel.startswith(prefix.replace("/", "\\")):
            return g
    return "other"


def pdf_text(path):
    from pypdf import PdfReader
    reader = PdfReader(path)
    parts = []
    for page in reader.pages[:80]:
        try:
            parts.append(page.extract_text() or "")
        except Exception:
            continue
    return "\n".join(parts)


def docx_text(path):
    import docx
    d = docx.Document(path)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            parts.append(" | ".join(c.text.strip() for c in row.cells))
    return "\n".join(parts)


def plain_text(path):
    raw = open(path, "rb").read()
    for enc in ("utf-8", "cp1251", "utf-16"):
        try:
            return raw.decode(enc)
        except Exception:
            continue
    return raw.decode("utf-8", errors="ignore")


def rtf_text(path):
    raw = plain_text(path)
    raw = re.sub(r"\\'([0-9a-f]{2})", lambda m: bytes([int(m.group(1), 16)]).decode("cp1251", "ignore"), raw)
    raw = re.sub(r"\\[a-zA-Z]+-?\d* ?", " ", raw)
    raw = raw.replace("{", " ").replace("}", " ")
    return re.sub(r"\s+", " ", raw)


def ipynb_text(path):
    nb = json.loads(plain_text(path))
    out = []
    for c in nb.get("cells", []):
        src = "".join(c.get("source", []))
        out.append(src)
        for o in c.get("outputs", []):
            out.append("".join(o.get("text", [])) if isinstance(o.get("text"), list) else str(o.get("text", "")))
    return "\n".join(out)


def extract(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        return pdf_text(path)
    if ext == ".docx":
        return docx_text(path)
    if ext == ".rtf":
        return rtf_text(path)
    if ext == ".ipynb":
        return ipynb_text(path)
    if ext in (".txt", ".md", ".sql", ".json", ".html", ".csv", ".yml", ".yaml", ".odt", ".drawio", ".svg"):
        return plain_text(path)
    if ext == ".xlsx":
        return ""  # отдельным проходом
    if ext == ".doc":
        raw = plain_text(path)
        return re.sub(r"[^\x20-\x7E\u0400-\u04FF\n]+", " ", raw)
    return ""


def main():
    items = []
    for base in ("01_резюме", "02_тестовые_задания", "03_материалы"):
        for dirpath, _, files in os.walk(os.path.join(ROOT, base)):
            for fn in files:
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, ROOT)
                try:
                    text = extract(full)
                except Exception as e:
                    items.append({"path": rel, "group": group_of(rel), "kind": "error",
                                  "chars": 0, "text": "", "error": str(e)})
                    continue
                text = re.sub(r"[ \t]+", " ", text)
                items.append({"path": rel, "group": group_of(rel),
                              "kind": os.path.splitext(fn)[1].lower().lstrip("."),
                              "chars": len(text), "text": text[:400000]})
    json.dump(items, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    total = sum(i["chars"] for i in items)
    empty = [i["path"] for i in items if i["chars"] < 200 and "xlsx" not in i["path"]]
    print(f"файлов: {len(items)} | символов: {total:,} | пустых/мало: {len(empty)}")
    for p in empty[:15]:
        print("  мало текста:", p)
    from collections import Counter
    c = Counter(i["group"] for i in items)
    for g, n in c.most_common():
        print(f"  {g:16} {n:3} файлов, {sum(i['chars'] for i in items if i['group']==g):>10,} символов")


if __name__ == "__main__":
    main()
