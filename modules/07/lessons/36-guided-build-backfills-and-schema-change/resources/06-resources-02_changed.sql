Data Engineering with Python, dbt and Airflow — Lesson 36: Guided build: Backfills and schema change
Resource: resources/02_changed.sql
Purpose: Atomically replay the accepted changed-schema snapshot for October 15 without changing the reporting columns.

BEGIN;
SELECT pg_advisory_xact_lock(360015);
CREATE TEMP TABLE incoming_orders (
    order_id text NOT NULL CHECK (btrim(order_id) <> ''),
    sold_on date NOT NULL,
    amount numeric(12,2) NOT NULL CHECK (amount >= 0 AND amount <= 9999999999.99)
) ON COMMIT DROP;
\copy incoming_orders (order_id, sold_on, amount) FROM 'evidence/normalized_2026-10-15.csv' WITH (FORMAT csv, HEADER true)
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM incoming_orders)
       OR EXISTS (SELECT 1 FROM incoming_orders WHERE sold_on <> DATE '2026-10-15')
       OR EXISTS (SELECT 1 FROM incoming_orders GROUP BY order_id HAVING count(*) > 1)
    THEN
        RAISE EXCEPTION 'October 15 snapshot failed interval or key check';
    END IF;
END $$;
INSERT INTO retail_replay.audit (interval_date, phase, row_count, gross_total, source_file)
SELECT DATE '2026-10-15', 'before', count(*), coalesce(sum(amount), 0),
       'changed_orders_2026-10-15.csv'
FROM retail_replay.orders WHERE sold_on = DATE '2026-10-15'
ON CONFLICT (interval_date, phase) DO NOTHING;
DELETE FROM retail_replay.orders WHERE sold_on = DATE '2026-10-15';
INSERT INTO retail_replay.orders (order_id, sold_on, amount, source_file)
SELECT order_id, sold_on, amount, 'changed_orders_2026-10-15.csv'
FROM incoming_orders;
INSERT INTO retail_replay.audit (interval_date, phase, row_count, gross_total, source_file)
SELECT DATE '2026-10-15', 'after', count(*), coalesce(sum(amount), 0),
       'changed_orders_2026-10-15.csv'
FROM retail_replay.orders WHERE sold_on = DATE '2026-10-15'
ON CONFLICT (interval_date, phase) DO UPDATE
SET row_count = EXCLUDED.row_count,
    gross_total = EXCLUDED.gross_total,
    source_file = EXCLUDED.source_file;
COMMIT;
SELECT interval_date, phase, row_count, gross_total
FROM retail_replay.audit
ORDER BY interval_date, CASE phase WHEN 'before' THEN 0 ELSE 1 END;


Verified course plan date: 2026-11-04