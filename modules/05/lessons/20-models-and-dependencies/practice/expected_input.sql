CREATE TEMP TABLE expected_input (
    order_line_id text, order_id text, order_date date, product_id text,
    quantity integer, unit_price numeric(12,2)
) ON COMMIT DROP;
INSERT INTO expected_input VALUES
    ('L1','O1','2026-10-01','P10',2,10.00),
    ('L2','O1','2026-10-01','P10',1,10.00),
    ('L3','O2','2026-10-01','P20',3,4.00),
    ('L4','O3','2026-10-02','P10',1,5.00);
\if :unmatched
INSERT INTO expected_input VALUES ('L5','O4','2026-10-02','P99',2,7.50);
\endif
