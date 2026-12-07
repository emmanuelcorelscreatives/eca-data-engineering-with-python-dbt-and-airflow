# 36. Guided build: Backfills and schema change

[Course index](../../../../README.md)

## Learning objective

Process a late retail drop and a changed-schema drop under the established reprocessing rules.

## Materials

- [resources/00_seed.sql](resources/01-resources-00_seed.sql) — Create and reset only the isolated practice tables, then display the starting interval aggregates.
- [resources/late_orders_2026-10-14.csv](resources/02-resources-late_orders_2026-10-14.csv) — Immutable example of a complete historical snapshot with a correction and a late order.
- [resources/changed_orders_2026-10-15.csv](resources/03-resources-changed_orders_2026-10-15.csv) — Immutable changed-schema snapshot containing one explicitly permitted optional source field.
- [resources/check_drop.py](resources/04-resources-check_drop.py) — Decide compatibility, validate a selected snapshot, preserve input evidence, and write a canonical working copy only on acceptance.
- [resources/01_late.sql](resources/05-resources-01_late.sql) — Atomically replay the accepted October 14 complete snapshot and retain before-and-after aggregates.
- [resources/02_changed.sql](resources/06-resources-02_changed.sql) — Atomically replay the accepted changed-schema snapshot for October 15 without changing the reporting columns.
- [resources/03_export_audit.sql](resources/07-resources-03_export_audit.sql) — Export a stable, readable before-and-after record after both interval replays.

## Check your understanding

Late data is reconciled and schema changes receive an explicit decision.

## Next lesson

Next, challenge the workflow with an incompatible change.

## Runnable practice

Use the [complete setup, commands, expected rows, negative exercises and solution checks](practice/README.md).
The [extracted source files](practice/resources/) are executable; the wrapped
handouts above are reading references. A successful validator is not itself a
successful database replay. Both gates and the final row checks are required.
