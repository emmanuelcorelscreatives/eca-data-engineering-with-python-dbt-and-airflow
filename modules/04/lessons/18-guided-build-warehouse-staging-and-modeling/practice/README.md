# Warehouse staging, facts and late arrivals

Use a fresh dedicated PostgreSQL lab database, not the previous exercise's
accepted records. This setup writes into `retail_demo_*` schemas. Configure
`psql` with an approved local connection profile and verify the database/host
before running. From this folder, once the lab connection is selected:

```sh
psql -X -v ON_ERROR_STOP=1 -f warehouse_setup.sql
psql -X -v ON_ERROR_STOP=1 -v run_label=baseline -f warehouse_sync.sql
psql -X -v ON_ERROR_STOP=1 -f warehouse_late.sql
psql -X -v ON_ERROR_STOP=1 -v run_label=late -f warehouse_sync.sql
psql -X -v ON_ERROR_STOP=1 -v run_label=repeat -f warehouse_sync.sql
```

`warehouse_sync.sql` uses a psql variable (`run_label`); a GUI's plain SQL
runner may not substitute it. Use a fresh label for each audit run. To reset
practice, use a fresh disposable database instead of deleting shared tables.

| Run | Accepted / staged / fact rows | Amount in each layer | Missing product references |
|---|---|---:|---:|
| Baseline | 3 / 3 / 3 | 39.50 | 1 |
| Late inputs | 4 / 4 / 4 | 44.50 | 0 |
| Repeat sync | 4 / 4 / 4 | 44.50 | 0 |

Before executing the late script, predict which line is new and which product
resolves. L4 adds a 5.00 sale with an older purchase time; product 103 supplies
the description for existing line L2. Compare actual row keys and amounts as
well as totals. A capture watermark based only on the newest purchase time
would miss L4. Here the sync reads all accepted rows and updates by business
key and strictly newer source update time. It does not implement deletion,
same-timestamp conflict handling or a source-watermark scanner.

Lesson 19's independent [join exercise](../../19-challenge-and-review-warehouse-staging-and-modeling/practice/warehouse_reconciliation.sql)
uses temporary tables and rollback. Run it with `psql -X -v ON_ERROR_STOP=1 -f`
followed by that file's path. Predict the product-only join first: it duplicates
lines 1001 and 1004, producing 6 rows and 95.00 versus 4 and 63.00. Adding the
half-open effective-date predicate restores 4 and 63.00 and one match per line
in this fixture. Real category periods can overlap or have gaps: check actual
match counts before trusting aggregates. These exact cases were run on local
PostgreSQL 16, not dbt or Airflow.
