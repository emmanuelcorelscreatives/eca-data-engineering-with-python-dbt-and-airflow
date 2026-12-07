# Run the lesson 24 dbt model graph

Use Python 3.12 for the tested dependency lock and a **fresh local PostgreSQL
training database**. Set `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, and, if
needed by that lab's authentication, `PGPASSWORD`. Verify your connection
before loading data; the fixture replaces rows in its two raw lab tables.
Do not use a shared warehouse or commit a connection secret. The project-local
profile reads those settings without changing your global dbt profile.

In an activated virtual environment, from this directory:

```sh
python -m pip install -r requirements.lock.txt
export DBT_SEND_ANONYMOUS_USAGE_STATS=false
# PowerShell: $env:DBT_SEND_ANONYMOUS_USAGE_STATS = 'false'
dbt debug --profiles-dir profiles
psql -X -v ON_ERROR_STOP=1 -f fixtures/lesson24.sql
dbt build --profiles-dir profiles
psql -X -v ON_ERROR_STOP=1 -f checks/lesson24_report.sql
dbt docs generate --profiles-dir profiles
```

The tested versions are Core 1.10.23 and PostgreSQL adapter 1.10.0. The original
Core 1.10.5 pair did not resolve with current transitive adapter dependencies
because of incompatible protobuf ranges. The lock records the tested Python
3.12 environment; `requirements.txt` lists the two direct dependencies, not
an equivalent reproducible lock. Do not mix it with the Airflow environment.

## Predict and reconcile

Read the raw fixture and predict the group totals before running:

| Business date | Category | Lines | Gross sales |
|---|---|---:|---:|
| 2026-10-01 | drinks | 1 | 20.00 |
| 2026-10-01 | pantry | 1 | 15.00 |
| 2026-10-02 | drinks | 1 | 12.00 |

Raw, intermediate and reporting layers should all reconcile to 3 lines and
47.00. Neither counts nor sums alone prove the right groups received the amounts.
The included group comparison checks each date/category's count and amount,
including missing or extra groups. In a **disposable copy**, try increasing one
report group's amount by 1.00 and decreasing another by 1.00. Run the two tests
with `dbt test --profiles-dir profiles --select assert_reporting_reconciles
assert_reporting_groups_match` (one command). The original grand-total test
should pass; the group test should fail with two affected groups. Rebuild the
reporting model with `dbt build --profiles-dir profiles --select
rpt_daily_category_sales` and check both again. Record real outcomes separately.

The fixture uses `order_id` plus `line_number`, a single currency, and category
reporting. It is not lesson 20's date/product model or lesson 23's net
sales/currency model. Its source `loaded_at` is local fixture arrival time.
This project does not silently adopt lesson 21's other database, physical table
names or `ingested_at` freshness contract. Use those only after adapting them
to your actual sources and delivery cadence. See [lesson 25's negative fixture
project](../../25-challenge-and-review-dbt-transformations-and-tests/practice/README.md)
for a separate intentional uniqueness failure and corrected rerun.
