BEGIN;
CREATE SCHEMA IF NOT EXISTS retail_lesson24_raw;
CREATE TABLE IF NOT EXISTS retail_lesson24_raw.products (
    product_id text NOT NULL,
    category text NOT NULL,
    loaded_at timestamptz NOT NULL
);
CREATE TABLE IF NOT EXISTS retail_lesson24_raw.order_lines (
    order_id text NOT NULL,
    line_number integer NOT NULL,
    order_date date NOT NULL,
    product_id text NOT NULL,
    quantity integer NOT NULL,
    unit_price numeric(12, 2) NOT NULL,
    loaded_at timestamptz NOT NULL
);
TRUNCATE TABLE retail_lesson24_raw.order_lines, retail_lesson24_raw.products;
INSERT INTO retail_lesson24_raw.products
    (product_id, category, loaded_at)
VALUES
    ('P01', 'drinks', current_timestamp),
    ('P02', 'pantry', current_timestamp);
INSERT INTO retail_lesson24_raw.order_lines
    (order_id, line_number, order_date, product_id, quantity, unit_price, loaded_at)
VALUES
    ('O1001', 1, DATE '2026-10-01', 'P01', 2, 10.00, current_timestamp),
    ('O1001', 2, DATE '2026-10-01', 'P02', 1, 15.00, current_timestamp),
    ('O1002', 1, DATE '2026-10-02', 'P01', 3, 4.00, current_timestamp);
COMMIT;
