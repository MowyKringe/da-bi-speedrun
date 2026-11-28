# -*- coding: utf-8 -*-
"""
ЭТАЛОННЫЕ РЕШЕНИЯ КВЕСТОВ (PostgreSQL). Кураторский файл.

Студент: не открывай до сдачи квеста — здесь ответы.
Чекер берёт отсюда правильный результат и сравнивает с твоим запросом.
"""
import math

# Общая «шапка»: дедупликация заказов + нормализация дат и регистра статусов
CLEAN = """
WITH o AS (
    SELECT DISTINCT ON (order_id)
           order_id, user_id, lower(status) AS status, city, promo_code, channel,
           CASE WHEN created_at ~ '^\\d{2}\\.\\d{2}\\.\\d{4}'
                THEN to_date(created_at, 'DD.MM.YYYY')
                ELSE created_at::date END AS dt
    FROM raw.orders
    ORDER BY order_id
),
oi AS (
    SELECT order_id, product_id, quantity, price, COALESCE(discount_pct, 0) AS discount_pct
    FROM raw.order_items
    WHERE price > 0 AND quantity > 0
)
"""

REF_SQL = {}

# ---------------------------------------------------------------- Акт 1
REF_SQL["q01"] = CLEAN + """
SELECT COUNT(DISTINCT o.order_id) AS orders_cnt,
       ROUND(SUM(oi.price * oi.quantity), 2) AS revenue
FROM o
JOIN raw.users u ON u.user_id = o.user_id AND u.is_test = 0
JOIN oi ON oi.order_id = o.order_id
WHERE o.dt BETWEEN DATE '2025-09-01' AND DATE '2025-09-30'
  AND o.status IN ('delivered','shipped','paid');
"""

REF_SQL["q02"] = CLEAN + """
SELECT to_char(o.dt, 'YYYY-MM') AS month,
       COUNT(*) AS orders_cnt
FROM o
JOIN raw.users u ON u.user_id = o.user_id AND u.is_test = 0
GROUP BY 1
ORDER BY 1;
"""

REF_SQL["q03"] = """
SELECT ROUND(100.0 * SUM(CASE WHEN u.is_test = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS test_orders_pct,
       (SELECT ROUND(100.0 * SUM(is_bot) / COUNT(*), 2) FROM raw.sessions) AS bot_sessions_pct
FROM raw.orders o
JOIN raw.users u ON u.user_id = o.user_id;
"""

REF_SQL["q04"] = CLEAN + """
, days AS (
    SELECT generate_series(DATE '2026-03-01', DATE '2026-03-31', INTERVAL '1 day')::date AS dt
)
SELECT COUNT(*) AS missing_days,
       MIN(d.dt) AS first_missing_day
FROM days d
WHERE d.dt NOT IN (SELECT dt FROM o);
"""

# ---------------------------------------------------------------- Акт 2
REF_SQL["q05"] = CLEAN + """
SELECT date_trunc('week', o.dt)::date AS week_start,
       COUNT(DISTINCT o.order_id) AS orders_cnt,
       ROUND(SUM(oi.price * oi.quantity), 2) AS revenue,
       ROUND(SUM(oi.price * oi.quantity) / COUNT(DISTINCT o.order_id), 2) AS aov
FROM o
JOIN raw.users u ON u.user_id = o.user_id AND u.is_test = 0
JOIN oi ON oi.order_id = o.order_id
WHERE o.dt BETWEEN DATE '2025-10-01' AND DATE '2025-12-31'
  AND o.status IN ('delivered','shipped','paid')
  AND date_trunc('week', o.dt)::date BETWEEN DATE '2025-10-06' AND DATE '2025-12-29'
GROUP BY 1
ORDER BY 1;
"""

REF_SQL["q06"] = CLEAN + """
SELECT category, revenue, orders_cnt,
       ROUND(100.0 * revenue / SUM(revenue) OVER (), 2) AS share_pct
FROM (
    SELECT p.category AS category,
           SUM(oi.price * oi.quantity) AS revenue,
           COUNT(DISTINCT o.order_id) AS orders_cnt
    FROM o
    JOIN raw.users u ON u.user_id = o.user_id AND u.is_test = 0
    JOIN oi ON oi.order_id = o.order_id
    JOIN raw.products p ON p.product_id = oi.product_id
    WHERE o.dt BETWEEN DATE '2026-01-01' AND DATE '2026-10-31'
      AND o.status IN ('delivered','shipped','paid')
    GROUP BY 1
) t
ORDER BY revenue DESC
LIMIT 5;
"""

REF_SQL["q07"] = CLEAN + """
, spend AS (
    SELECT channel, SUM(spend) AS spend
    FROM raw.marketing_costs
    WHERE dt::date BETWEEN DATE '2026-01-01' AND DATE '2026-10-31'
    GROUP BY 1
),
rev AS (
    SELECT u.acquisition_channel AS channel,
           COUNT(DISTINCT o.order_id) AS orders_cnt,
           SUM(oi.price * oi.quantity) AS revenue
    FROM o
    JOIN raw.users u ON u.user_id = o.user_id AND u.is_test = 0
    JOIN oi ON oi.order_id = o.order_id
    WHERE o.dt BETWEEN DATE '2026-01-01' AND DATE '2026-10-31'
      AND o.status IN ('delivered','shipped','paid')
    GROUP BY 1
)
SELECT s.channel,
       ROUND(s.spend, 2) AS spend,
       COALESCE(r.orders_cnt, 0) AS orders_cnt,
       ROUND(COALESCE(r.revenue, 0), 2) AS revenue,
       ROUND(s.spend / NULLIF(r.orders_cnt, 0), 2) AS cac,
       ROUND(COALESCE(r.revenue, 0) / NULLIF(s.spend, 0), 2) AS roas
FROM spend s
LEFT JOIN rev r ON r.channel = s.channel
ORDER BY s.channel;
"""

# ---------------------------------------------------------------- Акт 3
REF_SQL["q09"] = """
SELECT
    ROUND(100.0 * COUNT(DISTINCT session_id) FILTER (WHERE event_type = 'add_to_cart')
          / COUNT(DISTINCT session_id), 2) AS view_to_cart_pct,
    ROUND(100.0 * COUNT(DISTINCT session_id) FILTER (WHERE event_type = 'checkout_start')
          / NULLIF(COUNT(DISTINCT session_id) FILTER (WHERE event_type = 'add_to_cart'), 0), 2) AS cart_to_checkout_pct,
    ROUND(100.0 * COUNT(DISTINCT session_id) FILTER (WHERE event_type = 'purchase')
          / NULLIF(COUNT(DISTINCT session_id) FILTER (WHERE event_type = 'checkout_start'), 0), 2) AS checkout_to_purchase_pct
FROM raw.events
WHERE session_id IN (SELECT session_id FROM raw.sessions WHERE is_bot = 0);
"""

REF_SQL["q10"] = CLEAN + """
, first_order AS (
    SELECT o.user_id, MIN(to_char(o.dt, 'YYYY-MM')) AS cohort
    FROM o
    JOIN raw.users u ON u.user_id = o.user_id AND u.is_test = 0
    GROUP BY 1
),
activity AS (
    SELECT DISTINCT o.user_id, to_char(o.dt, 'YYYY-MM') AS month
    FROM o
    JOIN raw.users u ON u.user_id = o.user_id AND u.is_test = 0
)
SELECT f.cohort,
       COUNT(DISTINCT f.user_id) AS users_cnt,
       COUNT(DISTINCT a.user_id) FILTER (
           WHERE a.month = to_char((f.cohort || '-01')::date + INTERVAL '1 month', 'YYYY-MM')
       ) AS retained_m1,
       ROUND(100.0 * COUNT(DISTINCT a.user_id) FILTER (
           WHERE a.month = to_char((f.cohort || '-01')::date + INTERVAL '1 month', 'YYYY-MM')
       ) / COUNT(DISTINCT f.user_id), 2) AS m1_retention_pct
FROM first_order f
LEFT JOIN activity a ON a.user_id = f.user_id
GROUP BY 1
ORDER BY 1;
"""

REF_SQL["q13"] = CLEAN + """
, base AS (
    SELECT p.category AS category, COUNT(DISTINCT o.order_id) AS orders_cnt
    FROM o
    JOIN raw.users u ON u.user_id = o.user_id AND u.is_test = 0
    JOIN oi ON oi.order_id = o.order_id
    JOIN raw.products p ON p.product_id = oi.product_id
    WHERE o.status IN ('delivered','returned')
    GROUP BY 1
),
rets AS (
    SELECT p.category AS category, COUNT(DISTINCT r.order_id) AS returns_cnt
    FROM raw.returns r
    JOIN oi ON oi.order_id = r.order_id
    JOIN raw.products p ON p.product_id = oi.product_id
    GROUP BY 1
)
SELECT b.category,
       b.orders_cnt,
       COALESCE(r.returns_cnt, 0) AS returns_cnt,
       ROUND(100.0 * COALESCE(r.returns_cnt, 0) / b.orders_cnt, 2) AS return_rate_pct
FROM base b
LEFT JOIN rets r ON r.category = b.category
ORDER BY return_rate_pct DESC;
"""

# ---------------------------------------------------------------- Акт 4
REF_SQL["q14"] = CLEAN + """
, spend AS (
    SELECT channel, SUM(spend) AS spend
    FROM raw.marketing_costs
    WHERE dt::date BETWEEN DATE '2026-01-01' AND DATE '2026-10-31'
    GROUP BY 1
),
per_user AS (
    SELECT u.acquisition_channel AS channel,
           COUNT(DISTINCT o.user_id) AS buyers,
           SUM(oi.price * oi.quantity) AS revenue
    FROM o
    JOIN raw.users u ON u.user_id = o.user_id AND u.is_test = 0
    JOIN oi ON oi.order_id = o.order_id
    WHERE o.dt BETWEEN DATE '2026-01-01' AND DATE '2026-10-31'
      AND o.status IN ('delivered','shipped','paid')
    GROUP BY 1
)
SELECT p.channel,
       p.buyers,
       ROUND(p.revenue / p.buyers, 2) AS arpu,
       ROUND(s.spend / p.buyers, 2) AS cac,
       ROUND((p.revenue / p.buyers) / NULLIF(s.spend / p.buyers, 0), 2) AS ltv_cac
FROM per_user p
JOIN spend s ON s.channel = p.channel
ORDER BY ltv_cac DESC;
"""

REF_SQL["q15"] = CLEAN + """
SELECT CASE WHEN i.discount_pct < 10 THEN '0-9'
            WHEN i.discount_pct < 20 THEN '10-19'
            ELSE '20+' END AS discount_bucket,
       ROUND(SUM(i.price * i.quantity), 2) AS revenue,
       ROUND(SUM((i.price - p.cost) * i.quantity), 2) AS margin,
       ROUND(100.0 * SUM((i.price - p.cost) * i.quantity) / SUM(i.price * i.quantity), 2) AS margin_pct
FROM oi i
JOIN raw.products p ON p.product_id = i.product_id
JOIN o ON o.order_id = i.order_id
JOIN raw.users u ON u.user_id = o.user_id AND u.is_test = 0
WHERE o.dt BETWEEN DATE '2026-01-01' AND DATE '2026-10-31'
  AND o.status IN ('delivered','shipped','paid')
GROUP BY 1
ORDER BY 1;
"""

REF_SQL["q17"] = """
SELECT (SELECT COUNT(*) - COUNT(DISTINCT order_id) FROM raw.orders) AS dup_rows,
       ROUND(
           (SELECT SUM(i.price * i.quantity)
              FROM raw.order_items i
              JOIN raw.orders o ON o.order_id = i.order_id)
         - (SELECT SUM(i.price * i.quantity)
              FROM raw.order_items i
              JOIN (SELECT DISTINCT order_id FROM raw.orders) o ON o.order_id = i.order_id)
       , 2) AS inflated_revenue;
"""

# ---------------------------------------------------------------- Акт 3: A/B (Python)
def ref_q11(conn):
    """Возвращает [conv_control_pct, conv_test_pct, uplift_pp, p_value]."""
    with conn.cursor() as cur:
        cur.execute("""
            WITH o AS (
                SELECT DISTINCT ON (order_id) order_id, user_id, lower(status) AS status,
                       CASE WHEN created_at ~ '^\\d{2}\\.\\d{2}\\.\\d{4}'
                            THEN to_date(created_at, 'DD.MM.YYYY')
                            ELSE created_at::date END AS dt
                FROM raw.orders
                ORDER BY order_id
            ),
            feb AS (
                SELECT DISTINCT user_id FROM o
                WHERE dt BETWEEN DATE '2026-02-01' AND DATE '2026-02-28'
                  AND status IN ('delivered','shipped','paid')
            )
            SELECT e.group_name,
                   COUNT(*) AS n,
                   SUM(CASE WHEN f.user_id IS NOT NULL THEN 1 ELSE 0 END) AS buyers
            FROM raw.experiments e
            LEFT JOIN feb f ON f.user_id = e.user_id
            WHERE e.experiment = 'promo_feb_2026'
            GROUP BY 1
        """)
        rows = cur.fetchall()
    d = {g: (n, b) for g, n, b in rows}
    n_c, b_c = d["control"]
    n_t, b_t = d["test"]
    p_c, p_t = b_c / n_c, b_t / n_t
    p_pool = (b_c + b_t) / (n_c + n_t)
    se = math.sqrt(p_pool * (1 - p_pool) * (1 / n_c + 1 / n_t))
    z = (p_t - p_c) / se if se else 0.0
    p_value = math.erfc(abs(z) / math.sqrt(2))
    return [round(p_c * 100, 2), round(p_t * 100, 2), round((p_t - p_c) * 100, 2), round(p_value, 4)]


REF_PY = {"q11": ref_q11}

COLUMNS = {
    "q01": ["orders_cnt", "revenue"],
    "q02": ["month", "orders_cnt"],
    "q03": ["test_orders_pct", "bot_sessions_pct"],
    "q04": ["missing_days", "first_missing_day"],
    "q05": ["week_start", "orders_cnt", "revenue", "aov"],
    "q06": ["category", "revenue", "orders_cnt", "share_pct"],
    "q07": ["channel", "spend", "orders_cnt", "revenue", "cac", "roas"],
    "q09": ["view_to_cart_pct", "cart_to_checkout_pct", "checkout_to_purchase_pct"],
    "q10": ["cohort", "users_cnt", "retained_m1", "m1_retention_pct"],
    "q11": ["conv_control_pct", "conv_test_pct", "uplift_pp", "p_value"],
    "q13": ["category", "orders_cnt", "returns_cnt", "return_rate_pct"],
    "q14": ["channel", "buyers", "arpu", "cac", "ltv_cac"],
    "q15": ["discount_bucket", "revenue", "margin", "margin_pct"],
    "q17": ["dup_rows", "inflated_revenue"],
}


def run_ref(qid, conn):
    if qid in REF_PY:
        return REF_PY[qid](conn)
    with conn.cursor() as cur:
        cur.execute(REF_SQL[qid])
        return [tuple(r) for r in cur.fetchall()]

