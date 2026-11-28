# -*- coding: utf-8 -*-
"""Собирает Скилл-матрица_DA_BI.xlsx — рабочую матрицу навыков, план и трекер откликов."""
import xlsxwriter

OUT = r"C:\Users\Molbert\Documents\Спидран на аналитика\Скилл-матрица_DA_BI.xlsx"

wb = xlsxwriter.Workbook(OUT)
wb.set_properties({"title": "Спидран в аналитику: стек, план, отклики",
                   "subject": "DA/BI рынок РФ, ноябрь 2026",
                   "author": "market scan"})

F = {}
F["h1"] = wb.add_format({"bold": True, "font_size": 16, "font_color": "#1F3864"})
F["h2"] = wb.add_format({"bold": True, "font_size": 11, "font_color": "#FFFFFF", "bg_color": "#1F3864",
                         "align": "center", "valign": "vcenter", "text_wrap": True, "border": 1, "border_color": "#BFBFBF"})
F["cell"] = wb.add_format({"valign": "top", "text_wrap": True, "border": 1, "border_color": "#D9D9D9"})
F["cellc"] = wb.add_format({"valign": "top", "align": "center", "border": 1, "border_color": "#D9D9D9"})
F["num"] = wb.add_format({"valign": "top", "align": "center", "num_format": "0.0", "border": 1, "border_color": "#D9D9D9"})
F["int"] = wb.add_format({"valign": "top", "align": "center", "num_format": "0", "border": 1, "border_color": "#D9D9D9"})
F["bold"] = wb.add_format({"bold": True, "valign": "top", "text_wrap": True, "border": 1, "border_color": "#D9D9D9"})
F["p0"] = wb.add_format({"bold": True, "align": "center", "bg_color": "#C00000", "font_color": "#FFFFFF", "border": 1, "border_color": "#D9D9D9"})
F["p1"] = wb.add_format({"bold": True, "align": "center", "bg_color": "#ED7D31", "font_color": "#FFFFFF", "border": 1, "border_color": "#D9D9D9"})
F["p2"] = wb.add_format({"bold": True, "align": "center", "bg_color": "#FFD966", "border": 1, "border_color": "#D9D9D9"})
F["p3"] = wb.add_format({"align": "center", "bg_color": "#D9D9D9", "border": 1, "border_color": "#D9D9D9"})
F["yes"] = wb.add_format({"align": "center", "bg_color": "#E2EFDA", "border": 1, "border_color": "#D9D9D9"})
F["opt"] = wb.add_format({"align": "center", "bg_color": "#FFF2CC", "border": 1, "border_color": "#D9D9D9"})
F["no"] = wb.add_format({"align": "center", "bg_color": "#F2F2F2", "border": 1, "border_color": "#D9D9D9"})
F["note"] = wb.add_format({"italic": True, "font_color": "#595959", "text_wrap": True, "valign": "top", "border": 0})
F["kpi_lbl"] = wb.add_format({"bold": True, "bg_color": "#DEEAF6", "border": 1, "border_color": "#BFBFBF", "text_wrap": True, "valign": "vcenter"})
F["kpi_val"] = wb.add_format({"bold": True, "align": "center", "font_size": 12, "border": 1, "border_color": "#BFBFBF", "valign": "vcenter", "text_wrap": True})
F["money"] = wb.add_format({"num_format": "# ##0", "align": "center", "valign": "top", "border": 1, "border_color": "#D9D9D9"})

PRI = {"P0": F["p0"], "P1": F["p1"], "P2": F["p2"], "P3": F["p3"]}
PLAN = {"Да": F["yes"], "Опция": F["opt"], "После": F["no"]}

# ---------------------------------------------------------------- 0. Резюме
ws = wb.add_worksheet("0. Резюме")
ws.hide_gridlines(2)
ws.set_column("A:A", 3)
ws.set_column("B:B", 34)
ws.set_column("C:C", 26)
ws.set_column("D:D", 26)
ws.set_column("E:E", 34)

ws.write("B2", "Спидран в аналитику: рынок РФ, ноябрь 2026", F["h1"])
ws.write("B3", "Москва, гибрид · 4 ч/день · старт откликов 1 декабря", F["note"])

kpis = [
    ("Вакансий в Москве (hh): «аналитик данных» OR «BI-аналитик»", "1 009", "из них BI-аналитик — 242"),
    ("Без опыта", "35 (3,5%)", "вход почти закрыт"),
    ("Опыт 3–6 лет", "492 (49%)", "рынок ждёт middle"),
    ("Удалёнка в Москве", "215 (21%)", "гибрид — мейнстрим"),
    ("Junior, Москва (медиана)", "118 000 ₽", "Хабр Карьера, 04.10.2026"),
    ("Middle, Москва (медиана)", "225 000 ₽", "разрыв junior→middle +107 тыс."),
    ("Senior, Москва (медиана)", "322 000 ₽", "х2,7 к junior"),
    ("Навык №1", "SQL — 47,6% hh", "54–65% на Хабр Карьере"),
    ("BI-инструмент №1", "Power BI — 22,8%", "Tableau 9%, Qlik 3,8%"),
    ("Нужно часов до собеседований", "≈188 ч", "7 недель: 6 учебных + Airflow-модуль"),
]
r = 5
ws.write(r, 1, "Показатель", F["h2"])
ws.write(r, 2, "Значение", F["h2"])
ws.write(r, 3, "", F["h2"])
ws.merge_range(r, 3, r, 4, "Комментарий", F["h2"])
for lbl, val, note in kpis:
    r += 1
    ws.write(r, 1, lbl, F["kpi_lbl"])
    ws.write(r, 2, val, F["kpi_val"])
    ws.merge_range(r, 3, r, 4, note, F["cell"])

r += 2
ws.write(r, 1, "Рекомендация", F["h1"])
r += 1
rec = ("Идти в BI-аналитик / аналитика данных с уклоном в отчётность и дашборды (SQL + Excel + Power BI), "
       "а не в чистого Data Analyst: порог входа ниже, твой Excel и Access — прямой плюс, а Python нужен "
       "всего в трети вакансий. Портфолио собирать так, чтобы оно закрывало оба трека: дашборд (BI), "
       "SQL-кейс (DA), A/B-разбор (DA+). Целевая вилка на входе — 100–140 тыс. ₽ на руки в Москве, "
       "оффер реалистично в январе–феврале при старте откликов 1 декабря.")
ws.merge_range(r, 1, r + 3, 4, rec, F["cell"])
ws.set_row(r, 20)
ws.set_row(r + 1, 20)
ws.set_row(r + 2, 20)
ws.set_row(r + 3, 20)

# ---------------------------------------------------------------- 1. Рынок
ws = wb.add_worksheet("1. Рынок")
ws.hide_gridlines(2)
hdr = ["Показатель", "Значение", "Источник", "Комментарий"]
widths = [46, 14, 22, 52]
ws.set_column(0, 0, widths[0]); ws.set_column(1, 1, widths[1])
ws.set_column(2, 2, widths[2]); ws.set_column(3, 3, widths[3])
for c, h in enumerate(hdr):
    ws.write(0, c, h, F["h2"])
ws.freeze_panes(1, 0)

market = [
    ("hh: база (\"аналитик данных\" OR \"BI-аналитик\"), Москва", 1009, "hh.ru", "знаменатель для всех долей"),
    ("hh: \"аналитик данных\", Москва", 821, "hh.ru", "ядро рынка"),
    ("hh: \"BI-аналитик\", Москва", 242, "hh.ru", "≈29% от ядра"),
    ("hh: \"продуктовый аналитик\", Москва", 480, "hh.ru", "×2 к BI"),
    ("hh: data analyst (латиницей), Москва", 679, "hh.ru", ""),
    ("hh: \"системный аналитик\", Москва", 788, "hh.ru", "для контраста: ×3,3 к BI"),
    ("hh: вся Россия", 1735, "hh.ru", "Москва ≈ 58% рынка"),
    ("hh: Санкт-Петербург", 147, "hh.ru", "≈15% от Москвы"),
    ("hh: Москва, удалёнка", 215, "hh.ru", "21% вакансий"),
    ("hh: Москва, без опыта", 35, "hh.ru", "3,5% — вход закрыт"),
    ("hh: Москва, опыт 1–3 года", 371, "hh.ru", "37%"),
    ("hh: Москва, опыт 3–6 лет", 492, "hh.ru", "49% — самый большой сегмент"),
    ("hh: Москва, с указанной зарплатой", 238, "hh.ru", "24% — по остальным вилку не узнать"),
    ("Хабр Карьера: карточек собрано", 125, "career.habr.com", "5 страниц выдачи"),
    ("Хабр Карьера: «Можно удалённо»", 59, "career.habr.com", "47% — вдвое выше hh"),
    ("Хабр Карьера: Senior / Middle / Junior", "34 / 21 / 1", "career.habr.com", "джунов почти нет"),
    ("Хабр Карьера: с указанной зарплатой", 17, "career.habr.com", "13,6%; медиана 217,5 тыс."),
    ("Работа России: вакансий в выборке", 58, "trudvsem.ru", "41 AD + 17 BI"),
    ("Работа России: медиана Москва/МО", "137 500 ₽", "trudvsem.ru", "госсектор, вилки ниже рынка"),
    ("Работа России: медиана регионы", "81 000 ₽", "trudvsem.ru", ""),
    ("Работа России: удалёнка", 5, "trudvsem.ru", "8,6% — почти нет"),
]
for i, (name, val, src, note) in enumerate(market, start=1):
    ws.write(i, 0, name, F["cell"])
    if isinstance(val, int):
        ws.write_number(i, 1, val, F["int"])
    else:
        ws.write(i, 1, val, F["cellc"])
    ws.write(i, 2, src, F["cell"])
    ws.write(i, 3, note, F["cell"])
ws.autofilter(0, 0, len(market), 3)

# ---------------------------------------------------------------- 2. Навыки
ws = wb.add_worksheet("2. Навыки")
ws.hide_gridlines(2)
hdr = ["Навык", "Блок", "hh.ru, %", "Хабр, %", "Трудвсем, %", "Приоритет", "В план 6 нед.", "Часов",
       "Зачем работодателю", "Где учиться", "Критерий «готово»"]
widths = [20, 12, 9, 9, 11, 10, 12, 8, 40, 34, 38]
for c, w in enumerate(widths):
    ws.set_column(c, c, w)
for c, h in enumerate(hdr):
    ws.write(0, c, h, F["h2"])
ws.freeze_panes(1, 1)

skills = [
    ("SQL", "База", 47.6, 64.8, 34.5, "P0", "Да", 45, "Фильтр на входе; оконки и оптимизация спрашивают всегда",
     "sql-ex.ru, Stepik «SQL для анализа данных», StrataScratch", "20 задач без подсказок + объясняю EXPLAIN"),
    ("Excel / Power Query", "База", 40.0, None, 31.0, "P0", "Да", 12, "Отчётность, быстрые ad-hoc, «сведи 5 файлов»",
     "Power Query в Excel, Stepik", "Отчёт из 5 CSV обновляется одной кнопкой"),
    ("Power BI (+DAX)", "BI", 22.8, 10.4, 25.9, "P0", "Да", 40, "Главный BI-инструмент РФ",
     "Microsoft Learn, SQLBI (DAX Patterns)", "Дашборд 3 стр., 12+ мер, модель «звезда»"),
    ("Дашборды", "BI", 24.3, None, 20.7, "P0", "Да", 0, "Конечный продукт BI-роли", "входит в Power BI",
     "3 страницы + README с 5 выводами"),
    ("Визуализация / storytelling", "BI", 19.5, None, None, "P1", "Да", 5, "Умение показать вывод, а не картинку",
     "Storytelling with Data (Коул Нафлик)", "1 страница выводов на каждый проект"),
    ("Python", "Код", 33.0, 31.2, 24.1, "P1", "Да", 30, "Треть вакансий; обязателен в продуктовой аналитике",
     "Stepik «Python для анализа данных»", "Ноутбук: 10 метрик из сырого CSV"),
    ("pandas", "Код", 10.1, None, 17.2, "P1", "Да", 0, "Основной инструмент анализа в Python",
     "pandas docs, Kaggle Learn", "groupby/merge/pivot без гугла"),
    ("Статистика", "Метод", 14.3, None, None, "P1", "Да", 20, "Гипотезы, доверительные интервалы, p-value",
     "Stepik «Основы статистики» (Андат), OpenIntro", "Объясняю p-value человеку с улицы"),
    ("A/B-тесты", "Метод", 4.1, None, None, "P1", "Да", 0, "Финтех и e-com спрашивают почти всегда",
     "Trustworthy Online Controlled Experiments (гл. 1–5)", "Считаю MDE и размер выборки"),
    ("Продуктовые метрики", "Метод", 12.7, None, None, "P1", "Да", 5, "DA/продукт: retention, LTV, воронка",
     "Статьи про unit-экономику и retention", "Считаю воронку и когортный retention"),
    ("PostgreSQL", "БД", 11.1, 11.2, 15.5, "P1", "Да", 10, "Рынок чаще на Postgres, чем на MySQL",
     "Документация + практика на своём датасете", "Поднял БД, залил датасет, написал 15 запросов"),
    ("Git / GitHub", "Инструмент", 7.1, None, None, "P1", "Да", 5, "Портфолио и «умею работать в команде»",
     "learngitbranching.js.org", "3 репозитория с README и историей коммитов"),
    ("DWH / витрины", "Инженерия", 12.8, 5.6, 17.2, "P1", "Да", 8, "Язык команды: слои, «звезда», ETL",
     "Kimball, статьи про архитектуру DWH", "Рисую схему витрины под бизнес-вопрос"),
    ("ClickHouse", "БД", 9.4, None, 8.6, "P2", "Опция", 5, "Ритейл, адтех, маркетплейсы",
     "ClickHouse Playground", "Запрос по 1–5 млн строк"),
    ("Tableau", "BI", 9.0, None, None, "P2", "Опция", 8, "Международные компании и часть банков",
     "Tableau Public", "1 дашборд на публичном профиле"),
    ("DataLens", "BI", 4.9, None, None, "P2", "Опция", 6, "Импортозамещение: премия 20–30% к вилке",
     "Yandex Cloud docs", "Дашборд на DataLens"),
    ("Superset", "BI", 8.8, None, None, "P2", "Опция", 4, "Open-source BI в продуктовых командах", "Superset demo", "Понимаю, чем отличается от PBI"),
    ("Google Sheets", "База", 7.7, None, None, "P2", "Опция", 3, "Стартапы, маркетинг", "—", "Не обязателен"),
    ("1С", "Ниша", 15.7, 9.6, 20.7, "P2", "После", 0, "Гос/производство: учёт, а не аналитика данных",
     "не учить сейчас", "Осознанно пропускаем"),
    ("Airflow", "Инженерия", 10.8, None, None, "P2", "Да", 8, "Спросили на собеседовании: оркестрация, DAG, идемпотентность, backfill",
     "docs.apache.org/airflow (Core Concepts, Tutorial), Astronomer Academy", "Объясняю DAG и идемпотентность, есть учебный DAG в GitHub"),
    ("Spark", "BigData", 4.9, None, 13.8, "P3", "После", 0, "Senior / DE", "—", "После"),
    ("Kafka / Hadoop", "BigData", 5.2, 9.6, None, "P3", "После", 0, "DE / стриминг", "—", "После"),
    ("dbt", "Инженерия", 2.2, None, None, "P3", "После", 0, "Аналитик-инженер, зрелые DWH", "—", "После"),
    ("Машинное обучение", "ML", 6.7, None, None, "P3", "После", 0, "Плюс, не требование для DA/BI", "—", "После"),
    ("Access", "Плюс", None, None, None, "P2", "Да", 0, "Легаси-отчётность: твой реальный опыт",
     "продать в резюме", "Описан в резюме как опыт с грязными данными"),
]

for i, row in enumerate(skills, start=1):
    name, block, hh, habr, tv, pri, plan, hours, why, res, crit = row
    ws.write(i, 0, name, F["bold"])
    ws.write(i, 1, block, F["cellc"])
    for col, val in ((2, hh), (3, habr), (4, tv)):
        if val is None:
            ws.write(i, col, "—", F["cellc"])
        else:
            ws.write_number(i, col, val, F["num"])
    ws.write(i, 5, pri, PRI[pri])
    ws.write(i, 6, plan, PLAN[plan])
    ws.write_number(i, 7, hours, F["int"])
    ws.write(i, 8, why, F["cell"])
    ws.write(i, 9, res, F["cell"])
    ws.write(i, 10, crit, F["cell"])
ws.autofilter(0, 0, len(skills), 10)

last = len(skills) + 2
ws.write(last, 0, "Итого в план (колонка «Да»)", F["bold"])
ws.write_formula(last, 7, '=SUMIF(G2:G%d,"Да",H2:H%d)' % (len(skills) + 1, len(skills) + 1), F["int"], 188)
ws.write(last, 8, "≈165 ч ≈ 6 недель по 28 ч. Остальные часы — опции после выхода на работу.", F["note"])

# ---------------------------------------------------------------- 3. План
ws = wb.add_worksheet("3. План 6 недель")
ws.hide_gridlines(2)
hdr = ["Неделя", "Часы", "Тема", "Что делаю", "Артефакт на выходе", "Чек-контроль"]
widths = [12, 8, 26, 62, 40, 32]
for c, w in enumerate(widths):
    ws.set_column(c, c, w)
for c, h in enumerate(hdr):
    ws.write(0, c, h, F["h2"])
ws.freeze_panes(1, 0)

plan = [
    ("0", 12, "Резюме и старт", "Резюме на hh и Хабр Карьере, GitHub, установка PostgreSQL/DBeaver/Power BI/VS Code, 20 откликов, список 30 целевых компаний",
     "Резюме v1, аккаунты, окружение готово", "Отправлено 20 откликов"),
    ("1", 28, "SQL", "SELECT/JOIN/GROUP BY → CTE → оконные функции; PostgreSQL, EXPLAIN, индексы; 15 задач",
     "Репозиторий sql-practice: 15 задач с комментариями", "Пишу запрос с оконкой без подсказок"),
    ("2", 28, "Power Query + модель", "Power Query (unpivot, merge), Power Pivot, «звезда»; Git; старт проекта №1",
     "Проект №1 в работе, репозиторий оформлен", "Отчёт из 5 CSV обновляется кнопкой"),
    ("3", 28, "Power BI / DAX", "CALCULATE, time intelligence, RANKX; модель и связи; визуализация и дизайн",
     "Проект №1 готов: 3 страницы, 12+ мер, README", "Дашборд отвечает на 5 бизнес-вопросов"),
    ("4", 28, "SQL-кейс + Python", "Проект №2: воронка, retention, когорты, top-N; pandas: чтение, очистка, groupby, merge",
     "Проект №2 готов", "3 SQL-задачи на время за 30 минут"),
    ("5", 28, "Python + статистика + A/B", "pandas до «10 метрик из CSV», matplotlib; гипотезы, t-test, интервалы; проект №3",
     "Проект №3 готов", "Объясняю p-value и MDE"),
    ("6", 28, "Упаковка и собеседования", "Портфолио, резюме v2; мок-интервью (20 SQL, 10 статистика, 10 BI, 5 кейсов); 80 откликов",
     "3 проекта, резюме v2, 150+ откликов суммарно", "Мок-интервью на 70%+"),
    ("7–10", 20, "Цикл интервью", "Интервью → разбор провалов → точечная добивка; продолжать отклики",
     "Оффер", "Первый оффер на 6–10-й неделе откликов"),
]
for i, row in enumerate(plan, start=1):
    for c, val in enumerate(row):
        if c == 1:
            ws.write_number(i, c, val, F["int"])
        else:
            ws.write(i, c, val, F["cell"] if c >= 2 else F["bold"])
ws.autofilter(0, 0, len(plan), 5)

# ---------------------------------------------------------------- 4. Зарплаты
ws = wb.add_worksheet("4. Зарплаты")
ws.hide_gridlines(2)
hdr = ["Грейд / сегмент", "Москва, ₽", "РФ, ₽", "Удалёнка, ₽", "Источник", "Комментарий"]
widths = [28, 16, 16, 16, 30, 44]
for c, w in enumerate(widths):
    ws.set_column(c, c, w)
for c, h in enumerate(hdr):
    ws.write(0, c, h, F["h2"])
ws.freeze_panes(1, 0)

sal = [
    ("Junior (медиана)", 118000, 106000, 100000, "Хабр Карьера, 04.10.2026", "на входе по вакансиям чаще 100–130 тыс."),
    ("Middle (медиана)", 225000, 188000, 178000, "Хабр Карьера, 04.10.2026", "Getmatch Q3 2026: middle ≈ 200 тыс."),
    ("Senior (медиана)", 322000, 288000, 280000, "Хабр Карьера, 04.10.2026", "Getmatch Q3 2026: senior ≈ 275 тыс."),
    ("Все грейды", None, 171000, 170000, "Хабр Карьера, 04.10.2026", "медиана по 1 095 анкет"),
    ("По вакансиям (медиана)", 152500, 124300, None, "«Простая аналитика», 09.2026 (hh)", "P25 79 100 / P75 169 500, gross"),
    ("BI-аналитик, junior", "100–160 тыс.", None, None, "Checkroi, 16.09.2026", ""),
    ("BI-аналитик, middle", "170–280 тыс.", None, None, "Checkroi, 16.09.2026", "финтех/маркетплейсы — от 250 тыс."),
    ("BI-аналитик, senior", "280–420 тыс.", None, None, "Checkroi, 16.09.2026", "с российским BI-стеком — до 500 тыс."),
    ("Госсектор (Работа России)", 137500, 81000, None, "trudvsem.ru, 11.2026", "медиана по 58 вакансиям выборки"),
]
for i, (name, m, rf, rem, src, note) in enumerate(sal, start=1):
    ws.write(i, 0, name, F["bold"])
    for col, val in ((1, m), (2, rf), (3, rem)):
        if val is None:
            ws.write(i, col, "—", F["cellc"])
        elif isinstance(val, int):
            ws.write_number(i, col, val, F["money"])
        else:
            ws.write(i, col, val, F["cellc"])
    ws.write(i, 4, src, F["cell"])
    ws.write(i, 5, note, F["cell"])

r = len(sal) + 3
ws.write(r, 0, "Отрасли (middle / senior), тыс. ₽", F["bold"])
ind = [
    ("Банки / финтех", "110–140 / 220–300"),
    ("IT-продукт / телеком", "120–150 / 250–350"),
    ("E-com / маркетплейсы", "110–140 / 200–260"),
    ("Ритейл офлайн", "90–120 / 180–250"),
    ("Госсектор", "70–100 / 150–180"),
]
for i, (name, val) in enumerate(ind, start=1):
    ws.write(r + i, 0, name, F["cell"])
    ws.merge_range(r + i, 1, r + i, 2, val, F["cellc"])

# ---------------------------------------------------------------- 5. Отклики
ws = wb.add_worksheet("5. Трекер откликов")
ws.hide_gridlines(2)
hdr = ["Дата", "Компания", "Вакансия", "Источник", "Стек в требованиях", "Ссылка", "Статус", "Фидбек / что спросили"]
widths = [12, 24, 34, 14, 34, 34, 16, 46]
for c, w in enumerate(widths):
    ws.set_column(c, c, w)
for c, h in enumerate(hdr):
    ws.write(0, c, h, F["h2"])
ws.freeze_panes(1, 0)

sample = [
    ("01.12.2026", "Сбер (Старт карьеры)", "Аналитик данных, стажёр", "hh.ru", "SQL, Excel, BI", "", "Отправлен", ""),
    ("01.12.2026", "Ozon (Start)", "Младший аналитик данных", "hh.ru", "SQL, Python, дашборды", "", "Отправлен", ""),
    ("02.12.2026", "МТС Банк", "Аналитик данных", "Хабр Карьера", "SQL, BI, Python", "", "Интервью", "спросили оконки и как считал бы retention"),
]
for i, row in enumerate(sample, start=1):
    for c, val in enumerate(row):
        ws.write(i, c, val, F["cell"])

dv = ws.data_validation("G2:G300", {
    "validate": "list",
    "source": ["Отправлен", "Просмотрен", "Интервью", "Тестовое", "Отказ", "Оффер"],
})
ws.write(len(sample) + 2, 0, "Статусы: Отправлен / Просмотрен / Интервью / Тестовое / Отказ / Оффер. "
                              "Через 30 откликов посмотри, куда не зовут, — это и есть учебный план.", F["note"])

# ---------------------------------------------------------------- 6. Вопросы
ws = wb.add_worksheet("6. Вопросы")
ws.hide_gridlines(2)
hdr = ["Блок", "Вопрос / задача", "Что проверяют", "Мой статус"]
for c, w in enumerate([14, 62, 44, 16]):
    ws.set_column(c, c, w)
for c, h in enumerate(hdr):
    ws.write(0, c, h, F["h2"])
ws.freeze_panes(1, 0)

questions = [
    ("SQL", "В чём разница между WHERE и HAVING?", "порядок выполнения, агрегаты"),
    ("SQL", "Найти клиентов, которые покупают Gel, но не покупают Soap", "анти-джойн, NOT IN + NULL"),
    ("SQL", "Поменять таблицы в LEFT JOIN местами — изменится ли результат? Когда условие из WHERE можно перенести в ON?", "логика соединений"),
    ("SQL", "Сколько строк вернёт FULL JOIN 10 × 100? users(100) LEFT JOIN orders(120) JOIN products(150)?", "размножение строк"),
    ("SQL", "Пользователи, купившие товар 1 и 3, но не 2", "HAVING, подзапросы"),
    ("SQL", "Среднее число дней между 1-м и 2-м заказом", "окна, datediff"),
    ("SQL", "Доля игроков, зашедших на следующий день после первого входа", "retention, self-join"),
    ("SQL", "Состояние товара на 2022-06-01 (история цен)", "версионность, SCD"),
    ("SQL", "Начало и конец пропусков в последовательности 1..100 при длине > k", "gaps and islands, LAG/LEAD"),
    ("SQL", "Чем RANK отличается от ROW_NUMBER и DENSE_RANK?", "оконные функции"),
    ("SQL", "Почему WHERE tran_time::date тормозит? Как посчитать последние 30 дней?", "sargability, индексы"),
    ("Статистика", "Что такое p-value? (ловушка: это не вероятность гипотезы)", "понимание, а не заучивание"),
    ("Статистика", "Что такое ЦПТ? Параметры нормального распределения? Среднее/мода/медиана у экспоненциального?", "база теорвера"),
    ("Статистика", "Какой критерий для проверки Retention_7_day в A/B?", "z-тест/хи-квадрат для долей"),
    ("Статистика", "MDE 3%, а прокрасилось 1,5% — чему верить?", "мощность vs эффект"),
    ("Статистика", "Размер выборки, MDE, мощность 80%, peeking, множественные сравнения, CUPED, AA-тест", "middle-уровень A/B"),
    ("Статистика", "Тест в маленьком городе дал эффект в разы — раскатываем на страну?", "репрезентативность"),
    ("Python", "Что выведет: groupby().sum(), apply(axis=1), try/except/finally, мутация списка", "чтение кода"),
    ("Python", "Чем Series отличается от DataFrame? Как посмотреть распределение?", "pandas-база"),
    ("Python", "Merge + groupby: имя, фамилия и количество проданных пылесосов", "pandas-практика"),
    ("Python", "Клиенты без заказов (anti-join), merge(indicator=True), топ-2 менеджера в регионе, merge_asof", "типовые задачи Т-Банка"),
    ("BI", "Чем мера отличается от вычисляемого столбца? Чем DAX отличается от M?", "вопрос №1 на BI"),
    ("BI", "Star schema или snowflake? Зачем dim_date? Что такое SCD Type 2?", "моделирование"),
    ("BI", "Дашборд тормозит — что делаешь?", "debug, предагрегация, кэш"),
    ("BI", "Как сделать RLS для регионального менеджера?", "безопасность на датасете"),
    ("BI", "Какие ошибки в этом дашборде? Какой тип визуализации выбрать?", "критика визуализации"),
    ("Tableau", "Dimension vs measure? LOD FIXED/INCLUDE/EXCLUDE? Чем LOD отличается от table calculation?", "LOD"),
    ("Кейс", "DAU/retention упал на 15–20% за неделю — как разбираться?", "структура мышления"),
    ("Кейс", "Конверсия в покупку упала на 10–15% — твои действия?", "декомпозиция метрики"),
    ("Кейс", "Придумай метрики для лифтовой системы и как собрать данные", "продуктовое мышление"),
    ("Кейс", "Как измерить эффективность фичи, если A/B провести нельзя?", "diff-in-diff, pre-post"),
    ("Кейс", "Продакт просит «показать, что фича работает», бизнес хочет запуск без теста — что делать?", "этика, аргументация"),
    ("Airflow", "Что такое DAG и чем отличается от cron-скрипта?", "оркестрация: зависимости, ретраи, логи, backfill"),
    ("Airflow", "Как бы ты организовал ежедневную загрузку из API в витрину?", "структура пайплайна: extract → validate → load → notify"),
    ("Airflow", "Что такое идемпотентность и как её обеспечить при перезапуске за дату?", "delete-insert по партиции, upsert"),
    ("Airflow", "Что такое XCom, sensor, backfill, catchup?", "терминология без воды"),
    ("Airflow", "Что делаешь, если задача упала ночью?", "лог таска, ретраи, алерт, разбор причины"),
    ("DWH", "Чем ETL отличается от ELT? Что такое витрина и слои DWH?", "понимание контура данных"),
]
for i, (block, q, what) in enumerate(questions, start=1):
    ws.write(i, 0, block, F["cellc"])
    ws.write(i, 1, q, F["cell"])
    ws.write(i, 2, what, F["cell"])
    ws.write(i, 3, "", F["cellc"])

ws.data_validation("D2:D200", {
    "validate": "list",
    "source": ["не готов", "в процессе", "готово"],
})
ws.write(len(questions) + 2, 0,
         "Стратегия: сначала 20 SQL + 5 кейсов (это 80% отказов), потом статистика, потом BI-теория. "
         "Каждый вопрос — вслух, с таймером 3 минуты.", F["note"])

wb.close()
print("OK:", OUT)

