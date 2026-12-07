# 30. Guided build: Airflow orchestration

[Course index](../../../../README.md)

## Learning objective

Schedule ingestion, dbt build and quality checks with reporting publication gated on success.

## Materials

- [Retail daily Airflow DAG](resources/01-Retail-daily-Airflow-DAG.txt) — Complete DAG template to place in the existing Airflow DAG directory after matching its job paths, arguments, and dbt model selectors to the tested platform.
- [Airflow inspection commands](resources/02-Airflow-inspection-commands.txt) — Check the loaded DAG and inspect its scheduled runs from a terminal in the Airflow environment.
- [Scheduled-run evidence](resources/03-Scheduled-run-evidence.txt) — Keep a compact, factual record of the demonstrated interval and publication gate.

## Check your understanding

The scheduled workflow advances from ready inputs to validated reporting.

## Next lesson

Next, test whether an upstream failure prevents partial publication.
