\set ON_ERROR_STOP on
BEGIN;
\ir guard.sql
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_namespace WHERE nspname IN ('retail_stage', 'lesson20_models'))
       OR EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
                  WHERE n.nspname NOT IN ('pg_catalog', 'information_schema')
                    AND n.nspname NOT LIKE 'pg_toast%' AND n.nspname NOT LIKE 'pg_temp%') THEN
        RAISE EXCEPTION 'Existing schemas or user relations must be preserved; use a new empty lab';
    END IF;
END $$;
CREATE SCHEMA retail_stage;
CREATE SCHEMA lesson20_models;
COMMENT ON SCHEMA retail_stage IS 'lesson20-synthetic-inputs';
COMMENT ON SCHEMA lesson20_models IS 'lesson20-owned-models';
CREATE TABLE retail_stage.order_lines (
    order_line_id text PRIMARY KEY,
    order_id text NOT NULL,
    order_date date NOT NULL,
    product_id text NOT NULL,
    quantity integer NOT NULL CHECK (quantity > 0),
    unit_price numeric(12,2) NOT NULL CHECK (unit_price >= 0)
);
CREATE TABLE retail_stage.products (
    product_id text PRIMARY KEY,
    product_name text NOT NULL
);
COMMENT ON TABLE retail_stage.order_lines IS 'lesson20-synthetic-only';
COMMENT ON TABLE retail_stage.products IS 'lesson20-synthetic-only';
-- Intentionally no foreign key: the left-join exercise retains an unmatched line.
\copy retail_stage.products FROM 'fixtures/products.csv' WITH (FORMAT csv, HEADER true)
\copy retail_stage.order_lines FROM 'fixtures/order_lines.csv' WITH (FORMAT csv, HEADER true)
COMMIT;
