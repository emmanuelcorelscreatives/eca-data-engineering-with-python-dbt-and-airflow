# Negative exercise: a broken count must not consume a retry

This separate fixture runs the unchanged lesson29 DAG. The earlier successful
retry fixture remains unchanged and need not be rerun. Use Python3.12 with the
pinned lesson42 Airflow3.1.3/PostgreSQL dependencies in an isolated environment.
No scheduler, cloud, hosted platform or paid endpoint is needed.

## Setup and run

Create a **new empty disposable PostgreSQL database** on your own local lab
instance. Never use a shared or production database. Export explicit `PGHOST`,
`PGPORT`, `PGUSER`, `PGDATABASE`, and private `PGPASSWORD` only if needed.
Do not run multiple writers against this database. The checker refuses a
nonlocal host, existing user tables, or an already existing evidence directory;
it never automatically drops tables or restores an existing database.

From the lesson29 directory, use the existing isolated dependency environment:

```sh
# Example destination only: replace with your NEW local disposable database.
export PGHOST=/path/to/your/private/postgresql/socket
export PGPORT=55427
export PGUSER=your_lab_role
export PGDATABASE=new_retry_invariant_lab
.venv/bin/python practice/check_count_invariant.py "$PWD/count-evidence"
```

The checker uses a fresh SQLite Airflow metadata home inside `count-evidence/`,
not inherited Airflow connections or metadata. It creates the lesson table and
seeds the two expected fingerprint/order pairs plus one deliberately unexpected
fingerprint in the same `retail-orders-demo-001:` namespace. It then runs one
actual `DAG.test()` attempt. All three fixture rows remain available to inspect.

## Expected result and solution

The script exits zero with `result.json` status **PASS**, while the recorded
DAG and task states are **failed**, `tryNumber=1`, `configuredRetries=1`.
The actual task log must say `Expected 2 accepted demo rows; found 3`. The
lost-acknowledgement error and success message must not occur. All three exact
seeded rows remain unchanged. Inspect `state.json`, `count.log`, `migrate.log`,
and `result.json`; a missing result or a nonzero checker exit is incomplete.

Why not raise a generic ConnectionError here? A count mismatch is a violated
invariant, not the simulated transient lost acknowledgement. The original
`AirflowFailException` stops the attempt without using its available retry.
The worked solution is to **leave the original exception and retry settings
unchanged** and capture the failed state plus unchanged data as evidence. Do not
weaken the expected count to3 or delete an uninvestigated real row to make a run
green. On a real system, reconcile the unexpected source lineage first.

After inspection, dispose only of your dedicated lab database and metadata;
retain the evidence separately if needed. Do not reuse this nonempty database
for the earlier successful retry exercise. This checks a single-process local
Airflow/PostgreSQL path, not scheduler timing, distributed execution or timeout
expiry. The 60-second timeout remains asserted configuration, not expiry proof.
