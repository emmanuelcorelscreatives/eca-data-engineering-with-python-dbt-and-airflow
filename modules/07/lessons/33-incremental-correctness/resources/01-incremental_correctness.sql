Data Engineering with Python, dbt and Airflow — Lesson 33: Incremental correctness
Resource: incremental_correctness.sql
Purpose: Run the complete isolated PostgreSQL comparison in one existing warehouse session, or paste its sections into psql while following the demonstration.

-- Run in one psql session. These temporary tables disappear when the session ends.
CREATE TEMP TABLE retail_sample (
    line_id integer PRIMARY KEY,
    sold_on date NOT NULL,
    net_amount numeric(12,2) NOT NULL,
    changed_at timestamp NOT NULL
);

INSERT INTO retail_sample (line_id, sold_on, net_amount, changed_at) VALUES
    (101, DATE '2026-09-29', 20.00, TIMESTAMP '2026-10-01 09:00:00'),
    (102, DATE '2026-09-30', 30.00, TIMESTAMP '2026-10-01 09:00:00'),
    (103, DATE '2026-10-01', 40.00, TIMESTAMP '2026-10-01 09:00:00');
SELECT * FROM retail_sample ORDER BY line_id;

-- Previously stored incremental state.
CREATE TEMP TABLE incremental_sample AS
SELECT line_id, sold_on, net_amount FROM retail_sample;
ALTER TABLE incremental_sample ADD PRIMARY KEY (line_id);
SELECT count(*) AS line_count, sum(net_amount) AS net_total
FROM incremental_sample;

-- Correction to an older sale line.
UPDATE retail_sample
SET net_amount = 18.00,
    changed_at = TIMESTAMP '2026-10-02 10:00:00'
WHERE line_id = 101;
SELECT 'source' AS location, line_id, sold_on, net_amount
FROM retail_sample WHERE line_id = 101
UNION ALL
SELECT 'incremental' AS location, line_id, sold_on, net_amount
FROM incremental_sample WHERE line_id = 101;

-- Deliberately incorrect: selects by sale date rather than change time.
INSERT INTO incremental_sample (line_id, sold_on, net_amount)
SELECT line_id, sold_on, net_amount
FROM retail_sample
WHERE sold_on >= DATE '2026-10-02'
  AND sold_on < DATE '2026-10-03'
ON CONFLICT (line_id) DO UPDATE
SET sold_on = EXCLUDED.sold_on,
    net_amount = EXCLUDED.net_amount;
SELECT count(*) AS line_count, sum(net_amount) AS net_total
FROM incremental_sample;

-- Independent rebuild from the corrected source sample.
CREATE TEMP TABLE rebuilt_sample AS
SELECT line_id, sold_on, net_amount FROM retail_sample;
SELECT 'incremental' AS result, count(*) AS line_count,
       sum(net_amount) AS net_total
FROM incremental_sample
UNION ALL
SELECT 'rebuild' AS result, count(*) AS line_count,
       sum(net_amount) AS net_total
FROM rebuilt_sample;

-- Rows present on only one side, or with a differing reporting field.
SELECT coalesce(i.line_id, r.line_id) AS line_id,
       i.sold_on AS incremental_sold_on,
       r.sold_on AS rebuild_sold_on,
       i.net_amount AS incremental_amount,
       r.net_amount AS rebuild_amount
FROM incremental_sample AS i
FULL OUTER JOIN rebuilt_sample AS r USING (line_id)
WHERE i.line_id IS NULL OR r.line_id IS NULL
   OR i.sold_on IS DISTINCT FROM r.sold_on
   OR i.net_amount IS DISTINCT FROM r.net_amount
ORDER BY line_id;

-- Corrected selection: include rows changed in the processing window.
INSERT INTO incremental_sample (line_id, sold_on, net_amount)
SELECT line_id, sold_on, net_amount
FROM retail_sample
WHERE changed_at >= TIMESTAMP '2026-10-02 00:00:00'
  AND changed_at < TIMESTAMP '2026-10-03 00:00:00'
ON CONFLICT (line_id) DO UPDATE
SET sold_on = EXCLUDED.sold_on,
    net_amount = EXCLUDED.net_amount;

-- Repeat both comparisons after applying the correction.
SELECT coalesce(i.line_id, r.line_id) AS line_id,
       i.sold_on AS incremental_sold_on,
       r.sold_on AS rebuild_sold_on,
       i.net_amount AS incremental_amount,
       r.net_amount AS rebuild_amount
FROM incremental_sample AS i
FULL OUTER JOIN rebuilt_sample AS r USING (line_id)
WHERE i.line_id IS NULL OR r.line_id IS NULL
   OR i.sold_on IS DISTINCT FROM r.sold_on
   OR i.net_amount IS DISTINCT FROM r.net_amount
ORDER BY line_id;
SELECT 'incremental' AS result, count(*) AS line_count,
       sum(net_amount) AS net_total
FROM incremental_sample
UNION ALL
SELECT 'rebuild' AS result, count(*) AS line_count,
       sum(net_amount) AS net_total
FROM rebuilt_sample;

Verified course plan date: 2026-11-04