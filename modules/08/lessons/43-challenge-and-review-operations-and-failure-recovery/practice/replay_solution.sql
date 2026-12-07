-- SQL-only reference for the exact trusted fixture, not an extraction runner.
BEGIN;
CREATE TEMP TABLE incoming (LIKE warehouse.accepted_order_lines INCLUDING ALL) ON COMMIT DROP;
ALTER TABLE incoming ALTER COLUMN source_drop_id SET DEFAULT 'orders_2026-10-31';
\copy incoming (order_date, order_id, line_id, quantity, unit_price) FROM 'orders_2026-10-31.csv' WITH (FORMAT csv, HEADER MATCH)
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM incoming WHERE order_date <> DATE '2026-10-31')
       OR (SELECT array_agg(order_id || ':' || line_id || ':' || quantity || ':' || unit_price ORDER BY order_id,line_id) FROM incoming)
          IS DISTINCT FROM ARRAY['O-101:1:2:10.00','O-101:2:1:5.00','O-102:1:3:7.00']
    THEN
       RAISE EXCEPTION 'Input differs from expected keys or amounts';
    END IF;
END $$;
INSERT INTO warehouse.accepted_order_lines SELECT * FROM incoming
ON CONFLICT (order_date, order_id, line_id) DO NOTHING;
DO $$
BEGIN
    IF EXISTS (SELECT * FROM incoming EXCEPT SELECT * FROM warehouse.accepted_order_lines) THEN
       RAISE EXCEPTION 'Persisted key has different contents; investigate before publishing';
    END IF;
END $$;
INSERT INTO reporting.daily_sales
SELECT order_date, count(*), sum(quantity * unit_price)
FROM warehouse.accepted_order_lines WHERE order_date = DATE '2026-10-31'
GROUP BY order_date
ON CONFLICT (sales_date) DO UPDATE
SET order_line_count = EXCLUDED.order_line_count, sales_amount = EXCLUDED.sales_amount;
COMMIT;
