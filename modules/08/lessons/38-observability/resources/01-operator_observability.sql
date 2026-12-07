Data Engineering with Python, dbt and Airflow — Lesson 38: Observability
Resource: operator_observability.sql
Purpose: Runnable PostgreSQL practice report showing arrival freshness, row counts, reject volume, and example run states for three explicitly sampled retail observations.

\pset null '[missing]'
SET TIME ZONE 'UTC';

-- Practice observations only. Replace the sample CTE with recorded
-- expectations and audit measurements when adapting this view.
CREATE TEMP VIEW operator_observability AS
WITH sample AS (
    SELECT *
    FROM (VALUES
        (
            'orders_file',
            current_timestamp - interval '2 days',
            current_timestamp - interval '23 hours',
            current_timestamp - interval '1 day',
            122, 120, 2, 120,
            'sample_orders_previous', 'success'
        ),
        (
            'orders_file',
            current_timestamp - interval '1 day',
            current_timestamp - interval '30 minutes',
            NULL::timestamptz,
            NULL::integer, NULL::integer, NULL::integer, NULL::integer,
            'sample_orders_missing', 'failed'
        ),
        (
            'product_api',
            current_timestamp - interval '1 day',
            current_timestamp - interval '1 hour',
            current_timestamp - interval '2 hours',
            84, 80, 4, 79,
            'sample_products_recent', 'failed'
        )
    ) AS s(
        source_name, interval_start, expected_by, arrived_at,
        input_count, accepted_count, rejected_count, loaded_count,
        run_id, run_state
    )
),
signals AS (
    SELECT
        s.*,
        max(arrived_at) OVER (PARTITION BY source_name) AS last_arrival_at
    FROM sample AS s
)
SELECT
    source_name,
    interval_start,
    expected_by,
    arrived_at,
    last_arrival_at,
    round(
        extract(epoch FROM (current_timestamp - last_arrival_at)) / 60,
        1
    ) AS minutes_since_last_arrival,
    CASE
        WHEN arrived_at IS NULL AND current_timestamp > expected_by THEN 'late'
        WHEN arrived_at IS NULL THEN 'awaiting'
        WHEN arrived_at > expected_by THEN 'late'
        ELSE 'on_time'
    END AS arrival_status,
    input_count,
    accepted_count,
    rejected_count,
    loaded_count,
    CASE
        WHEN input_count > 0 THEN
            round(100.0 * rejected_count / input_count, 1)
        ELSE NULL
    END AS reject_percent,
    CASE
        WHEN input_count IS NULL THEN 'not_measured'
        WHEN input_count <> accepted_count + rejected_count THEN 'check_partition'
        WHEN loaded_count IS DISTINCT FROM accepted_count THEN 'check_load'
        ELSE 'balanced'
    END AS count_status,
    run_id,
    run_state
FROM signals;

-- Read all four signal families together.
SELECT *
FROM operator_observability
ORDER BY source_name, interval_start;

-- Inspect expected intervals with late or missing delivery.
SELECT source_name, interval_start, expected_by, arrived_at,
       last_arrival_at, arrival_status, run_id, run_state
FROM operator_observability
WHERE arrival_status = 'late'
ORDER BY source_name, interval_start;

-- Inspect unmeasured or mismatched counts.
SELECT source_name, interval_start, input_count, accepted_count,
       rejected_count, loaded_count, reject_percent, count_status,
       run_id, run_state
FROM operator_observability
WHERE count_status <> 'balanced'
ORDER BY source_name, interval_start;

-- Run from a terminal with your established warehouse connection:
-- psql -X -v ON_ERROR_STOP=1 -f operator_observability.sql

Verified course plan date: 2026-11-04