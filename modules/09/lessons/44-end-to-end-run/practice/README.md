# Connected retail capstone: file + controlled API → dbt → gated reporting

This lab joins the operating patterns taught earlier into one **new, explicit
contract**. It does not pretend that the earlier standalone fixtures share a
business-key map. Use Python 3.12 and PostgreSQL 16 on a local disposable system.
No production connections, paid API calls or platform worker changes are needed.

## Contract and expected results

An order has `order_id`, `order_date`, positive integer `quantity`, nonnegative
cent-precision `unit_price`, and timezone-aware `updated_at`. Each fixture order
is one complete order, not an order line. Value is quantity × price; no tax,
discount, currency conversion or refunds are modeled. This capstone's file and
API IDs share a single business-key namespace. The controlled API supplies
`A200` once, worth 5.00; its bytes remain unchanged on every run. No catalog joins
or invented SKU mappings are needed. API rows pass the same typed checks.

Keep the three supplied file fixtures byte-identical and process normal,
malformed and late in that order. Valid rows in the malformed drop are accepted;
`R103` is retained as a rejection with `quantity=oops`. The late drop is an
**update event**, not a full-day snapshot: newer `updated_at` wins per order.
Equal-version disagreements fail the dbt ambiguity test rather than silently
picking an authoritative value. It is safe to repeat the same source bytes.

| Stage | Current file orders / value | API orders / value | All current orders / value |
|---|---|---|---|
| Normal | 2 / 35.00 | 1 / 5.00 | 3 / 40.00 |
| Malformed | 3 / 42.00 | 1 / 5.00 | 4 / 47.00 |
| Late correction | 3 / 52.00 | 1 / 5.00 | 4 / 57.00 |

Those file-only values preserve the original lesson's 35/42/52 expectations.
The five accepted **events** at the end comprise four current orders and the
older R100 version. One rejected event remains inspectable. Reporting has one
row per business date; its totals must match the current-order grain, not the
append-only event count.

## Setup and run

Read the [full route](../../../../../LAB-ROUTE.md) before using this isolated
lab. From this `practice/` directory:

1. Create a **new empty local PostgreSQL database** and a role with permission
   to create/write schemas in it. Set `PGHOST`, `PGPORT`, `PGUSER`, `PGDATABASE`
   (and private `PGPASSWORD` only if required). The checker rejects nonlocal
   hosts and existing user tables. Never use a shared database.
2. Create two isolated environments. Install the locked Airflow/PostgreSQL
   dependencies from lesson 42 in the first, and the dbt lock from lesson 24 in
   the second. These environments are separate because their dependency
   graphs are not asserted compatible. Use absolute environment paths when
   invoking the checker; it starts Airflow with a new SQLite metadata home.

On Ubuntu 24.04 with the system Python 3.12, install `python3.12-venv`
on your own training machine if `venv` reports that `ensurepip` is missing
(or ask your lab administrator). If both matching locked environments are
already provided, skip environment creation and use their actual executable
paths below. Keep Airflow and dbt in separate environments.

```sh
python3.12 -m venv .venv-airflow
.venv-airflow/bin/python -m pip install -r ../../../../08/lessons/42-guided-build-operations-and-failure-recovery/practice/requirements.lock
python3.12 -m venv .venv-dbt
.venv-dbt/bin/python -m pip install -r ../../../../05/lessons/24-guided-build-dbt-transformations-and-tests/practice/requirements.lock.txt
.venv-airflow/bin/python -m pip check
.venv-dbt/bin/python -m pip check
.venv-airflow/bin/python check_capstone.py evidence --dbt "$PWD/.venv-dbt/bin/dbt"
```

Use a fresh output directory on each full test. The commands above run real
Airflow tasks locally via `DAG.test`, a real loopback HTTP fixture, PostgreSQL
writes and dbt build/tests. There is no scheduler or persistent web service.
The API server is shut down on completion or failure. PostgreSQL is supplied by
your local setup: stop only your disposable instance after inspection, never a
shared service. Do not run multiple checkers against the same database.

## Pipeline and failure gate

`setup → (ingest_file + ingest_api) → dbt_build → publish_reporting`.
Each ingestion archives the exact source bytes before parsing. The source SHA,
row number, first ingestion run and ingestion-code SHA travel with accepted
events into `current_orders`; rejected rows keep original fields and reasons.
A separate dbt process builds candidate tables and runs tests. Only the final
task updates `capstone.reporting` after all prerequisites succeed.

The checker runs five distinct Airflow dates so all attempts are retained:
normal, malformed, deliberately blocked late publication, corrected late
publication, and repeat. Airflow labels do not change the October 1 business
slice. During the blocked attempt, the newer event and candidate models may
exist, but the last valid **published report** must remain 4 / 47.00. Removing
the deliberate publication block and repeating unchanged sources publishes
4 / 57.00 without duplicating events. These are separate test attempts, not a
claim to have tested clearing the same run in a scheduler/UI.

## Evidence and exercises

The checker asserts task states, exact current keys/amounts, retained rejection,
source hashes, dbt artifacts and repeat stability. Inspect `result.json`, the
five named logs/state JSONs, `landing/` and each `builds/<run>/target/` manifest
and run_results. Treat nonzero exit or a missing final result as incomplete.

```sql
SELECT order_id, quantity, unit_price, order_amount, source_sha256, source_row,
       source_kind, ingestion_run, code_sha256
FROM capstone_models.current_orders ORDER BY order_id;
SELECT original_row, reason FROM capstone.rejects;
SELECT * FROM capstone.reporting;
```

Final rows: A200 5.00, R100 30.00, R101 15.00, R102 7.00. Use R100's source SHA
and row number to find the exact late-drop bytes in `capstone.sources`; use the
report's artifact directory for the executed dbt build and dependency manifest.
Record `git rev-parse HEAD` and intended changes separately for the release.
The ingestion-code SHA identifies the loaded file, not the entire Git revision.
Only trace a published value against `current_orders` when the current build
and publishing run agree. After a later blocked build, the candidate table may
be newer than the report. Record that distinction; an old manifest plus a new
candidate table is not a historical snapshot of previously published rows.

Exercises: on new disposable copies, try equal-timestamp conflicting amounts;
assert dbt fails and publication stays unchanged. Test an unreachable loopback
API endpoint; publication must be blocked. Save failed logs before correcting
the cause. Do not manufacture independent-operator evidence: use lessons 47–49
worksheets to record actual release, operator review and unresolved limits.

## Limits

Small controlled single-page HTTP API; no authentication, pagination, backoff,
refund or production freshness SLA. File input is bounded at 1 MiB; typed row
checks quarantine bad records but malformed document structure fails the
whole task. Source-hash/row dedup is not cross-file dedup or global exactly-once
processing. Same business versions with identical data are tolerated; ambiguous
versions are blocked. Raw metadata, model tables and report publication are
separate transactions; there is no distributed transaction. Use one writer
and frozen inputs; max_active_runs=1 is not a universal external-writer lock.
No scheduler deployment, Docker stack, alert delivery, production acceptance
or independent operator review is established by the local checker.

Verified with Python 3.12, PostgreSQL 16, Airflow 3.1.3/provider 6.4.0 and
dbt Core 1.10.23/postgres 1.10.0: all five named scenarios, actual loopback HTTP
reads, two models and seven tests per build, exact final four keys, one retained
reject, four source archives with matching hashes, and unchanged event counts
on repeat. The blocked late attempt preserved the previous published row.
The optional unreachable-API and ambiguous-version exercises above were not
part of that five-scenario run and require their own evidence.
