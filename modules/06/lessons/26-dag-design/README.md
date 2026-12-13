# 26. DAG design

[Course index](../../../../README.md)

## Learning objective

Express ingestion, transformation and quality-check dependencies as separate Airflow tasks.

## Materials

- [Retail DAG design example](resources/01-Retail-DAG-design-example.txt) — Provide the complete three-task DAG shown in the lesson; adapt the two command paths to the existing ingestion entrypoint and dbt project in the Airflow task environment.
- [DAG inspection commands](resources/02-DAG-inspection-commands.txt) — Check parsing, task boundaries, and the DAG definition without running the retail jobs.

## Handoff from the dbt practice projects

This lesson is a **graph-inspection example**, not an already connected run of
lesson 24 or 25. Do not trigger its commands unchanged. The absolute paths in
the handout describe a task environment that you must supply; they are not
paths installed by the preceding lessons.

- Lesson 24's project root is its `practice/` directory, with project-local
  `profiles/profiles.yml`. The profile reads the learner's dedicated PostgreSQL
  settings. In a task environment, both dbt commands need the same explicit
  `--profiles-dir` pointing to that project-local profiles directory (or the
  corresponding `DBT_PROFILES_DIR`). `--project-dir` alone does not select it.
  Use the absolute executable from the separate dbt environment, not an
  assumed `dbt` on Airflow's PATH; do not install dbt into the Airflow environment.
- Lesson 25 is an independent negative-seed project, not the next production
  state of lesson 24. Its deliberately wrong test target is part of the
  challenge; a passing initial test does not approve that input for a pipeline.
- The delivered ingestion example in lesson 12 takes a positional CSV path and
  writes `ingestion.*` tables. It does not supply
  `/opt/airflow/ingestion/run.py` or load lesson 24's
  `retail_lesson24_raw` contract. Do not replace the missing command with that
  script and assume the dbt input is ready. A real connected exercise requires
  an explicit approved loader/contract between them first.
- An Airflow DAG mount alone does not provide ingestion files, fixture inputs,
  the dbt project/profiles, separate executables or private database settings.
  Confirm every dependency in the actual task environment before any task run.
  Keep connection values private; do not put them in DAG code or logs.

For graph-only inspection, extract just the Python between the resource's
Purpose/header and verified-date footer into `retail_pipeline.py` in your own
isolated Airflow DAG directory. Do not import the wrapped text file directly.
Use the original inspection commands there and preserve any actual import
error. A parsed graph with the three task IDs and two edges is the expected
structural result, not proof of a working warehouse handoff. Do not trigger,
schedule or backfill this template to test whether the missing paths exist.

Lesson 27 deliberately switches to the separate file-free interval example
`retail_interval_demo`; it does not schedule `retail_pipeline` or run its dbt
commands. Its `/landing/orders_DATE.csv` value is printed, not opened, so no
orders file or fixture load is needed for that lesson's stated scope.

## Check your understanding

The workflow has distinct tasks connected in the required order.

## Next lesson

Next, relate scheduled runs to the data periods they process.
