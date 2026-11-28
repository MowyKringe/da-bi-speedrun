# -*- coding: utf-8 -*-
"""Собирает самодостаточную HTML-инфографику (картинки в base64)."""
import os
import base64

ROOT = r"C:\Users\Molbert\Documents\Спидран на аналитика\Ресерч_по_материалам"
CH = os.path.join(ROOT, "charts")


def b64(name):
    with open(os.path.join(CH, name), "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


CSS = """
:root{
  --navy:#1F3864; --blue:#2E75B6; --light:#9DC3E6; --orange:#C55A11;
  --sand:#F4B183; --ink:#1a1a1a; --muted:#6b6b6b; --line:#e6e6e6; --bg:#f6f7f9;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;line-height:1.55}
.wrap{max-width:1080px;margin:0 auto;padding:0 22px 60px}
header{background:linear-gradient(135deg,#1F3864 0%,#2E75B6 100%);color:#fff;padding:44px 22px 32px;margin-bottom:26px}
header .wrap{padding-bottom:0}
h1{margin:0 0 8px;font-size:34px;letter-spacing:-.4px}
.sub{opacity:.85;font-size:16px;max-width:760px}
.kpis{display:flex;gap:14px;flex-wrap:wrap;margin-top:26px}
.kpi{background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.25);border-radius:12px;
  padding:12px 18px;min-width:150px}
.kpi b{display:block;font-size:26px;line-height:1.1}
.kpi span{font-size:12.5px;opacity:.85}
h2{font-size:24px;color:var(--navy);margin:46px 0 6px;letter-spacing:-.3px}
h2 .num{color:var(--light);font-weight:800;margin-right:8px}
.lead{color:var(--muted);margin:0 0 18px;font-size:15.5px}
figure{margin:0;background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden}
figure img{display:block;width:100%;height:auto}
figcaption{padding:12px 18px;font-size:13px;color:var(--muted);border-top:1px solid var(--line)}
.note{background:#fff;border-left:5px solid var(--orange);border-radius:10px;padding:14px 18px;margin:16px 0 0;
  font-size:15px}
.note b{color:var(--orange)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
@media(max-width:760px){.grid{grid-template-columns:1fr}}
ul{padding-left:22px}
li{margin:6px 0}
table{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden;
  box-shadow:0 0 0 1px var(--line);font-size:14.5px}
th,td{padding:10px 12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:#eef3fa;color:var(--navy);font-weight:600}
tr:last-child td{border-bottom:none}
.tag{display:inline-block;background:#eef3fa;color:var(--navy);border-radius:6px;padding:1px 7px;
  font-size:12.5px;margin-right:4px}
.big{font-size:17px}
footer{color:var(--muted);font-size:13px;border-top:1px solid var(--line);margin-top:46px;padding-top:18px}
"""

HTML = """<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ресерч по материалам: инструменты и темы задач</title>
<style>__CSS__</style></head>
<body>
<header><div class="wrap">
  <h1>Что в собранных материалах</h1>
  <div class="sub">Разбор 168 файлов: резюме, тестовые задания, конспекты и разборы собеседований.
  Какие инструменты реально нужны, из чего состоят тестовые и что спрашивают на техсобесах.</div>
  <div class="kpis">
    <div class="kpi"><b>168</b><span>файлов в подборке</span></div>
    <div class="kpi"><b>66</b><span>резюме аналитиков</span></div>
    <div class="kpi"><b>38</b><span>тестовых с текстом</span></div>
    <div class="kpi"><b>6</b><span>разборов техсобесов</span></div>
  </div>
</div></header>

<div class="wrap">

<h2><span class="num">01</span> Один навык — три профессии</h2>
<p class="lead">Доля резюме, где навык упомянут. Слева — твой трек, справа — системный аналитик.</p>
<figure><img src="__C1__" alt="Тепловая карта навыков по трём ролям">
<figcaption>66 резюме: DA/BI — 25, продуктовые — 8, системные — 33. Навык засчитан при любом упоминании.</figcaption></figure>
<div class="note"><b>Что это значит.</b> SQL — единственное, что объединяет все три профессии (100% везде).
Дальше дороги расходятся: у аналитика данных — Python, pandas, Power BI, статистика; у системного —
BPMN, UML, REST, Postman, Swagger. Учить SA-стек под DA-вакансию бессмысленно: там 4% и 20%, а не 100%.</div>

<h2><span class="num">02</span> Что пишут в резюме аналитика данных</h2>
<p class="lead">Топ-16 навыков в 25 резюме DA/BI. Пунктир — порог «обязательно» (половина резюме).</p>
<figure><img src="__C2__" alt="Бар-чарт навыков в резюме DA/BI">
<figcaption>25 резюме аналитиков данных и BI. Это «предложение» рынка — чем кандидаты себя продают.</figcaption></figure>
<div class="note"><b>Что это значит.</b> Ядро — SQL, Python, PostgreSQL, DWH/ETL, pandas, Power BI, статистика,
Git, Tableau, Excel, ClickHouse, Airflow, A/B. У тебя уже есть Excel и SQL, Python — базово, Power BI — «чуть».
Разрыв закрывается тремя вещами: <b>pandas + статистика + один BI-инструмент до уровня дашборда с моделью</b>.</div>

<h2><span class="num">03</span> Резюме vs вакансии: перегрев стека</h2>
<p class="lead">Что кандидаты заявляют — и как часто это встречается в вакансиях hh.ru.</p>
<figure><img src="__C5__" alt="Сравнение навыков в резюме и вакансиях">
<figcaption>25 резюме DA/BI и 1 009 вакансий hh.ru Москва (ноябрь 2026). Разные единицы: «заявил» vs «слово в тексте».</figcaption></figure>
<div class="note"><b>Что это значит.</b> По ClickHouse и Airflow разрыв в 6–8 раз: в резюме 68%, в вакансиях 9–11%.
Не гоняйся за «модным» стеком ради строчки в резюме — на интервью сразу видно, работал ты с этим или нет.
Один проект с реальным использованием сильнее десяти слов.</div>

<h2><span class="num">04</span> Из чего состоят тестовые задания</h2>
<p class="lead">38 заданий с распознанным текстом. Одно задание может относиться к нескольким темам.</p>
<figure><img src="__C3__" alt="Темы тестовых заданий">
<figcaption>SQL, Excel, задания компаний и прочие. Считалось по 2+ вхождениям ключевых слов в файл.</figcaption></figure>
<div class="grid">
  <div class="note"><b>Ядро — SQL.</b> 20 из 38 заданий: оконные функции, накопительный итог, JOIN и число строк,
  n-ная зарплата, SCD-история, пагинация. Это ровно то, что мы делаем в Академии.</div>
  <div class="note"><b>Второй слой — логика и A/B.</b> 13 заданий на кейсы и вероятность, по 7 на статистику
  и A/B: размер выборки, MDE, ratio-метрики, CUPED.</div>
</div>

<h2><span class="num">05</span> Что спрашивают на техсобесах</h2>
<p class="lead">Профиль шести разборов: на что тратят время интервьюеры.</p>
<figure><img src="__C4__" alt="Профиль технических собеседований по компаниям">
<figcaption>6 разборов: Ozon, Т-Банк, hh.ru, МТС Финтех, Wildberries, X5. Доля темы от всех упоминаний в документе.</figcaption></figure>
<div class="note"><b>Что это значит.</b> SQL есть у всех, но профили разные: Ozon — 62% SQL/БД (WITH, план запроса,
оконки, DDL, TRUNCATE vs DROP, партиции), hh.ru — 42% метрики и 33% статистика (CUPED, ratio-метрики,
выбор критерия), Т-Банк — 33% статистика + лайвкодинг, Wildberries и МТС — 70–83% SQL.
Готовиться «вообще» бессмысленно: под банк — статистика, под ритейл — SQL.</div>

<h2><span class="num">06</span> Из чего состоит подборка</h2>
<figure><img src="__C6__" alt="Структура подборки">
<figcaption>168 файлов. Архивы и сканы без текста в анализ не вошли (12 файлов).</figcaption></figure>
<div class="note"><b>Что это значит.</b> Больше половины — резюме, и треть из них про системного аналитика.
Полезнее всего — 38 тестовых и 6 разборов собесов: это то, что реально спросят.</div>

<h2><span class="num">07</span> Пять выводов, которые меняют подготовку</h2>
<ul class="big">
  <li><b>Не учить BABOK, BPMN, UML, Swagger.</b> Это 100% резюме SA и 4–20% у DA/BI. Другой рынок.</li>
  <li><b>Статистика важнее, чем кажется.</b> В разборах hh.ru и Т-Банка она занимает 33% — больше, чем Python.</li>
  <li><b>SQL — единственный «входной билет»,</b> но спрашивают не синтаксис: план запроса, партиции, оконки, JOIN.</li>
  <li><b>Три задачи из МТС и ВБ — лучше учебных.</b> Реальные формулировки, а не абстрактные таблицы.</li>
  <li><b>Перегрев резюме — ловушка.</b> ClickHouse и Airflow в 68% резюме против 9–11% вакансий.</li>
</ul>

<h2><span class="num">08</span> Топ-10 файлов, которые стоит открыть</h2>
<table>
<tr><th>Файл</th><th>Зачем</th></tr>
<tr><td><span class="tag">SQL</span> <code>Ozon bank tech (1).txt</code></td><td>14 реальных вопросов по SQL/БД и статистике</td></tr>
<tr><td><span class="tag">SQL</span> <code>hh_tech.txt</code></td><td>SQL-задачи + полный блок A/B</td></tr>
<tr><td><span class="tag">интервью</span> <code>Т-банк Техничка (2).pdf</code></td><td>как проходит лайвкодинг и что спрашивают по статистике</td></tr>
<tr><td><span class="tag">SQL</span> <code>мтс финтех 2.txt</code></td><td>оконки, JOIN, вероятность — компактно</td></tr>
<tr><td><span class="tag">SQL</span> <code>ВБ Тех часть.txt</code></td><td>SCD-задача на историю изменений</td></tr>
<tr><td><span class="tag">A/B</span> <code>magnit.ipynb</code></td><td>A/B-кейс целиком, на данных доставки</td></tr>
<tr><td><span class="tag">Excel</span> <code>Тестовое задание эксель.xlsx</code></td><td>что дают на Excel-этапе</td></tr>
<tr><td><span class="tag">интервью</span> <code>Технические_вопросы_и_ответы.md</code></td><td>банк вопросов с ответами</td></tr>
<tr><td><span class="tag">статистика</span> <code>Статистика.md</code></td><td>конспект по ЦПТ, p-value, интервалам</td></tr>
<tr><td><span class="tag">резюме</span> <code>CV.pdf</code></td><td>структура сильного резюме DA — разобрать, не копировать</td></tr>
</table>

<footer>
Метод: текст извлечён автоматически (PDF — pypdf, DOCX — python-docx), 156 файлов с текстом, 16,3 млн символов.
«Упоминание навыка» — хотя бы одно вхождение в файл. Тема тестового — 2+ вхождения ключевых слов.
Профиль собеса — доля упоминаний темы в документе. Данные по вакансиям — замер hh.ru от 23.11.2026.
Полный текст исследования — <code>README.md</code> в этой же папке.
</footer>

</div></body></html>
"""

html = (HTML.replace("__CSS__", CSS)
        .replace("__C1__", b64("01_три_стека.png"))
        .replace("__C2__", b64("02_навыки_DA_BI.png"))
        .replace("__C3__", b64("03_темы_тестов.png"))
        .replace("__C4__", b64("04_компании_темы.png"))
        .replace("__C5__", b64("05_резюме_vs_вакансии.png"))
        .replace("__C6__", b64("06_структура.png")))

out = os.path.join(ROOT, "инфографика.html")
open(out, "w", encoding="utf-8").write(html)
print("OK:", out, round(os.path.getsize(out) / 1024, 1), "KB")
