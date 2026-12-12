# 9. Landing zones

[Course index](../../../../README.md)

## Learning objective

Preserve immutable source copies with enough provenance to identify their origin.

## Materials

- [land.py](resources/01-land.py) — Copy one already-extracted payload into a non-replacing landing receipt and record its provenance.
- [incoming/orders.csv](resources/02-incoming-orders.csv) — First synthetic extracted retail-file payload for the landing demonstration.
- [incoming/orders_updated.csv](resources/03-incoming-orders_updated.csv) — Second synthetic delivery from the same logical upstream file location.
- [incoming/page1.json](resources/04-incoming-page1.json) — Synthetic saved response body representing one already-extracted API page.
- [landing-demo-commands](resources/05-landing-demo-commands.txt) — Run and inspect the three receipts from the retail project directory.

## Complete local practice route

Exact unwrapped incoming payloads now accompany `land.py`. See [setup, inputs, expected results and solution](practice/README.md).
Original wrapped resources remain unchanged. Runtime outcomes for this new route
are not claimed.

## Check your understanding

Every received batch has a preserved copy and a traceable origin.

## Next lesson

Next, separate malformed records from data that can proceed.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [land.py](practice/land.py)
