-- Загрузка CSV в raw. Запускать из папки Академия:
--   psql -h 127.0.0.1 -p 5433 -U postgres -d analytics -f db/load.sql
\set ON_ERROR_STOP on

\copy raw.events FROM 'data/raw/events.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
SELECT 'events' AS table_name, count(*) AS rows FROM raw.events;
\copy raw.experiments FROM 'data/raw/experiments.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
SELECT 'experiments' AS table_name, count(*) AS rows FROM raw.experiments;
\copy raw.marketing_costs FROM 'data/raw/marketing_costs.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
SELECT 'marketing_costs' AS table_name, count(*) AS rows FROM raw.marketing_costs;
\copy raw.order_items FROM 'data/raw/order_items.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
SELECT 'order_items' AS table_name, count(*) AS rows FROM raw.order_items;
\copy raw.orders FROM 'data/raw/orders.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
SELECT 'orders' AS table_name, count(*) AS rows FROM raw.orders;
\copy raw.payments FROM 'data/raw/payments.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
SELECT 'payments' AS table_name, count(*) AS rows FROM raw.payments;
\copy raw.products FROM 'data/raw/products.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
SELECT 'products' AS table_name, count(*) AS rows FROM raw.products;
\copy raw.returns FROM 'data/raw/returns.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
SELECT 'returns' AS table_name, count(*) AS rows FROM raw.returns;
\copy raw.sellers FROM 'data/raw/sellers.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
SELECT 'sellers' AS table_name, count(*) AS rows FROM raw.sellers;
\copy raw.sessions FROM 'data/raw/sessions.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
SELECT 'sessions' AS table_name, count(*) AS rows FROM raw.sessions;
\copy raw.support_tickets FROM 'data/raw/support_tickets.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
SELECT 'support_tickets' AS table_name, count(*) AS rows FROM raw.support_tickets;
\copy raw.users FROM 'data/raw/users.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
SELECT 'users' AS table_name, count(*) AS rows FROM raw.users;