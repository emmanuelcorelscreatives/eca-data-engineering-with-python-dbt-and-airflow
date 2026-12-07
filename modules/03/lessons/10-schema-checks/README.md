# 10. Schema checks

[Course index](../../../../README.md)

## Learning objective

Quarantine missing or malformed records while retaining their diagnostic context.

## Materials

- [fixtures/orders_sample.csv](resources/01-fixtures-orders_sample.csv) — Seven-record practice input for the demonstrated schema check.
- [ingestion/schema_check.py](resources/02-ingestion-schema_check.py) — Complete runnable checker that separates accepted records from rejects with diagnostic context.

## Local setup, exercise and solution

Use the [complete local practice route](practice/README.md) for the exact
extracted input, commands, expected diagnostics and worked repair. No external
dependencies or service are required. Run the checker from a scratch copy of
`practice/`, not from the repository root.

## Check your understanding

Valid records and inspectable rejects follow separate paths.

## Next lesson

Next, make accepted loads safe to repeat.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [schema_check.py](practice/ingestion/schema_check.py)
