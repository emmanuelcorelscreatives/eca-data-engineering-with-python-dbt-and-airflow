# Backfill and compatible schema-change lab

## Safety and setup

Use Python 3.12 (standard library), PostgreSQL 16 and its `psql` client. Create a
**new disposable local database** named `retail_backfill_lab`; use your local
administrator's normal procedure. Set `PGHOST`, `PGPORT`, `PGUSER` and
`PGDATABASE` for that database. Do not copy credentials into Git. These scripts
TRUNCATE the two `retail_replay` practice tables when seeding. Never use a shared
or production database. Run all commands below from this `practice/` directory.
No Airflow scheduler, provider, dbt environment or external API is required.

```sh
export PGDATABASE=retail_backfill_lab
psql -X -v ON_ERROR_STOP=1 -f resources/00_seed.sql
python3 resources/check_drop.py resources/late_orders_2026-10-14.csv 2026-10-14
psql -X -v ON_ERROR_STOP=1 -f resources/01_late.sql
python3 resources/check_drop.py resources/changed_orders_2026-10-15.csv 2026-10-15
psql -X -v ON_ERROR_STOP=1 -f resources/02_changed.sql
psql -X -v ON_ERROR_STOP=1 -f resources/03_export_audit.sql
```

Stop on **any nonzero exit**. Never replay a drop rejected by Python. The SQL
files depend on the normalized CSV's relative path and are psql scripts, not
SQL that can be pasted unmodified into any database UI. `03_export_audit.sql`
displays rows; to save a local text transcript redirect psql output to a local
file. It does not create a video, downloadable package or production report.

## Expected results and exact row checks

| Date | Seed rows / total | Accepted replay rows / total |
|---|---|---|
| 2026-10-14 | 2 / 65.00 | 3 / 85.00 |
| 2026-10-15 | 1 / 12.50 | 2 / 20.00 |

The final keys and amounts must be `O-101:40.00`, `O-102:30.00`, `O-103:15.00`,
`O-201:12.50`, `O-202:7.50`. Inspect actual rows, not just matching totals:

```sh
psql -X -v ON_ERROR_STOP=1 -c 'SELECT order_id,sold_on,amount,source_file FROM retail_replay.orders ORDER BY order_id'
```

Each input is a **complete snapshot of its selected day**, not a delta. Replaying
it deletes and replaces that day in one transaction. Re-run both validators
and replay files without re-seeding: keys, values and audit rows must stay
unchanged. The `before` audit row is the first baseline; `after` is the most
recent successful replay, not a complete per-run event history. October 15's
optional `coupon_code` is explicitly permitted and retained in the original
source evidence but is not part of the three-column reporting contract.

## Exercises and solution checks

Work on copies, never modify the provided source drops. Introduce one defect at
a time: undeclared column, duplicate key, wrong date, NaN, negative amount,
more than two nonzero decimal places, amount above 9999999999.99, empty snapshot,
extra CSV field or duplicate header. Each must return exit 1, retain the rejected
input and decision, and remove only that date's mutable normalized working alias.
Do not run SQL after that rejection. Restore acceptance by validating the
unchanged good source; its SQL replay must still yield the exact rows above.

For a rollback challenge in this disposable database only, give a canonical
October 14 snapshot the key `O-201`, already owned by October 15. Validation
alone cannot know database-wide key ownership. The SQL insert must fail on the
global primary key; the transaction must preserve both dates and audit rows.
Use `ON_ERROR_STOP=1` in a fresh psql process so failure closes/rolls back the
transaction. Restore the good snapshot and replay it successfully.

## Evidence and limits

Each validation saves a new `evidence/attempt-<id>/` containing `source.csv`,
`decision.json`, and, if accepted, `normalized.csv`. Source and normalized hashes
bind the recorded bytes. Parsing uses the same captured source bytes as hashing,
not a second read. Rejection leaves earlier attempt directories intact. Working
aliases `normalized_<date>.csv` and `decision_<date>.json` are replaced individually;
this is **not** an atomic multi-file transaction or a concurrent publication
protocol. Use one writer, frozen files and sequential validation then replay.
Attempt files are append-by-convention local evidence, not tamper-proof storage.
The SQL advisory lock serializes the same interval's replay, not all external
writers or CSV producers. Keep evidence locally (Git ignores it).

Verified on Python 3.12 / PostgreSQL 16: both good drops, stable repeats, ten
validator rejection cases, seven SQL rollback cases, and unchanged prior attempt
hashes. No production database, scheduled run or platform recovery was tested.
Lesson 37 is a separate file-review fixture with different dates/column names;
it is not an automatic continuation or proof of this database's publication.
