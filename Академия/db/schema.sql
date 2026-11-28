-- Схема учебной базы «Маркетплейс Северный». Слой raw — как пришло из источника.
-- Пересоздаёт схему целиком: все данные пропадут.
DROP SCHEMA IF EXISTS raw CASCADE;
CREATE SCHEMA raw;

CREATE TABLE raw.events (
    "event_id" text,
    "session_id" text,
    "event_type" text,
    "ts" text
);

CREATE TABLE raw.experiments (
    "user_id" text,
    "experiment" text,
    "group_name" text,
    "assigned_at" text
);

CREATE TABLE raw.marketing_costs (
    "dt" text,
    "channel" text,
    "spend" numeric(14,2),
    "impressions" integer,
    "clicks" integer
);

CREATE TABLE raw.order_items (
    "order_id" text,
    "product_id" text,
    "quantity" integer,
    "price" numeric(14,2),
    "discount_pct" numeric(14,2)
);

CREATE TABLE raw.orders (
    "order_id" text,
    "user_id" text,
    "created_at" text,
    "status" text,
    "city" text,
    "delivery_days" integer,
    "promo_code" text,
    "channel" text
);

CREATE TABLE raw.payments (
    "payment_id" text,
    "order_id" text,
    "paid_at" text,
    "amount" numeric(14,2),
    "method" text,
    "status" text
);

CREATE TABLE raw.products (
    "product_id" text,
    "title" text,
    "category" text,
    "subcategory" text,
    "brand" text,
    "price_list" numeric(14,2),
    "cost" numeric(14,2),
    "seller_id" text
);

CREATE TABLE raw.returns (
    "return_id" text,
    "order_id" text,
    "created_at" text,
    "reason" text,
    "amount" numeric(14,2)
);

CREATE TABLE raw.sellers (
    "seller_id" text,
    "seller_name" text,
    "seller_region" text,
    "rating" numeric(14,2)
);

CREATE TABLE raw.sessions (
    "session_id" text,
    "user_id" text,
    "started_at" text,
    "platform" text,
    "utm_source" text,
    "is_bot" integer
);

CREATE TABLE raw.support_tickets (
    "ticket_id" text,
    "user_id" text,
    "created_at" text,
    "topic" text,
    "resolution_hours" numeric(14,2),
    "csat" integer
);

CREATE TABLE raw.users (
    "user_id" text,
    "signup_ts" text,
    "city" text,
    "age" numeric(14,2),
    "gender" text,
    "acquisition_channel" text,
    "region" text,
    "device_first" text,
    "is_test" integer
);

-- Индексы по ключам, которые нужны в задачах
CREATE INDEX ix_orders_order ON raw.orders(order_id);
CREATE INDEX ix_orders_user ON raw.orders(user_id);
CREATE INDEX ix_items_order ON raw.order_items(order_id);
CREATE INDEX ix_items_product ON raw.order_items(product_id);
CREATE INDEX ix_users_id ON raw.users(user_id);
CREATE INDEX ix_products_id ON raw.products(product_id);
CREATE INDEX ix_events_session ON raw.events(session_id);
CREATE INDEX ix_sessions_id ON raw.sessions(session_id);
CREATE INDEX ix_returns_order ON raw.returns(order_id);
CREATE INDEX ix_payments_order ON raw.payments(order_id);
