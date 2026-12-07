# 32. Backfill strategy

[Course index](../../../../README.md)

## Learning objective

Select explicit historical intervals for safe retail-data reprocessing.

## Materials

- [Historical interval plan](resources/01-Historical-interval-plan.txt) — Reusable record for selecting a bounded interval and preserving the evidence needed before a rerun. Airflow assigns scheduled runs data intervals and uses the logical date to identify their start. ([airflow.apache.org](https://airflow.apache.org/docs/apache-airflow/stable/dag-run.html?utm_source=openai))
- [One-day Airflow backfill commands](resources/02-One-day-Airflow-backfill-commands.txt) — Example Airflow 3.3.2 command syntax for a completed daily run: the date range is inclusive, completed-run reprocessing is explicit, a dry run previews considered dates rather than guaranteeing run creation, and the backfill has an active-run limit. ([airflow.apache.org](https://airflow.apache.org/docs/apache-airflow/stable/cli-ref.html?utm_source=openai))

## Check your understanding

Historical reprocessing has a bounded interval and a stated expected result.

## Next lesson

Next, compare incremental results with a full rebuild sample.
