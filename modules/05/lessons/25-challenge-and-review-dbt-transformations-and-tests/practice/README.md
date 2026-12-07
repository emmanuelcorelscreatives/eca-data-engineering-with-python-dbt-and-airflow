# Prove that the uniqueness test targets the right key

Use the [lesson 24 environment](../../24-guided-build-dbt-transformations-and-tests/practice/README.md)
and your dedicated PostgreSQL lab database. This project writes to
`retail_lesson25` and optionally its dbt audit schema. Start in a disposable
working copy; the tracked project starts deliberately misconfigured. Run each
command from this directory with `--profiles-dir profiles`.

1. Run `dbt seed --profiles-dir profiles`, then `dbt run --profiles-dir profiles
   --select qa_orders_fixture`. The model starts with the negative seed.
2. Run `dbt test --profiles-dir profiles --select qa_orders_fixture`. Predict
   why it passes: the test wrongly targets the unique `customer_id` values.
3. Copy the contents of `variants/corrected-configuration.yml.txt` over
   `models/qa_orders_fixture.yml`. Do not edit either seed. Run the same test
   again. It should return a test failure (one duplicated order key, `1002`,
   appearing twice). Follow the original handout's diagnostic query; preserve
   `target/run_results.json` before another invocation overwrites it.
4. Copy `variants/passing-rerun.sql.txt` over `models/qa_orders_fixture.sql`.
   Run the model again, then the **same** corrected test. It should pass. Save a
   separate result receipt; do not change the test to explain away the error.

The variants in this exercise are inert text until copied; dbt reads only the
active model and properties files. `variants/initial-misconfiguration.yml.txt`
plus `variants/negative-run.sql.txt` restore the disposable starting state.
This is the original duplicate-key exercise; the independent relationship
challenge in the review sheet has a different input contract.
