\set ON_ERROR_STOP on
BEGIN;
\ir guard.sql
LOCK TABLE retail_stage.order_lines, retail_stage.products IN ACCESS EXCLUSIVE MODE;
\set unmatched false
\ir expected_input.sql
\ir assert_inputs.sql
-- Refuses repeated addition rather than updating/replacing prior rows.
\copy retail_stage.order_lines FROM 'fixtures/unmatched_order_line.csv' WITH (FORMAT csv, HEADER true)
INSERT INTO expected_input VALUES ('L5','O4','2026-10-02','P99',2,7.50);
\ir assert_inputs.sql
COMMIT;
