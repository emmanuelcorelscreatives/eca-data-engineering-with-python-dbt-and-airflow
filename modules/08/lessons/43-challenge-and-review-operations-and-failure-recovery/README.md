# 43. Challenge and review: Operations and failure recovery

[Course index](../../../../README.md)

## Learning objective

Use the runbook to identify a changed failure boundary and verify the data after recovery.

## Materials

- [orders_2026-10-31.csv](resources/01-orders_2026-10-31.csv) — Controlled three-line input for calculating recovery expectations independently of the warehouse.
- [recovery_checks.sql](resources/02-recovery_checks.sql) — PostgreSQL verification queries for a practice schema whose accepted rows and reporting tables use the named columns.
- [Recovery runbook branch and evidence sheet](resources/03-Recovery-runbook-branch-and-evidence-sheet.txt) — Record the changed failure boundary, the narrowly scoped recovery, and observed data checks.
- [Independent recovery challenge worksheet](resources/04-Independent-recovery-challenge-worksheet.txt) — Guide approximately 85 minutes of independent practice on a changed API-extraction failure boundary.

## Check your understanding

The runbook identifies the failed boundary and supports a verified recovery.

## Next lesson

Next, run the complete platform through normal, malformed and late drops.

## Local PostgreSQL reference exercise

Use a new disposable PostgreSQL 16 database. Do not reuse lesson 42's database.
From this lesson's `practice/` directory, set the standard `PG*` variables for
that new database and run:

```sh
psql -X -v ON_ERROR_STOP=1 -f seed_baseline.sql
psql -X -v ON_ERROR_STOP=1 -f recovery_checks.sql
psql -X -v ON_ERROR_STOP=1 -f replay_solution.sql
psql -X -v ON_ERROR_STOP=1 -f recovery_checks.sql
```

[Input CSV](practice/orders_2026-10-31.csv) · [Baseline setup](practice/seed_baseline.sql) ·
[Check queries](practice/recovery_checks.sql) · [SQL reference solution](practice/replay_solution.sql).

Before replay, expect date and reporting **1 / 12.00** and drop **0 / 0.00**.
Calculate the drop first: `2 × 10.00 + 1 × 5.00 + 3 × 7.00 = 46.00` for the
three distinct lines. After replay, expect drop **3 / 46.00**, date and
reporting **4 / 58.00**, and no duplicate keys. Repeat the replay: the result
must not change. On a scratch copy, try changing one price while keeping the
same keys; the exact-input check should abort before reporting changes. A
conflicting stored row under a matching key must likewise stop publication
rather than silently accepting different contents.

This local solution checks the database boundary only. It does not simulate
an inaccessible landing path, an API page failure or Airflow task clearing.
Use the two original worksheets for those separate controlled exercises;
record real task, access, request and failure evidence rather than substituting
SQL snapshots for it. Successful landing is not a reason to clear that task.

The local SQL reference was tested on PostgreSQL 16: fresh baseline, successful
replay, stable repeat, changed-source rejection, conflicting-persisted-row
rejection and restored exact rows. These checks do not establish completion
of the separate access-failure and paginated-API exercises.
