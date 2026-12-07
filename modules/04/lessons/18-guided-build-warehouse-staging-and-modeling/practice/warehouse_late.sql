INSERT INTO retail_demo_accepted.products
    (product_id, product_name, source_updated_at, source_drop_id)
VALUES
    ('103', 'Travel mug', '2026-10-04 08:00:00+00', 'drop-20261004')
ON CONFLICT (product_id) DO NOTHING;

INSERT INTO retail_demo_accepted.order_lines
    (order_line_id, order_id, product_id, purchased_at, quantity,
     unit_price, source_updated_at, source_drop_id)
VALUES
    ('L4', 'O3', '101', '2026-09-30 16:00:00+00', 1,
     5.00, '2026-10-04 08:00:00+00', 'drop-20261004')
ON CONFLICT (order_line_id) DO NOTHING;
