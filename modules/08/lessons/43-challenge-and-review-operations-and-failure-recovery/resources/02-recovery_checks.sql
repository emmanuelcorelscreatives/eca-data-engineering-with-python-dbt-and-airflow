Data Engineering with Python, dbt and Airflow — Lesson 43: Challenge and review: Operations and failure recovery
Resource: recovery_checks.sql
Purpose: PostgreSQL verification queries for a practice schema whose accepted rows and reporting tables use the named columns.

-- Run with: psql -v ON_ERROR_STOP=1 -f recovery_checks.sql
-- Practice-schema assumptions:
-- warehouse.accepted_order_lines(order_date, source_drop_id, order_id, line_id, quantity, unit_price)
-- reporting.daily_sales(sales_date, order_line_count, sales_amount)
-- Adapt table and column names to the established course platform before running.
-- The practice baseline is one distinct accepted line worth 12.00 on 2026-10-31.
-- Input drop orders_2026-10-31 contributes three lines worth 46.00.
-- Expected after recovery: date total four lines worth 58.00; drop total three lines worth 46.00; zero duplicate order-line keys.

SELECT COUNT(*) AS date_accepted_rows,
       COALESCE(SUM(quantity * unit_price), 0)::numeric(12,2) AS date_accepted_amount
FROM warehouse.accepted_order_lines
WHERE order_date = DATE '2026-10-31';

SELECT COUNT(*) AS drop_accepted_rows,
       COALESCE(SUM(quantity * unit_price), 0)::numeric(12,2) AS drop_accepted_amount
FROM warehouse.accepted_order_lines
WHERE source_drop_id = 'orders_2026-10-31';

SELECT order_id, line_id, COUNT(*) AS copies
FROM warehouse.accepted_order_lines
WHERE order_date = DATE '2026-10-31'
GROUP BY order_id, line_id
HAVING COUNT(*) > 1
ORDER BY order_id, line_id;

SELECT sales_date, order_line_count, sales_amount
FROM reporting.daily_sales
WHERE sales_date = DATE '2026-10-31';


Verified course plan date: 2026-11-04