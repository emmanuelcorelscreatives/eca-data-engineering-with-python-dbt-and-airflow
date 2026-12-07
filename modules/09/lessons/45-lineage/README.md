# 45. Lineage

[Course index](../../../../README.md)

## Learning objective

Trace a reporting value to its source drop and transformation versions.

## Materials

- [landing/orders_2026-10-31.csv](resources/01-landing-orders_2026-10-31.csv) — Small source drop with two contributing lines and one line on a different reporting date.
- [tests/file_sha256.py](resources/02-tests-file_sha256.py) — Calculate the digest of a retained file or transformation script for comparison with its build record. ([docs.python.org](https://docs.python.org/3/library/hashlib.html?utm_source=openai))
- [tests/lineage_demo.sql](resources/03-tests-lineage_demo.sql) — One-session PostgreSQL demonstration: read the source file, retain trace keys and build versions, calculate the report, and query backward from a reporting value. The temporary tables and psql file command keep this exercise separate from the platform's reporting tables. ([postgresql.org](https://www.postgresql.org/docs/18/app-psql.html?utm_source=openai))
- [Lineage demonstration commands](resources/04-Lineage-demonstration-commands.txt) — Run from the repository root with the course platform's existing PostgreSQL connection settings. Saved dbt manifests describe model dependencies; saved run results describe executed nodes, so retain both for the specific build. ([docs.getdbt.com](https://docs.getdbt.com/reference/artifacts/manifest-json?version=1.12&utm_source=openai))

## Check your understanding

A reporting value can be explained from source through transformation.

## Next lesson

Next, measure the workflow's runtime and resource use.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [file_sha256.py](practice/tests/file_sha256.py)

## Connected capstone evidence

Use the [runnable connected capstone](../44-end-to-end-run/practice/README.md)
as the concrete local platform for this worksheet. It defines the common input
contract, actual table names and grain, tested commands, expected totals and
retained failed/successful attempts. Its local test is not evidence of Docker
Compose deployment, live alerts, scheduler/UI clearing or independent operator
review. Mark those unperformed steps NOT RUN rather than filling invented
observations. The older standalone lineage demo is a separate temporary-table
exercise, not the capstone's source trace.

## Run the standalone trace

Use Python 3.12 and `psql` against an isolated PostgreSQL 16 training database.
From this lesson's `practice/` directory, run the commands below with normal
local `PG*` connection settings. The source and transform files are supplied
unwrapped. Keep them frozen between hashing and execution.

```sh
source_hash=$(python3 tests/file_sha256.py landing/orders_2026-10-31.csv)
transform_hash=$(python3 tests/file_sha256.py tests/lineage_demo.sql)
psql -X -v ON_ERROR_STOP=1 -v source_sha256="$source_hash" \
  -v transform_sha256="$transform_hash" -f tests/lineage_demo.sql
```

[Source CSV](practice/landing/orders_2026-10-31.csv) ·
[Runnable SQL](practice/tests/lineage_demo.sql) ·
[Hash helper](practice/tests/file_sha256.py).

Verified result: October 31 is **35.00** from `O-100` lines 1 and 2 (20.00 +
15.00, source rows 2 and 3). November 1's line is **7.00** and does not
contribute to October's trace. Confirm that `traced_total` equals
`reported_total`, the archived source hash matches the supplied CSV, and the
recorded transform hash matches the SQL. The printed build ID and version
labels are demo labels; the hashes refer to these files, not a dbt artifact.
The temporary tables disappear when `psql` exits.
