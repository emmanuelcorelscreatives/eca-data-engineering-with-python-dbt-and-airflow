Data Engineering with Python, dbt and Airflow — Lesson 45: Lineage
Resource: tests/lineage_demo.sql
Purpose: One-session PostgreSQL demonstration: read the source file, retain trace keys and build versions, calculate the report, and query backward from a reporting value. The temporary tables and psql file command keep this exercise separate from the platform's reporting tables. ([postgresql.org](https://www.postgresql.org/docs/18/app-psql.html?utm_source=openai))

CREATE TEMP TABLE file_lines (
    source_line_no integer,
    order_id text,
    line_no integer,
    sold_on date,
    quantity integer,
    unit_price numeric(12, 2)
);
\copy file_lines FROM 'landing/orders_2026-10-31.csv' WITH (FORMAT csv, HEADER true)

CREATE TEMP TABLE drop_register (
    drop_id text PRIMARY KEY,
    archived_path text NOT NULL,
    source_sha256 text NOT NULL
);
INSERT INTO drop_register VALUES
    ('drop-001', 'landing/orders_2026-10-31.csv', :'source_sha256');

CREATE TEMP TABLE raw_order_lines AS
SELECT 'build-demo-01'::text AS build_id,
       'drop-001'::text AS drop_id,
       source_line_no, order_id, line_no, sold_on, quantity, unit_price
FROM file_lines;

CREATE TEMP TABLE stg_order_lines AS
SELECT build_id, drop_id, source_line_no, order_id, line_no,
       sold_on, quantity, unit_price,
       (quantity * unit_price)::numeric(12, 2) AS line_amount
FROM raw_order_lines;

CREATE TEMP TABLE report_daily_sales AS
SELECT sold_on, build_id,
       SUM(line_amount)::numeric(12, 2) AS net_sales
FROM stg_order_lines
GROUP BY sold_on, build_id;

CREATE TEMP TABLE build_record (
    build_id text PRIMARY KEY,
    ingestion_version text,
    staging_version text,
    reporting_version text,
    transform_sha256 text
);
INSERT INTO build_record VALUES
    ('build-demo-01', 'file-loader-demo-v1', 'line-amount-demo-v1',
     'daily-sum-demo-v1', :'transform_sha256');

SELECT sold_on, net_sales, build_id
FROM report_daily_sales
ORDER BY sold_on;

SELECT r.sold_on, r.net_sales, s.order_id, s.line_no,
       s.line_amount, raw.quantity, raw.unit_price,
       raw.drop_id, raw.source_line_no,
       d.archived_path, d.source_sha256
FROM report_daily_sales AS r
JOIN stg_order_lines AS s
  ON s.sold_on = r.sold_on AND s.build_id = r.build_id
JOIN raw_order_lines AS raw
  ON raw.build_id = s.build_id
 AND raw.drop_id = s.drop_id
 AND raw.source_line_no = s.source_line_no
JOIN drop_register AS d ON d.drop_id = raw.drop_id
WHERE r.sold_on = DATE '2026-10-31'
ORDER BY s.order_id, s.line_no;

SELECT (SELECT SUM(line_amount)
        FROM stg_order_lines
        WHERE sold_on = DATE '2026-10-31'
          AND build_id = 'build-demo-01') AS traced_total,
       (SELECT net_sales
        FROM report_daily_sales
        WHERE sold_on = DATE '2026-10-31'
          AND build_id = 'build-demo-01') AS reported_total;

SELECT b.*
FROM report_daily_sales AS r
JOIN build_record AS b ON b.build_id = r.build_id
WHERE r.sold_on = DATE '2026-10-31';


Verified course plan date: 2026-11-04