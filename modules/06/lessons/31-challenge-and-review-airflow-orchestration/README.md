# 31. Challenge and review: Airflow orchestration

[Course index](../../../../README.md)

## Learning objective

Verify task order and prevent reporting publication after a failed prerequisite.

## Materials

- [retail_publish_gate_review.py](resources/01-retail_publish_gate_review.py) — Complete isolated review Dag. Its first version intentionally contains an unsafe publication trigger rule; change only that rule when directed in the lesson.
- [Review commands](resources/02-Review-commands.txt) — Commands for three separately named runs and an inspectable publication marker.
- [Failure-gate review record](resources/03-Failure-gate-review-record.txt) — A reusable record for checking the actual retail publication destination during independent practice.

## Runnable local gate test

Use the [isolated Airflow test and worked states](practice/README.md). Keep the unsafe original and separate repaired solution; do not install them in a live DAG folder.

## Check your understanding

A failed prerequisite cannot quietly publish partial reporting results.

## Next lesson

Next, plan explicit reprocessing for historical intervals.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [retail_publish_gate_review.py](practice/retail_publish_gate_review.py)
