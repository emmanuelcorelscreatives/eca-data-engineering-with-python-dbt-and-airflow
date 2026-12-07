# Observe a failed upstream task and the publication gate

Use a dedicated Python3.12 environment. From this directory:

```sh
python -m pip install -r requirements.lock.txt
python check_gate.py /path/to/a/new/disposable-review-output
```

The pinned lab uses Airflow3.1.3 and its matching provider dependencies, installed
with the official Python3.12 release constraints before freezing. Do not install
these into a dbt environment. `check_gate.py` refuses an existing output path,
creates its own SQLite metadata database and local artifact directory, and
calls actual `Dag.test` execution. It clears inherited Airflow settings so it
cannot accidentally select a production metadata database. It starts no
scheduler, worker service, public UI or Docker stack. Generated logs and database
remain inside your output directory for inspection.

## Predict, run and compare

The original `retail_publish_gate_review.py` is intentionally unsafe. Its publish
task has `all_done`. The separate solution file uses `all_success` and a distinct
DAG ID so the two definitions and runs remain inspectable.

| Case | Ingest | Transform / quality | Publish | Overall DAG | Marker |
|---|---|---|---|---|---|
| Unsafe, input absent | failed | upstream_failed | success | success | Created despite failure |
| Repaired, input absent | failed | upstream_failed | upstream_failed | failed | Existing unsafe marker remains byte-identical |
| Repaired, input supplied | success | success | success | success | Updated with the recovery run ID |

The harness supplies only `order_id\n1001\n` for recovery. Inspect each case's
JSON state file, task logs and `artifacts/published.flag`. The blocked case must
leave the earlier marker unchanged; do not delete it just to claim publication
was prevented. A marker's mere presence is not evidence of a new publication.
The unsafe overall run can be Success because its leaf publish task succeeded,
even though ingest failed. Always inspect task states and the actual destination.

`Dag.test` here uses historical logical dates to distinguish cases. Its logged
run duration can therefore span from a historical start to now; do not treat
that as a measured task/runtime performance result. This exercise verifies
Airflow trigger-rule behavior and a local text marker, not the lesson30 retail
job paths, PostgreSQL writes, dbt publication, scheduler or production recovery.
Do not deploy the intentionally unsafe DAG into a live environment.

For a configured Docker lab, the original handout describes manual triggering
and UI review. That requires the documented mounts and workers. The local test
above is a separate reproducible route, not evidence that a Compose stack ran.
