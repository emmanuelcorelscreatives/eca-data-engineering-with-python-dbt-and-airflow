# 21. Sources and freshness

[Course index](../../../../README.md)

## Learning objective

Declare dbt source inputs and expected availability for the retail drops.

## Materials

- [retail_sources.yml](resources/01-retail_sources.yml) — Provides the complete dbt source declaration used in the retail PostgreSQL demonstration.
- [source_freshness_commands](resources/02-source_freshness_commands.txt) — Collects the commands for validating source declarations, inspecting real arrival timestamps and evaluating freshness.
- [source_freshness_review](resources/03-source_freshness_review.txt) — Supports a quick review of a source declaration before its freshness result is accepted.

## Isolated source-arrival exercise

Use the [opt-in disposable PostgreSQL setup](practice/README.md) to supply the
exact declared relations and inspect fresh, warning and error ages without real
pipeline data.

## Check your understanding

dbt knows which inputs the models depend on and when to expect them.

## Next lesson

Next, add tests for keys, relationships and business rules.
