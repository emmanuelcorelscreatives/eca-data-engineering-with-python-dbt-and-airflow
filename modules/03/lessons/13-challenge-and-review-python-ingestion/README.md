# 13. Challenge and review: Python ingestion

[Course index](../../../../README.md)

## Learning objective

Verify that rerunning a drop leaves accepted row counts unchanged and rejects inspectable.

## Materials

- [challenge13.py](resources/01-challenge13.py) — Self-contained repeat-and-reject practice fixture, comparison tool, and persistent decision records. Save as challenge13.py. Run python3 challenge13.py init, followed by python3 challenge13.py check duplicate, python3 challenge13.py check missing_reject, and python3 challenge13.py check corrected. A failing check exits with status 1; run the next command separately. On Windows, use py -3 in place of python3 and Get-Content in place of cat.
- [Two-source verification record](resources/02-Two-source-verification-record.txt) — Record the independent file-drop and controlled-API rerun decisions without treating the staged practice observations as job results.

## Check your understanding

You have evidence that ingestion is repeatable without hiding bad records.

## Next lesson

Next, normalize the accepted data in warehouse staging tables.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [challenge13.py](practice/challenge13.py)
