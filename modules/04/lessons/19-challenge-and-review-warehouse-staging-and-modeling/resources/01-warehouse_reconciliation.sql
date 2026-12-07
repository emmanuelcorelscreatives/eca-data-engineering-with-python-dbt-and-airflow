Data Engineering with Python, dbt and Airflow — Lesson 19: Challenge and review: Warehouse staging and modeling
Resource: warehouse_reconciliation.sql
Purpose: Rerunnable PostgreSQL example containing the input, faulty build, diagnosis, repair, and reconciliation checks.

\set ON_ERROR_STOP on
BEGIN;

-- This example uses temporary tables and rolls back at the end.
CREATE TEMP TABLE demo_lines (
    line_id integer PRIMARY KEY,
    product_id text NOT NULL,
    sold_at date NOT NULL,
    quantity integer NOT NULL,
    unit_price numeric(10,2) NOT NULL
);

CREATE TEMP TABLE demo_categories (
    product_id text NOT NULL,
    valid_from date NOT NULL,
    valid_to date,
    category text NOT NULL
);

INSERT INTO demo_lines (line_id, product_id, sold_at, quantity, unit_price) VALUES
    (1001, 'P100', '2025-03-15', 2, 10.00),
    (1002, 'P200', '2025-03-15', 3,  5.00),
    (1003, 'P300', '2025-04-15', 2,  8.00),
    (1004, 'P100', '2025-04-15', 1, 12.00);

INSERT INTO demo_categories (product_id, valid_from, valid_to, category) VALUES
    ('P100', '2025-01-01', '2025-04-01', 'Home'),
    ('P100', '2025-04-01', NULL, 'Outdoor'),
    ('P200', '2025-01-01', NULL, 'Grocery'),
    ('P300', '2025-01-01', NULL, 'Home');

-- Independent source reference.
SELECT COUNT(*) AS line_rows,
       SUM(quantity * unit_price) AS sales_total
FROM demo_lines;

-- Faulty join: product ID alone ignores category effective dates.
CREATE TEMP TABLE demo_bad_fact AS
SELECT l.line_id, l.product_id, l.sold_at, c.category,
       l.quantity * l.unit_price AS line_amount
FROM demo_lines AS l
JOIN demo_categories AS c
  ON c.product_id = l.product_id;

SELECT 'source' AS layer, COUNT(*) AS line_rows,
       SUM(quantity * unit_price) AS sales_total
FROM demo_lines
UNION ALL
SELECT 'faulty', COUNT(*), SUM(line_amount)
FROM demo_bad_fact;

SELECT line_id, COUNT(*) AS joined_rows,
       SUM(line_amount) AS joined_total
FROM demo_bad_fact
GROUP BY line_id
ORDER BY line_id;

SELECT product_id, valid_from, valid_to, category
FROM demo_categories
WHERE product_id = 'P100'
ORDER BY valid_from;

SELECT line_id, sold_at
FROM demo_lines
WHERE product_id = 'P100'
ORDER BY line_id;

-- Repair: choose the category in force on the sale date.
-- The ending date is exclusive; a null ending date is open-ended.
CREATE TEMP TABLE demo_fact AS
SELECT l.line_id, l.product_id, l.sold_at, c.category,
       l.quantity * l.unit_price AS line_amount
FROM demo_lines AS l
JOIN demo_categories AS c
  ON c.product_id = l.product_id
 AND l.sold_at >= c.valid_from
 AND (c.valid_to IS NULL OR l.sold_at < c.valid_to);

SELECT line_id, category, line_amount
FROM demo_fact
ORDER BY line_id;

WITH totals AS (
    SELECT 'source' AS layer, COUNT(*) AS line_rows,
           SUM(quantity * unit_price) AS sales_total
    FROM demo_lines
    UNION ALL
    SELECT 'repaired', COUNT(*), SUM(line_amount)
    FROM demo_fact
)
SELECT layer, line_rows, sales_total
FROM totals;

-- Every source line must match exactly one category period.
SELECT l.line_id, COUNT(c.product_id) AS category_matches
FROM demo_lines AS l
LEFT JOIN demo_categories AS c
  ON c.product_id = l.product_id
 AND l.sold_at >= c.valid_from
 AND (c.valid_to IS NULL OR l.sold_at < c.valid_to)
GROUP BY l.line_id
ORDER BY l.line_id;

ROLLBACK;


Verified course plan date: 2026-11-04