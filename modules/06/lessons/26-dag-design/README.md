# 26. DAG design

[Course index](../../../../README.md)

## Learning objective

Express ingestion, transformation and quality-check dependencies as separate Airflow tasks.

## Materials

- [Retail DAG design example](resources/01-Retail-DAG-design-example.txt) — Provide the complete three-task DAG shown in the lesson; adapt the two command paths to the existing ingestion entrypoint and dbt project in the Airflow task environment.
- [DAG inspection commands](resources/02-DAG-inspection-commands.txt) — Check parsing, task boundaries, and the DAG definition without running the retail jobs.

## Check your understanding

The workflow has distinct tasks connected in the required order.

## Next lesson

Next, relate scheduled runs to the data periods they process.
