\set ON_ERROR_STOP on
BEGIN;
\ir guard.sql
\ir expected_input.sql
\ir assert_inputs.sql
CREATE TEMP TABLE expected_report (
    order_date date, product_id text, product_name text,
    units_sold bigint, gross_sales_amount numeric
) ON COMMIT DROP;
INSERT INTO expected_report VALUES
    ('2026-10-01','P10','Canvas tote',3,30.00),
    ('2026-10-01','P20','Notebook',3,12.00),
    ('2026-10-02','P10','Canvas tote',1,5.00);
\if :unmatched
INSERT INTO expected_report VALUES ('2026-10-02','P99',NULL,2,15.00);
\endif
DO $$
BEGIN
    IF EXISTS (
        (SELECT * FROM expected_report EXCEPT ALL SELECT * FROM lesson20_models.rpt_daily_sales)
        UNION ALL
        (SELECT * FROM lesson20_models.rpt_daily_sales EXCEPT ALL SELECT * FROM expected_report)
    ) THEN
        RAISE EXCEPTION 'Reporting groups, null name, quantities or gross amounts differ';
    END IF;
    IF (SELECT count(*) FROM lesson20_models.stg_order_lines) <> (SELECT count(*) FROM expected_input)
       OR (SELECT count(*) FROM lesson20_models.int_order_lines_enriched) <> (SELECT count(*) FROM expected_input)
       OR (SELECT count(*) FROM lesson20_models.stg_products) <> 2
       OR (SELECT sum(line_gross_amount) FROM lesson20_models.int_order_lines_enriched)
          IS DISTINCT FROM (SELECT sum(quantity*unit_price) FROM expected_input) THEN
        RAISE EXCEPTION 'Layer count or gross reconciliation differs';
    END IF;
END $$;
SELECT * FROM lesson20_models.rpt_daily_sales ORDER BY order_date, product_id, product_name;
SELECT (SELECT count(*) FROM expected_input) AS order_lines,
       count(*) AS reporting_groups, sum(units_sold) AS units_sold,
       sum(gross_sales_amount) AS gross_sales_amount
FROM lesson20_models.rpt_daily_sales;
COMMIT;
