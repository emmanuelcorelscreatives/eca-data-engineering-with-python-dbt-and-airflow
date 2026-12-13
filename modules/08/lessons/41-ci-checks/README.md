# 41. CI checks

[Course index](../../../../README.md)

## Learning objective

Validate pipeline code, dbt models and representative data fixtures before integration.

## Materials

- [Retail CI example files](resources/01-Retail-CI-example-files.txt) — Complete, isolated example files for the Python fixtures, dbt model, data tests, and GitHub Actions check.

## Python fixture exercise

Use the [corrected Python practice route](practice/README.md) for the exact
clean and duplicate inputs plus a regression check that rejects extra or missing
CSV fields. The original handout remains the reference for the dbt and workflow
sections.

## Check your understanding

Representative defects can be caught before the pipeline is run.

## Next lesson

Next, inject an extraction failure and practice recovery.
