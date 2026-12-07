# 8. File and API extraction

[Course index](../../../../README.md)

## Learning objective

Read bounded file and controlled API batches with explicit encoding and pagination handling.

## Materials

- [data/incoming/orders_2026-11-03.csv](resources/01-data-incoming-orders_2026-11-03.csv) — A finite UTF-8 retail order source containing enough records and accented text to demonstrate explicit decoding and a bounded file batch.
- [ingestion/extract_sources.py](resources/02-ingestion-extract_sources.py) — Complete runnable extraction script for a bounded CSV read and a controlled paginated product API request.
- [Extraction commands](resources/03-Extraction-commands.txt) — Commands for installing the HTTP client dependency and running the extraction from the repository root.
- [Bounded extraction review](resources/04-Bounded-extraction-review.txt) — A compact review aid for confirming that file and API extraction limits are explicit and visible.

## Check your understanding

Both sources can be read in bounded, predictable batches.

## Next lesson

Next, preserve what arrived before changing or loading it.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [extract_sources.py](practice/ingestion/extract_sources.py)
