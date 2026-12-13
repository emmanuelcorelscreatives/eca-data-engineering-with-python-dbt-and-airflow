# 20. Models and dependencies

[Course index](../../../../README.md)

## Learning objective

Create a readable dbt transformation graph from staging through reporting.

## Materials

- [Retail dbt model files](resources/01-Retail-dbt-model-files.txt) — Copyable four-model example and commands for inspecting its upstream path; replace the two physical table names or columns where the established warehouse differs.

## Optional self-contained model exercise

Use the [isolated deterministic input project](practice/README.md) if you do not
already have the warehouse tables assumed by the example. It preserves the
four model bodies; the original real-warehouse adaptation route remains valid.

## Check your understanding

The reporting path has a clear sequence of model dependencies.

## Next lesson

Next, declare the inputs and when they should be available.
