# 25. Challenge and review: dbt transformations and tests

[Course index](../../../../README.md)

## Learning objective

Demonstrate that a seeded duplicate or broken relationship fails its intended dbt check.

## Materials

- [Duplicate test challenge fixture pack](resources/01-Duplicate-test-challenge-fixture-pack.txt) — Provides the exact negative fixture, clean fixture, challenge model, initial misconfiguration, and corrected test configuration used in the demonstration.
- [Challenge demonstration commands](resources/02-Challenge-demonstration-commands.txt) — Lists the focused commands in execution order so the failure and passing rerun can be reproduced without running the entire dbt project.
- [dbt negative-test review checklist](resources/03-dbt-negative-test-review-checklist.txt) — Supports review of the demonstrated duplicate test and the independent broken-relationship practice build.

## Runnable dbt companion

Use the [complete project, setup and worked exercise](practice/README.md) in a disposable local database. Save actual run evidence separately.

## Check your understanding

You have failure evidence that the dbt checks protect the reporting model.

## Next lesson

Next, arrange the completed jobs into an Airflow DAG.
