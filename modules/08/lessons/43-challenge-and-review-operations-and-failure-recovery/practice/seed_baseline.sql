-- Fresh, disposable local database only. Fails if these schemas already exist.
BEGIN;
CREATE SCHEMA warehouse;
CREATE SCHEMA reporting;
CREATE TABLE warehouse.accepted_order_lines (
    order_date date NOT NULL,
    source_drop_id text NOT NULL,
    order_id text NOT NULL,
    line_id integer NOT NULL CHECK (line_id > 0),
    quantity integer NOT NULL CHECK (quantity > 0),
    unit_price numeric(10,2) NOT NULL CHECK (unit_price >= 0),
    PRIMARY KEY (order_date, order_id, line_id)
);
CREATE TABLE reporting.daily_sales (
    sales_date date PRIMARY KEY,
    order_line_count bigint NOT NULL,
    sales_amount numeric(12,2) NOT NULL
);
INSERT INTO warehouse.accepted_order_lines VALUES ('2026-10-31', 'baseline', 'O-BASE', 1, 1, 12.00);
INSERT INTO reporting.daily_sales VALUES ('2026-10-31', 1, 12.00);
COMMIT;
