# 18. Guided build: Warehouse staging and modeling

[Course index](../../../../README.md)

## Learning objective

Create staging and analytical tables with documented grain.

## Materials

- [warehouse_setup.sql](resources/01-warehouse_setup.sql) — Create isolated accepted example inputs, staging and analytical tables, grain documentation, and a persistent comparison table.
- [warehouse_sync.sql](resources/02-warehouse_sync.sql) — Move current accepted rows through staging into the product dimension and order-line fact, and retain a calculated comparison for a supplied run label.
- [warehouse_late.sql](resources/03-warehouse_late.sql) — Add a delayed product description and a sale whose purchase time precedes the original sample.
- [PostgreSQL command references](resources/04-PostgreSQL-command-references.txt) — Supporting documentation for the PostgreSQL behavior used by the runnable example.

## Runnable practice

Use the [practice files and setup](practice/README.md). The [retail lab route](../../../../LAB-ROUTE.md) describes the fixture boundaries.

## Check your understanding

The warehouse contains documented staging and analytical tables.

## Next lesson

Next, test whether their counts and totals survive a changed input.
