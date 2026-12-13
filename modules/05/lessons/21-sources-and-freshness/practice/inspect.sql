\set ON_ERROR_STOP on
BEGIN READ ONLY;
SET LOCAL statement_timeout = '10s';
SET LOCAL lock_timeout = '3s';
SET LOCAL TIME ZONE 'UTC';
WITH arrivals AS (
    SELECT 'orders' AS source, max(ingested_at) AS max_loaded_at,
           count(*) AS training_rows, 26 AS warn_hours, 30 AS error_hours FROM raw.retail_orders
    UNION ALL
    SELECT 'product_catalog', max(ingested_at), count(*), 7, 9 FROM raw.retail_products
), observed AS (
    SELECT *, clock_timestamp() AS checked_at FROM arrivals
)
SELECT *, checked_at - max_loaded_at AS actual_age,
       CASE WHEN max_loaded_at IS NULL THEN 'missing'
            WHEN checked_at - max_loaded_at > make_interval(hours => error_hours) THEN 'error'
            WHEN checked_at - max_loaded_at > make_interval(hours => warn_hours) THEN 'warn'
            ELSE 'pass' END AS predicted_freshness
FROM observed ORDER BY source;
COMMIT;
