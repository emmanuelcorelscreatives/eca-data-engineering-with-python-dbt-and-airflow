\set ON_ERROR_STOP on
BEGIN;
\ir guard.sql
\ir expected_input.sql
\ir assert_inputs.sql
COMMIT;
