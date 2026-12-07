Data Engineering with Python, dbt and Airflow — Lesson 14: Staging tables
Resource: retail_staging_demo.sql
Purpose: Run the one-time PostgreSQL example in a fresh practice schema and inspect the source-to-staging mapping.

-- Run once in an existing PostgreSQL query session. Use a fresh practice database or change the schema name if retail_stage_demo already exists.
CREATE SCHEMA retail_stage_demo;

CREATE TABLE retail_stage_demo.accepted_order_lines (
    source_file text,
    source_row_number integer,
    "Order ID" text,
    "Order Date" text,
    "SKU" text,
    "Qty" text,
    "Unit Price" text
);

INSERT INTO retail_stage_demo.accepted_order_lines
    (source_file, source_row_number, "Order ID", "Order Date", "SKU", "Qty", "Unit Price")
VALUES
    ('orders_2026-10-28.csv', 2, '000104', '2026-10-28', 'BK-042', '2', '19.95'),
    ('orders_2026-10-28.csv', 3, '000105', '2026-10-28', 'MUG-007', '1', '12.50');

SELECT *
FROM retail_stage_demo.accepted_order_lines
ORDER BY source_row_number;

CREATE TABLE retail_stage_demo.stg_order_lines (
    source_file text,
    source_row_number integer,
    order_id text,
    order_date date,
    sku text,
    quantity integer,
    unit_price numeric(12, 2)
);

INSERT INTO retail_stage_demo.stg_order_lines
    (source_file, source_row_number, order_id, order_date, sku, quantity, unit_price)
SELECT
    source_file,
    source_row_number,
    TRIM("Order ID"),
    CAST(TRIM("Order Date") AS date),
    TRIM("SKU"),
    CAST(TRIM("Qty") AS integer),
    CAST(TRIM("Unit Price") AS numeric(12, 2))
FROM retail_stage_demo.accepted_order_lines;

SELECT source_file, source_row_number, order_id, order_date, sku, quantity, unit_price
FROM retail_stage_demo.stg_order_lines
ORDER BY source_row_number;

SELECT column_name, data_type, numeric_precision, numeric_scale
FROM information_schema.columns
WHERE table_schema = 'retail_stage_demo'
  AND table_name = 'stg_order_lines'
ORDER BY ordinal_position;

SELECT COUNT(*) AS accepted_rows
FROM retail_stage_demo.accepted_order_lines;

SELECT COUNT(*) AS staged_rows
FROM retail_stage_demo.stg_order_lines;

SELECT source_file, source_row_number
FROM retail_stage_demo.accepted_order_lines
ORDER BY source_file, source_row_number;

SELECT source_file, source_row_number
FROM retail_stage_demo.stg_order_lines
ORDER BY source_file, source_row_number;

Verified course plan date: 2026-11-04