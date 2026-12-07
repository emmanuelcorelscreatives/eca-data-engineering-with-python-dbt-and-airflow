# Retail data engineering lab route

The course presents one operating pattern, but several examples use independent
retail snapshots. Keep each exercise in a disposable workspace with a dedicated
local database. Never point the commands at production. Preserve the wrapped
handouts as teaching references; use linked code files rather than running a
handout with its header and footer still attached.

| Material | Input and scope |
|---|---|
| [Schema checks](modules/03/lessons/10-schema-checks/practice/README.md) | Exact seven-line fixture; local quarantine diagnostics, repaired solution and whole-file guards; no warehouse writes. |
| [Guided ingestion](modules/03/lessons/12-guided-build-python-ingestion/practice/README.md) | Three order records and two local catalog pages. Source-occurrence deduplication, not a warehouse merge. |
| [Warehouse modeling](modules/04/lessons/18-guided-build-warehouse-staging-and-modeling/practice/README.md) | Its own accepted order-line and product rows. Separate grain and late-arrival fixtures. |
| [Join challenge](modules/04/lessons/19-challenge-and-review-warehouse-staging-and-modeling/README.md) | Independent effective-dated categories and sale lines. Compare faulty and repaired results without modifying the warehouse exercise. |
| [dbt guided build](modules/05/lessons/24-guided-build-dbt-transformations-and-tests/practice/README.md) | Its own loaded order-line/category fixture. Four models, source declarations, grain and reconciliation tests. |
| [dbt duplicate challenge](modules/05/lessons/25-challenge-and-review-dbt-transformations-and-tests/practice/README.md) | Separate negative and clean seeds. Expose a wrong test target, correct it, then repeat against the clean input. |
| [Backfill and schema change](modules/07/lessons/36-guided-build-backfills-and-schema-change/practice/README.md) | Independent complete-day snapshots in retail_replay; immutable-by-convention input attempts, transactional replay and rollback cases. |
| [Backfill evidence challenge](modules/07/lessons/37-challenge-and-review-backfills-and-schema-change/README.md) | Separate file snapshots; verify a one-order correction, reject inconsistent evidence, and distinguish fixtures from actual task logs. |
| [Airflow retries and timeouts](modules/06/lessons/29-retries-and-timeouts/README.md) | Disposable PostgreSQL fixture; a post-commit failure retries within the same run, with two stable rows. |
| [Airflow gate](modules/06/lessons/31-challenge-and-review-airflow-orchestration/practice/README.md) | Real isolated Dag.test unsafe/blocked/recovered cases. The publication destination is a disposable marker, not the retail reporting tables. |
| [Partial extraction recovery](modules/08/lessons/42-guided-build-operations-and-failure-recovery/practice/README.md) | Independent Airflow/PostgreSQL fixture; inspect partial commit, gate, exact-row reconciliation and replay; local test runs differ from UI same-run clearing. |
| [Integrated capstone](modules/09/lessons/44-end-to-end-run/practice/README.md) | New explicit order contract across file and controlled API, Airflow tasks, dbt build/test and gated reporting; normal/malformed/late/replay evidence. |

Lesson 12 stores order `sku` and catalog `product_id` independently. These
fixtures supply no authoritative key map, `order_line_id` or warehouse update
timestamp for the lesson 18 schema. Do not invent them or import lesson 12's JSON
straight into the accepted warehouse tables. A broader project would require an
explicit key map, typed transformation, provenance and rejection policy. The
dbt practice has its own source tables and lock. A successful dbt build is not
evidence of Airflow orchestration, scheduling, or recovery.
