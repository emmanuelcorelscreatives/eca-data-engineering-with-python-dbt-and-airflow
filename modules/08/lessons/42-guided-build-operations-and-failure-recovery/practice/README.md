# Recover a partial extraction in Airflow

Use Python 3.12, Airflow 3.1.3 and PostgreSQL 16. This lab uses an independent
three-order fixture with order totals; it does not write the ingestion, dbt,
warehouse or earlier backfill tables. Lesson 43 uses a different order-line
schema, baseline and failure boundary.

## Set up a disposable environment

From this `practice/` directory, create a separate environment and install the
pinned Airflow and PostgreSQL provider dependencies:

On Ubuntu 24.04 with the system Python 3.12, install `python3.12-venv`
on your own training machine if `venv` reports that `ensurepip` is missing
(or ask your lab administrator). You can instead activate an existing isolated
Python 3.12 environment matching `requirements.lock`; still use a fresh
Airflow home and the disposable database described below.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.lock
python -m pip check
```

Use a fresh local PostgreSQL database, with a role allowed to create the lab
schema and write its tables. Configure `psql` for that database via standard
`PG*` connection settings. Configure Airflow's PostgreSQL connection
`retail_warehouse` to the **same database** in the training environment; use
your local secrets mechanism, not a URL committed to Git. Use a fresh Airflow
home with the DAG folder set to the absolute path of this `practice/dags/`.
For the scheduler/UI route use a dedicated training Airflow instance, not the
shared platform. For a local exercise without a scheduler use `DAG.test` below.

```sh
psql -X -v ON_ERROR_STOP=1 -f operations/prepare.sql
mkdir -p evidence
```

`prepare.sql` creates an empty reporting table. It does not clear existing
rows or publish anything. Start fresh; a pre-existing row under the same
fingerprint would invalidate the expected failed-stage baseline.

## Fail, recover and repeat

1. Keep the provided `dags/retail_recovery.csv` byte-identical. Create
   `dags/retail_recovery.fail`. Trigger one `retail_recovery_lab` run. It should
   fail after committing order `1001`. Preserve its run ID and failed task log.
2. Save `psql -X -v ON_ERROR_STOP=1 -f operations/recovery_snapshot.sql` output as
   `evidence/failed.txt`. Expect one accepted order, 12.50, and no reporting
   row. Extraction is `failed`; check and publish are `upstream_failed` once
   the DAG reaches its terminal state.
3. Remove only `dags/retail_recovery.fail`. In the training UI clear extraction
   **and its two downstream tasks**, for that same run only. Do not clear
   other runs. Verify extraction logs `1001 existing`, `1002 inserted` and
   `1003 inserted`. Save the SQL output as `evidence/recovered.txt`.
4. Clear the same three tasks in the same run again, keeping the marker absent
   and the source unchanged. Expect all three orders logged as `existing`.
   Save `evidence/replay.txt` and compare with `diff -u evidence/recovered.txt
   evidence/replay.txt` (no difference expected).

For a CLI-only local training environment, set `AIRFLOW_HOME` to a new,
dedicated directory, `AIRFLOW__CORE__DAGS_FOLDER` to `$(pwd)/dags`, and
`AIRFLOW__CORE__LOAD_EXAMPLES=False` before `airflow db migrate`. Use the same
training Airflow database and connection for all calls. Instead of the UI
trigger and clears, run the command below at each of steps 1, 3 and 4. Use
three distinct Airflow logical dates (October 31, November 1 and November 2)
to retain the three test runs. These are Airflow execution labels, not changes
to the input or business date. In Airflow 3.1.3, `DAG.test` replaces an earlier
run for the same logical date. This route verifies recovery of persisted data
and replay, **not** the UI same-run clear.

```sh
PYTHONPATH="$PWD/dags" python - <<'PY'
import pendulum
from retail_recovery_lab import retail_recovery_lab
run = retail_recovery_lab().test(logical_date=pendulum.parse('2026-10-31T00:00:00Z'))
print(run.run_id, run.state, {task.task_id: task.state for task in run.get_task_instances()})
PY
```

Inspect the printed run and task states and SQL output; the Python command
itself can exit 0 even if the DAG failed. Do not use this test command in a
shared Airflow home or with a production connection.

## Expected results and solution checks

| Checkpoint | Accepted rows / amount | Reporting |
|---|---|---|
| Deliberate extraction failure | 1 / 12.50 | No row for the source fingerprint |
| Recovery | 3 / 39.75 | 1 row, reporting 3 / 39.75 |
| Replay | 3 / 39.75 | Same row and values |

Duplicate source-and-order keys must never appear. Check the exact accepted
amounts (`1001:12.50`, `1002:7.25`, `1003:20.00`), not just the grand total:

```sql
SELECT order_id, total FROM recovery_lab.accepted_orders ORDER BY order_id;
```

For a negative check, on a disposable copy of the lab and its CSV, change one
amount. The task rejects the changed fixture before committing any rows; the
reporting task does not run. Restore the exact CSV bytes. For an optional
quality-gate exercise, keep the CSV intact and add 1.00 to the accepted 1001
row while subtracting 1.00 from 1002 in the disposable database. The total still
matches, but the exact per-order comparison fails, leaving the previous report
unchanged. Restore both amounts and verify all checks again.

This fixture-specific allowlist is not a general ingest policy. The dedup key
is `(source_sha256, order_id)`: it demonstrates safe replay of the same bytes,
not global business-key upsert, cross-file deduplication or exactly-once
external delivery. Keep evidence for each attempt. The local Airflow test
exercises the actual tasks and PostgreSQL writes but does not verify a
scheduler, browser UI, worker deployment or production recovery.

Verified locally with the locked toolchain: deliberate partial failure, recovery
to three exact orders, unchanged repeat, changed-fixture rejection, and an
offsetting two-row corruption that preserved the total but failed the quality
gate. Separate test dates preserved all five attempt records. Scheduler/UI
same-run recovery remains a separate unverified step.
