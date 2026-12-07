# 27. Scheduling and intervals

[Course index](../../../../README.md)

## Learning objective

Distinguish a run's logical data interval from its actual execution time.

## Materials

- [interval_probe.py](resources/01-interval_probe.py) — Run a deterministic, file-free check of the daily interval and filename choice.
- [dags/retail_interval_demo.py](resources/02-dags-retail_interval_demo.py) — Show the corresponding Airflow 3 scheduled-run interval selection without reading or loading a source.
- [Daily retail interval check](resources/03-Daily-retail-interval-check.txt) — Practice separating the represented data day from file arrival and task execution.

## Check your understanding

A run is tied to the data it represents, not merely when it starts.

## Next lesson

Next, provide the tasks with configuration without putting secrets in code.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [retail_interval_demo.py](practice/dags/retail_interval_demo.py)
- [interval_probe.py](practice/interval_probe.py)
