\set ON_ERROR_STOP on
BEGIN;
SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '10s';
DO $$
BEGIN
    IF current_database() <> 'retail' OR inet_client_addr() IS NOT NULL
       OR current_user <> session_user
       OR current_user <> (SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = current_database())
       OR shobj_description((SELECT oid FROM pg_database WHERE datname = current_database()), 'pg_database')
          IS DISTINCT FROM 'lesson21-disposable-training-only' THEN
        RAISE EXCEPTION 'Requires owned disposable retail database marked for lesson21 over a private Unix socket';
    END IF;
    IF EXISTS (SELECT 1 FROM pg_namespace WHERE nspname = 'raw')
       OR EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
                  WHERE n.nspname NOT IN ('pg_catalog', 'information_schema')
                    AND n.nspname NOT LIKE 'pg_toast%' AND n.nspname NOT LIKE 'pg_temp%') THEN
        RAISE EXCEPTION 'Requires empty disposable database; existing raw schema or user relations must be preserved';
    END IF;
END $$;
CREATE SCHEMA raw;
COMMENT ON SCHEMA raw IS 'lesson21-owned-synthetic-arrivals';
CREATE TABLE raw.retail_orders (
    training_id integer PRIMARY KEY,
    ingested_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE TABLE raw.retail_products (
    training_id integer PRIMARY KEY,
    ingested_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
COMMENT ON TABLE raw.retail_orders IS 'lesson21-synthetic-only';
COMMENT ON TABLE raw.retail_products IS 'lesson21-synthetic-only';
-- Defaults record when these learner inserts actually run, not a saved timestamp.
INSERT INTO raw.retail_orders (training_id) VALUES (1);
INSERT INTO raw.retail_products (training_id) VALUES (1);
COMMIT;
