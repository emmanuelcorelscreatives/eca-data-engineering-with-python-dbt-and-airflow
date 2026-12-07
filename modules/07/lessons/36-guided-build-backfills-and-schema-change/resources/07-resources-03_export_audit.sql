Data Engineering with Python, dbt and Airflow — Lesson 36: Guided build: Backfills and schema change
Resource: resources/03_export_audit.sql
Purpose: Export a stable, readable before-and-after record after both interval replays.

SELECT interval_date, phase, row_count, gross_total, source_file
FROM retail_replay.audit
ORDER BY interval_date, CASE phase WHEN 'before' THEN 0 ELSE 1 END;


Verified course plan date: 2026-11-04