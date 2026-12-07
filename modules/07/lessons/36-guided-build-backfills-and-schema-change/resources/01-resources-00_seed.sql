Data Engineering with Python, dbt and Airflow — Lesson 36: Guided build: Backfills and schema change
Resource: resources/00_seed.sql
Purpose: Create and reset only the isolated practice tables, then display the starting interval aggregates.

CREATE SCHEMA IF NOT EXISTS retail_replay;
CREATE TABLE IF NOT EXISTS retail_replay.orders (
    order_id text PRIMARY KEY,
    sold_on date NOT NULL,
    amount numeric(12,2) NOT NULL,
    source_file text NOT NULL
);
CREATE TABLE IF NOT EXISTS retail_replay.audit (
    interval_date date NOT NULL,
    phase text NOT NULL,
    row_count bigint NOT NULL,
    gross_total numeric(14,2) NOT NULL,
    source_file text NOT NULL,
    PRIMARY KEY (interval_date, phase)
);
TRUNCATE retail_replay.orders, retail_replay.audit;
INSERT INTO retail_replay.orders (order_id, sold_on, amount, source_file) VALUES
('O-101', '2026-10-14', 40.00, 'seed'),
('O-102', '2026-10-14', 25.00, 'seed'),
('O-201', '2026-10-15', 12.50, 'seed');
SELECT sold_on, count(*) AS row_count, sum(amount) AS gross_total
FROM retail_replay.orders
GROUP BY sold_on
ORDER BY sold_on;


Verified course plan date: 2026-11-04