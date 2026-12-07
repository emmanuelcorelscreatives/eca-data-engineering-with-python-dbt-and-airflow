# 29. Retries and timeouts

[Course index](../../../../README.md)

## Learning objective

Set bounded retries and timeouts for tasks whose repeated execution is safe.

## Materials

- [retail_retry_lab.py](resources/01-retail_retry_lab.py) — Complete, manually triggered Airflow example for testing one safe warehouse-load retry against an existing PostgreSQL connection.

## Check your understanding

Retries are bounded and reserved for tasks safe to repeat.

## Next lesson

Next, schedule the complete ingestion-to-quality workflow.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [retail_retry_lab.py](practice/retail_retry_lab.py)
