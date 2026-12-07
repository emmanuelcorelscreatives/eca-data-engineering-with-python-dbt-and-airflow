# Data Engineering with Python, dbt and Airflow

Emmanuel Corels Academy

Move from Python and SQL skills to a working batch-data platform you can explain, verify and operate. Across one retail project, you will ingest files and controlled API data, model a PostgreSQL warehouse, build and test dbt transformations, and coordinate the workflow with Airflow. Guided builds and failure challenges help you check what happens when data arrives late, records are malformed or a task fails. You will finish with a quality report and a practical handover that lets another operator reproduce the workflow and recover a failed interval. The course focuses on batch ingestion, transformation and orchestration; independent practice and project work are additional to the 18 hours of planned video instruction.

## Using these materials

Work through the modules in order. Each lesson page identifies its objective and supplied resources. Read setup instructions in each resource before running commands; examples can be lesson-specific rather than parts of one runnable application. Use an isolated practice environment and synthetic data, not production credentials or systems. Cloud and hosted-service exercises may incur charges; review prerequisites and cleanup instructions first.

Expected results in exercises are expectations, not a claim that a test was executed on your machine. Retain your observations and compare them with the stated checks.

Start with the [retail lab route](LAB-ROUTE.md) to distinguish the runnable ingestion, warehouse and join fixtures.

## Curriculum

### 1. Course Introduction and Landing-Page Video

- [1. Course Introduction and Landing-Page Video](modules/01/lessons/01-course-introduction-and-landing-page-video/README.md)

### 2. Stage 1: Platform contract and setup

- [2. Data requirements](modules/02/lessons/02-data-requirements/README.md)
- [3. Source contracts](modules/02/lessons/03-source-contracts/README.md)
- [4. Local platform](modules/02/lessons/04-local-platform/README.md)
- [5. Repository structure](modules/02/lessons/05-repository-structure/README.md)
- [6. Guided build: Platform contract and setup](modules/02/lessons/06-guided-build-platform-contract-and-setup/README.md)
- [7. Challenge and review: Platform contract and setup](modules/02/lessons/07-challenge-and-review-platform-contract-and-setup/README.md)

### 3. Stage 2: Python ingestion

- [8. File and API extraction](modules/03/lessons/08-file-and-api-extraction/README.md)
- [9. Landing zones](modules/03/lessons/09-landing-zones/README.md)
- [10. Schema checks](modules/03/lessons/10-schema-checks/README.md)
- [11. Idempotent loads](modules/03/lessons/11-idempotent-loads/README.md)
- [12. Guided build: Python ingestion](modules/03/lessons/12-guided-build-python-ingestion/README.md)
- [13. Challenge and review: Python ingestion](modules/03/lessons/13-challenge-and-review-python-ingestion/README.md)

### 4. Stage 3: Warehouse staging and modeling

- [14. Staging tables](modules/04/lessons/14-staging-tables/README.md)
- [15. Business grain](modules/04/lessons/15-business-grain/README.md)
- [16. Incremental keys](modules/04/lessons/16-incremental-keys/README.md)
- [17. Late-arriving data](modules/04/lessons/17-late-arriving-data/README.md)
- [18. Guided build: Warehouse staging and modeling](modules/04/lessons/18-guided-build-warehouse-staging-and-modeling/README.md)
- [19. Challenge and review: Warehouse staging and modeling](modules/04/lessons/19-challenge-and-review-warehouse-staging-and-modeling/README.md)

### 5. Stage 4: dbt transformations and tests

- [20. Models and dependencies](modules/05/lessons/20-models-and-dependencies/README.md)
- [21. Sources and freshness](modules/05/lessons/21-sources-and-freshness/README.md)
- [22. Data tests](modules/05/lessons/22-data-tests/README.md)
- [23. Documentation](modules/05/lessons/23-documentation/README.md)
- [24. Guided build: dbt transformations and tests](modules/05/lessons/24-guided-build-dbt-transformations-and-tests/README.md)
- [25. Challenge and review: dbt transformations and tests](modules/05/lessons/25-challenge-and-review-dbt-transformations-and-tests/README.md)

### 6. Stage 5: Airflow orchestration

- [26. DAG design](modules/06/lessons/26-dag-design/README.md)
- [27. Scheduling and intervals](modules/06/lessons/27-scheduling-and-intervals/README.md)
- [28. Connections and secrets](modules/06/lessons/28-connections-and-secrets/README.md)
- [29. Retries and timeouts](modules/06/lessons/29-retries-and-timeouts/README.md)
- [30. Guided build: Airflow orchestration](modules/06/lessons/30-guided-build-airflow-orchestration/README.md)
- [31. Challenge and review: Airflow orchestration](modules/06/lessons/31-challenge-and-review-airflow-orchestration/README.md)

### 7. Stage 6: Backfills and schema change

- [32. Backfill strategy](modules/07/lessons/32-backfill-strategy/README.md)
- [33. Incremental correctness](modules/07/lessons/33-incremental-correctness/README.md)
- [34. Schema evolution](modules/07/lessons/34-schema-evolution/README.md)
- [35. Concurrency](modules/07/lessons/35-concurrency/README.md)
- [36. Guided build: Backfills and schema change](modules/07/lessons/36-guided-build-backfills-and-schema-change/README.md)
- [37. Challenge and review: Backfills and schema change](modules/07/lessons/37-challenge-and-review-backfills-and-schema-change/README.md)

### 8. Stage 7: Operations and failure recovery

- [38. Observability](modules/08/lessons/38-observability/README.md)
- [39. Alerting](modules/08/lessons/39-alerting/README.md)
- [40. Recovery runbooks](modules/08/lessons/40-recovery-runbooks/README.md)
- [41. CI checks](modules/08/lessons/41-ci-checks/README.md)
- [42. Guided build: Operations and failure recovery](modules/08/lessons/42-guided-build-operations-and-failure-recovery/README.md)
- [43. Challenge and review: Operations and failure recovery](modules/08/lessons/43-challenge-and-review-operations-and-failure-recovery/README.md)

### 9. Stage 8: Capstone platform handover

- [44. End-to-end run](modules/09/lessons/44-end-to-end-run/README.md)
- [45. Lineage](modules/09/lessons/45-lineage/README.md)
- [46. Performance and cost](modules/09/lessons/46-performance-and-cost/README.md)
- [47. Release evidence](modules/09/lessons/47-release-evidence/README.md)
- [48. Guided build: Capstone platform handover](modules/09/lessons/48-guided-build-capstone-platform-handover/README.md)
- [49. Challenge and review: Capstone platform handover](modules/09/lessons/49-challenge-and-review-capstone-platform-handover/README.md)
