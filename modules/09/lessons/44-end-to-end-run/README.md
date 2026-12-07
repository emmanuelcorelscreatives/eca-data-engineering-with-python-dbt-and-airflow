# 44. End-to-end run

[Course index](../../../../README.md)

## Learning objective

Process a normal, malformed and late retail source sequence through the integrated platform.

## Materials

- [normal.csv](resources/01-normal.csv) — Normal retail source drop for the isolated end-to-end exercise.
- [malformed.csv](resources/02-malformed.csv) — Second drop containing one valid order and one record with an invalid quantity.
- [late.csv](resources/03-late.csv) — Later-arriving correction to the earlier R100 order.
- [end-to-end-run-record.txt](resources/04-end-to-end-run-record.txt) — Preserve actual results from each integrated run without replacing earlier evidence.

## Check your understanding

The integrated platform handles the normal, malformed and late sequence.

## Next lesson

Next, trace a reported value back through its inputs and transformations.

## Complete connected practice

The [capstone implementation](practice/README.md) supplies the missing common
contract, controlled API, executable DAG, ingestion, dbt project, publication
gate, setup and end-to-end checker. File-only totals remain 35/42/52; the
constant API order adds 5.00, making combined totals 40/47/57. Do not compare
combined totals with the original file-only worksheet.
