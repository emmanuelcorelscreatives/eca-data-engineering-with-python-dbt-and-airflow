\set ON_ERROR_STOP on
-- Missing -v scenario=... is an error, not an implicit scenario.
BEGIN;
SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '10s';
SELECT set_config('lesson21.scenario', :'scenario', true) AS training_scenario;
DO $$
DECLARE
    choice text := current_setting('lesson21.scenario');
    orders_age interval;
    products_age interval;
BEGIN
    IF choice NOT IN ('fresh', 'warn', 'error') THEN
        RAISE EXCEPTION 'scenario must be fresh, warn or error';
    END IF;
    IF current_database() <> 'retail' OR inet_client_addr() IS NOT NULL
       OR current_user <> session_user
       OR current_user <> (SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = current_database())
       OR shobj_description((SELECT oid FROM pg_database WHERE datname = current_database()), 'pg_database')
          IS DISTINCT FROM 'lesson21-disposable-training-only'
       OR (SELECT obj_description(oid, 'pg_namespace') FROM pg_namespace WHERE nspname = 'raw')
          IS DISTINCT FROM 'lesson21-owned-synthetic-arrivals' THEN
        RAISE EXCEPTION 'Not the marked owned lesson21 disposable database over a Unix socket';
    END IF;
    LOCK TABLE raw.retail_orders, raw.retail_products IN ACCESS EXCLUSIVE MODE;
    IF obj_description('raw.retail_orders'::regclass, 'pg_class') IS DISTINCT FROM 'lesson21-synthetic-only'
       OR obj_description('raw.retail_products'::regclass, 'pg_class') IS DISTINCT FROM 'lesson21-synthetic-only'
       OR (SELECT count(*) FROM raw.retail_orders) <> 1
       OR (SELECT count(*) FROM raw.retail_products) <> 1
       OR NOT EXISTS (SELECT 1 FROM raw.retail_orders WHERE training_id = 1)
       OR NOT EXISTS (SELECT 1 FROM raw.retail_products WHERE training_id = 1) THEN
        RAISE EXCEPTION 'Training relation markers or exact one-row fixtures changed; stop without replacement';
    END IF;
    orders_age := CASE choice WHEN 'warn' THEN interval '28 hours' WHEN 'error' THEN interval '32 hours' ELSE interval '0 hours' END;
    products_age := CASE choice WHEN 'warn' THEN interval '8 hours' WHEN 'error' THEN interval '10 hours' ELSE interval '0 hours' END;
    -- Explicit simulated lateness, not original production arrival history.
    UPDATE raw.retail_orders SET ingested_at = clock_timestamp() - orders_age WHERE training_id = 1;
    UPDATE raw.retail_products SET ingested_at = clock_timestamp() - products_age WHERE training_id = 1;
END $$;
COMMIT;
