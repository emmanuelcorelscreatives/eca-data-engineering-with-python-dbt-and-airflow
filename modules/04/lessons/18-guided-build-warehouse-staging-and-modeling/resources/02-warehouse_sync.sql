Data Engineering with Python, dbt and Airflow — Lesson 18: Guided build: Warehouse staging and modeling
Resource: warehouse_sync.sql
Purpose: Move current accepted rows through staging into the product dimension and order-line fact, and retain a calculated comparison for a supplied run label.

BEGIN;

INSERT INTO retail_demo_staging.products
    (product_id, product_name, source_updated_at, source_drop_id)
SELECT product_id, product_name, source_updated_at, source_drop_id
FROM retail_demo_accepted.products
ON CONFLICT (product_id) DO UPDATE SET
    product_name = EXCLUDED.product_name,
    source_updated_at = EXCLUDED.source_updated_at,
    source_drop_id = EXCLUDED.source_drop_id
WHERE EXCLUDED.source_updated_at > retail_demo_staging.products.source_updated_at;

INSERT INTO retail_demo_staging.order_lines
    (line_id, order_id, product_id, purchased_at, quantity,
     unit_price, line_amount, source_updated_at, source_drop_id)
SELECT order_line_id, order_id, product_id, purchased_at, quantity,
       unit_price, quantity * unit_price, source_updated_at, source_drop_id
FROM retail_demo_accepted.order_lines
ON CONFLICT (line_id) DO UPDATE SET
    order_id = EXCLUDED.order_id,
    product_id = EXCLUDED.product_id,
    purchased_at = EXCLUDED.purchased_at,
    quantity = EXCLUDED.quantity,
    unit_price = EXCLUDED.unit_price,
    line_amount = EXCLUDED.line_amount,
    source_updated_at = EXCLUDED.source_updated_at,
    source_drop_id = EXCLUDED.source_drop_id
WHERE EXCLUDED.source_updated_at > retail_demo_staging.order_lines.source_updated_at;

INSERT INTO retail_demo_mart.dim_products
    (product_id, product_name, source_updated_at, source_drop_id)
SELECT product_id, product_name, source_updated_at, source_drop_id
FROM retail_demo_staging.products
ON CONFLICT (product_id) DO UPDATE SET
    product_name = EXCLUDED.product_name,
    source_updated_at = EXCLUDED.source_updated_at,
    source_drop_id = EXCLUDED.source_drop_id
WHERE EXCLUDED.source_updated_at > retail_demo_mart.dim_products.source_updated_at;

INSERT INTO retail_demo_mart.fact_order_lines
    (line_id, order_id, product_id, purchased_at, quantity,
     unit_price, line_amount, source_updated_at, source_drop_id)
SELECT line_id, order_id, product_id, purchased_at, quantity,
       unit_price, line_amount, source_updated_at, source_drop_id
FROM retail_demo_staging.order_lines
ON CONFLICT (line_id) DO UPDATE SET
    order_id = EXCLUDED.order_id,
    product_id = EXCLUDED.product_id,
    purchased_at = EXCLUDED.purchased_at,
    quantity = EXCLUDED.quantity,
    unit_price = EXCLUDED.unit_price,
    line_amount = EXCLUDED.line_amount,
    source_updated_at = EXCLUDED.source_updated_at,
    source_drop_id = EXCLUDED.source_drop_id
WHERE EXCLUDED.source_updated_at > retail_demo_mart.fact_order_lines.source_updated_at;

INSERT INTO retail_demo_audit.build_comparisons
    (run_label, input_count, staging_count, fact_count,
     input_total, staging_total, fact_total, pending_product_count)
SELECT :'run_label'::text,
       (SELECT COUNT(*) FROM retail_demo_accepted.order_lines),
       (SELECT COUNT(*) FROM retail_demo_staging.order_lines),
       (SELECT COUNT(*) FROM retail_demo_mart.fact_order_lines),
       (SELECT COALESCE(SUM(quantity * unit_price), 0)::numeric(16,2)
          FROM retail_demo_accepted.order_lines),
       (SELECT COALESCE(SUM(line_amount), 0)::numeric(16,2)
          FROM retail_demo_staging.order_lines),
       (SELECT COALESCE(SUM(line_amount), 0)::numeric(16,2)
          FROM retail_demo_mart.fact_order_lines),
       (SELECT COUNT(*)
          FROM retail_demo_mart.fact_order_lines AS f
          LEFT JOIN retail_demo_mart.dim_products AS d
            ON d.product_id = f.product_id
         WHERE d.product_id IS NULL);

COMMIT;

SELECT run_label, input_count, staging_count, fact_count,
       input_total, staging_total, fact_total, pending_product_count
FROM retail_demo_audit.build_comparisons
WHERE run_label = :'run_label';

SELECT f.line_id, f.order_id, f.purchased_at, f.product_id,
       COALESCE(d.product_name, 'Pending product') AS product_name,
       f.line_amount, f.source_drop_id
FROM retail_demo_mart.fact_order_lines AS f
LEFT JOIN retail_demo_mart.dim_products AS d
  ON d.product_id = f.product_id
ORDER BY f.line_id;

Verified course plan date: 2026-11-04