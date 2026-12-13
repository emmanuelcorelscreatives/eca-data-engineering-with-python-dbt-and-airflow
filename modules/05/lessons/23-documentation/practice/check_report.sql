\set ON_ERROR_STOP on
BEGIN READ ONLY;
\ir guard.sql
DO $$
BEGIN
    IF EXISTS (
        WITH expected(order_date, currency_code, order_line_count, net_sales_amount) AS (
            VALUES (DATE '2026-10-01', 'USD', 2::bigint, 27.50::numeric),
                   (DATE '2026-10-01', 'EUR', 1::bigint, 9.25::numeric),
                   (DATE '2026-10-02', 'USD', 1::bigint, 5.50::numeric),
                   (DATE '2026-10-02', 'EUR', 1::bigint, 3.00::numeric)
        )
        (SELECT * FROM expected EXCEPT ALL SELECT * FROM lesson23_models.rpt_daily_sales)
        UNION ALL
        (SELECT * FROM lesson23_models.rpt_daily_sales EXCEPT ALL SELECT * FROM expected)
    ) THEN
        RAISE EXCEPTION 'Report groups, line counts or currency-separated sums differ';
    END IF;
    IF (SELECT count(*) FROM lesson23_models.fct_order_lines) <> 5
       OR (SELECT count(DISTINCT order_id) FROM lesson23_models.fct_order_lines
           WHERE order_date = DATE '2026-10-01' AND currency_code = 'USD') <> 1 THEN
        RAISE EXCEPTION 'Unexpected fact rows or repeated order identity';
    END IF;
END $$;
SELECT * FROM lesson23_models.rpt_daily_sales ORDER BY order_date, currency_code;
COMMIT;
