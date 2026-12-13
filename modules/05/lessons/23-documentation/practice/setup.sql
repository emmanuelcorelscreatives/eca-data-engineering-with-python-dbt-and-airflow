\set ON_ERROR_STOP on
BEGIN;
\ir guard.sql
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_namespace WHERE nspname IN ('retail_docs_input', 'lesson23_models'))
       OR EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
                  WHERE n.nspname NOT IN ('pg_catalog', 'information_schema')
                    AND n.nspname NOT LIKE 'pg_toast%' AND n.nspname NOT LIKE 'pg_temp%') THEN
        RAISE EXCEPTION 'Existing schemas or user relations must be preserved; use a new empty lab';
    END IF;
END $$;
CREATE SCHEMA retail_docs_input;
CREATE SCHEMA lesson23_models;
COMMENT ON SCHEMA retail_docs_input IS 'lesson23-synthetic-inputs';
COMMENT ON SCHEMA lesson23_models IS 'lesson23-owned-models';
CREATE TABLE retail_docs_input.order_lines (
    order_line_id text PRIMARY KEY,
    order_id text NOT NULL,
    order_date date NOT NULL,
    currency_code text NOT NULL,
    line_net_amount numeric(12,2) NOT NULL
);
COMMENT ON TABLE retail_docs_input.order_lines IS 'lesson23-synthetic-only';
\copy retail_docs_input.order_lines FROM 'fixtures/order_lines.csv' WITH (FORMAT csv, HEADER true)
COMMIT;
