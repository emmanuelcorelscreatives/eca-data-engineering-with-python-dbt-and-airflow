\pset pager off
\echo Accepted orders by source fingerprint
SELECT source_sha256, count(*) AS accepted_count,
       coalesce(sum(total), 0) AS accepted_total
FROM recovery_lab.accepted_orders
GROUP BY source_sha256
ORDER BY source_sha256;

\echo Duplicate source-and-order keys
SELECT source_sha256, order_id, count(*) AS copies
FROM recovery_lab.accepted_orders
GROUP BY source_sha256, order_id
HAVING count(*) > 1
ORDER BY source_sha256, order_id;

\echo Published reporting rows
SELECT source_sha256, order_count, order_total
FROM recovery_lab.reporting
ORDER BY source_sha256;
