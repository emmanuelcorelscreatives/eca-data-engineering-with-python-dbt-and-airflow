SELECT interval_date, phase, row_count, gross_total, source_file
FROM retail_replay.audit
ORDER BY interval_date, CASE phase WHEN 'before' THEN 0 ELSE 1 END;
