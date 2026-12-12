# 11. Idempotent loads

[Course index](../../../../README.md)

## Learning objective

Use run IDs and source fingerprints to prevent a repeated drop from duplicating accepted rows.

## Materials

- [ingestion/retail_orders.csv](resources/01-ingestion-retail_orders.csv) — A small retail drop containing three accepted records and one record retained as a reject.
- [ingestion/load_demo.py](resources/02-ingestion-load_demo.py) — Runnable Python demonstration of source fingerprinting, per-attempt run IDs, atomic load decisions, persistent counts, and inspectable rejects. Save beside the sample CSV and run from the repository root.

## Complete local practice route

The exact sibling CSV expected by `load_demo.py` is now supplied. See [setup, inputs, expected results and solution](practice/README.md).
Original wrapped resources remain unchanged. Runtime outcomes for this new route
are not claimed.

## Check your understanding

A repeated drop no longer creates another copy of accepted data.

## Next lesson

Next, combine extraction, landing, validation and loading into one job.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [load_demo.py](practice/ingestion/load_demo.py)
