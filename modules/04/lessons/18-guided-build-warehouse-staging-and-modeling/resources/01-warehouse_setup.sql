Data Engineering with Python, dbt and Airflow — Lesson 18: Guided build: Warehouse staging and modeling
Resource: warehouse_setup.sql
Purpose: Create isolated accepted example inputs, staging and analytical tables, grain documentation, and a persistent comparison table.

CREATE SCHEMA IF NOT EXISTS retail_demo_accepted;
CREATE SCHEMA IF NOT EXISTS retail_demo_staging;
CREATE SCHEMA IF NOT EXISTS retail_demo_mart;
CREATE SCHEMA IF NOT EXISTS retail_demo_audit;

CREATE TABLE IF NOT EXISTS retail_demo_accepted.order_lines (
    order_line_id text PRIMARY KEY,
    order_id text NOT NULL,
    product_id text NOT NULL,
    purchased_at timestamptz NOT NULL,
    quantity integer NOT NULL,
    unit_price numeric(12,2) NOT NULL,
    source_updated_at timestamptz NOT NULL,
    source_drop_id text NOT NULL
);
CREATE TABLE IF NOT EXISTS retail_demo_accepted.products (
    product_id text PRIMARY KEY,
    product_name text NOT NULL,
    source_updated_at timestamptz NOT NULL,
    source_drop_id text NOT NULL
);

CREATE TABLE IF NOT EXISTS retail_demo_staging.order_lines (
    line_id text PRIMARY KEY,
    order_id text NOT NULL,
    product_id text NOT NULL,
    purchased_at timestamptz NOT NULL,
    quantity integer NOT NULL,
    unit_price numeric(12,2) NOT NULL,
    line_amount numeric(16,2) NOT NULL,
    source_updated_at timestamptz NOT NULL,
    source_drop_id text NOT NULL
);
CREATE TABLE IF NOT EXISTS retail_demo_staging.products (
    product_id text PRIMARY KEY,
    product_name text NOT NULL,
    source_updated_at timestamptz NOT NULL,
    source_drop_id text NOT NULL
);
CREATE TABLE IF NOT EXISTS retail_demo_mart.dim_products (
    product_id text PRIMARY KEY,
    product_name text NOT NULL,
    source_updated_at timestamptz NOT NULL,
    source_drop_id text NOT NULL
);
CREATE TABLE IF NOT EXISTS retail_demo_mart.fact_order_lines (
    line_id text PRIMARY KEY,
    order_id text NOT NULL,
    product_id text NOT NULL,
    purchased_at timestamptz NOT NULL,
    quantity integer NOT NULL,
    unit_price numeric(12,2) NOT NULL,
    line_amount numeric(16,2) NOT NULL,
    source_updated_at timestamptz NOT NULL,
    source_drop_id text NOT NULL
);
CREATE TABLE IF NOT EXISTS retail_demo_audit.build_comparisons (
    run_label text PRIMARY KEY,
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    input_count bigint NOT NULL,
    staging_count bigint NOT NULL,
    fact_count bigint NOT NULL,
    input_total numeric(16,2) NOT NULL,
    staging_total numeric(16,2) NOT NULL,
    fact_total numeric(16,2) NOT NULL,
    pending_product_count bigint NOT NULL
);

COMMENT ON TABLE retail_demo_staging.order_lines IS
    'Grain: one current accepted order line per line_id; source_drop_id identifies its accepted input.';
COMMENT ON TABLE retail_demo_staging.products IS
    'Grain: one current accepted product per product_id.';
COMMENT ON TABLE retail_demo_mart.dim_products IS
    'Grain: one current product description per product_id; late descriptions replace or add a row.';
COMMENT ON TABLE retail_demo_mart.fact_order_lines IS
    'Grain: one current accepted sale line per line_id; product_id may be pending in dim_products.';
COMMENT ON COLUMN retail_demo_mart.fact_order_lines.line_amount IS
    'Quantity multiplied by unit price for this single sale line.';

INSERT INTO retail_demo_accepted.products
    (product_id, product_name, source_updated_at, source_drop_id)
VALUES
    ('101', 'Canvas tote', '2026-10-02 08:00:00+00', 'drop-20261002'),
    ('102', 'Notebook', '2026-10-02 08:00:00+00', 'drop-20261002')
ON CONFLICT (product_id) DO NOTHING;

INSERT INTO retail_demo_accepted.order_lines
    (order_line_id, order_id, product_id, purchased_at, quantity,
     unit_price, source_updated_at, source_drop_id)
VALUES
    ('L1', 'O1', '101', '2026-10-01 10:00:00+00', 2,
     10.00, '2026-10-02 08:00:00+00', 'drop-20261002'),
    ('L2', 'O1', '103', '2026-10-01 10:00:00+00', 1,
     7.50, '2026-10-02 08:00:00+00', 'drop-20261002'),
    ('L3', 'O2', '102', '2026-10-01 12:00:00+00', 3,
     4.00, '2026-10-02 08:00:00+00', 'drop-20261002')
ON CONFLICT (order_line_id) DO NOTHING;

SELECT COUNT(*) AS input_count,
       COALESCE(SUM(quantity * unit_price), 0)::numeric(16,2) AS input_total
FROM retail_demo_accepted.order_lines;

Verified course plan date: 2026-11-04