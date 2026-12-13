\set ON_ERROR_STOP on
BEGIN READ ONLY;
\ir guard.sql
DO $$
BEGIN
    IF (SELECT obj_description(oid, 'pg_namespace') FROM pg_namespace WHERE nspname = 'retail_docs_input')
          IS DISTINCT FROM 'lesson23-synthetic-inputs'
       OR (SELECT obj_description(oid, 'pg_namespace') FROM pg_namespace WHERE nspname = 'lesson23_models')
          IS DISTINCT FROM 'lesson23-owned-models'
       OR obj_description('retail_docs_input.order_lines'::regclass, 'pg_class') IS DISTINCT FROM 'lesson23-synthetic-only'
       OR EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
                  WHERE n.nspname = 'lesson23_models') THEN
        RAISE EXCEPTION 'Wrong training markers or model schema not empty';
    END IF;
    IF EXISTS (
        WITH expected(order_line_id, order_id, order_date, currency_code, line_net_amount) AS (
            VALUES ('L1','O1',DATE '2026-10-01','USD',20.00),
                   ('L2','O1',DATE '2026-10-01','USD',7.50),
                   ('L3','O2',DATE '2026-10-01','EUR',9.25),
                   ('L4','O3',DATE '2026-10-02','USD',5.50),
                   ('L5','O4',DATE '2026-10-02','EUR',3.00)
        )
        (SELECT * FROM expected EXCEPT ALL SELECT * FROM retail_docs_input.order_lines)
        UNION ALL
        (SELECT * FROM retail_docs_input.order_lines EXCEPT ALL SELECT * FROM expected)
    ) THEN
        RAISE EXCEPTION 'Exact independent fixture rows differ';
    END IF;
END $$;
COMMIT;
