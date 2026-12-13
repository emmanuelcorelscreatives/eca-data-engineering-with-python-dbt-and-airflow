# 29. Retries and timeouts

[Course index](../../../../README.md)

## Learning objective

Set bounded retries and timeouts for tasks whose repeated execution is safe.

## Run the retry lab locally

Use the runnable [DAG](practice/retail_retry_lab.py), not the wrapped
[download](resources/01-retail_retry_lab.py). Use Python 3.12 and the pinned
Airflow 3.1.3/PostgreSQL provider dependencies from lesson 42. Run this from
the lesson 29 directory with a fresh virtual environment and a new empty local
PostgreSQL database. The DAG uses the `retail_warehouse` connection and creates
`retry_demo_accepted`; do not give it access to a production or shared database.

On Ubuntu 24.04 with the system Python 3.12, install `python3.12-venv`
on your own training machine if `venv` reports that `ensurepip` is missing
(or ask your lab administrator). An existing isolated Python 3.12 environment
matching the lesson 42 lock can be used instead; use its executable paths
in the commands below and still create fresh Airflow metadata.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r ../../../08/lessons/42-guided-build-operations-and-failure-recovery/practice/requirements.lock
.venv/bin/python -m pip check
# Use a fresh shell with no inherited Airflow or PostgreSQL connection settings.
export AIRFLOW_HOME="$(mktemp -d)"
export AIRFLOW__DATABASE__SQL_ALCHEMY_CONN="sqlite:///$AIRFLOW_HOME/airflow.db"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/practice"
# Example: your own local lab instance, role and database; adjust the endpoint.
export AIRFLOW_CONN_RETAIL_WAREHOUSE='{"conn_type":"postgres","host":"127.0.0.1","port":55429,"login":"retail_lab","schema":"retail_retry_lab"}'
.venv/bin/airflow db migrate
(cd practice && ../.venv/bin/python - <<'PYTHON'
import pendulum
from retail_retry_lab import retail_retry_lab

dag = retail_retry_lab()
for day in (1, 2):
    run = dag.test(logical_date=pendulum.datetime(2026, 12, day, tz="UTC"))
    (task,) = run.get_task_instances()
    print(run.run_id, run.state, task.state, task.try_number)
    assert run.state == task.state == "success" and task.try_number == 2
PYTHON
)
```

Each run's first attempt commits the two rows and then raises the deliberate
lost-acknowledgement error. Airflow retries that **same task instance** once;
the primary key and `ON CONFLICT DO NOTHING` prevent a second copy of the rows.
The 10-second retry delay is a pause between attempts; the 60-second execution
timeout bounds each attempt rather than the whole DAG run. This exercise checks
the timeout configuration, not timeout expiry. `DAG.test()` is local execution,
not scheduler, executor, or distributed worker acceptance.

Use `psql` connected to your lab database to confirm the exact rows after both
runs:

```sql
SELECT source_fingerprint, order_id
FROM retry_demo_accepted ORDER BY source_fingerprint;
```

| source_fingerprint | order_id |
|---|---|
| retail-orders-demo-001:order-101 | order-101 |
| retail-orders-demo-001:order-102 | order-102 |

## Check your understanding

Why is the first failure retryable here, but a failed count check is not?
The lost acknowledgement leaves an uncertain response but a completed write;
repeating the insert against the same keys does not duplicate rows. A count
mismatch indicates a broken data invariant; `AirflowFailException` fails the
task without using the remaining retry. This demo does not implement corrections
for existing keys or a general exactly-once guarantee.

## Count-invariant negative exercise

Use the [separate bounded count-invariant fixture](practice/COUNT-INVARIANT.md)
to prove a broken count fails on attempt 1 without consuming the configured
retry. It requires a NEW empty disposable local database; no successful retry
replay is needed. Timeout expiry is not claimed.

## Next lesson

Next, schedule the complete ingestion-to-quality workflow.

## Verified scope

Local runtime check on 2026-12-07 used Airflow 3.1.3, provider-postgres 6.4.0,
Python 3.12 and a dedicated temporary PostgreSQL 16 cluster with no TCP
listener. Two distinct DAG runs each failed on attempt 1 after the committed
insert, passed on attempt 2, and left exactly the two rows shown above. The
configured retry count, delay and execution timeout were asserted. This is not
proof of timeout expiry, scheduler/worker execution or production readiness.
