# Schema-check exercise: exact input, diagnostics and repaired solution

This directory supplies the missing `fixtures/orders_sample.csv` expected by
this lesson's existing checker. The seven data lines are extracted from the
wrapped original resource without repairing its deliberate defects. Use Python
3.12; no packages, database, container, cloud account or service are needed.

From this directory, run the disposable check first:

```sh
python3.12 check_exercise.py
```

Expected: **3 tests, OK**. The tests execute the real ingestion checker in fresh
temporary directories. They verify exact accepted rows, five diagnostic types,
raw-line provenance, repeat output stability, a repaired exercise solution, and
whole-file header/size guards. Temporary directories are removed on completion.
This is actual local Python execution, not an Airflow/dbt/native platform run.

## Inspect the original exercise

Copy this `practice/` directory to your own scratch directory first. From the
scratch copy (the script's paths are relative to the working directory):

```sh
python3.12 ingestion/schema_check.py
cat accepted/orders_sample.jsonl
cat rejects/orders_sample.jsonl
```

Expected summary: `accepted=2 rejected=5`. Exit status is zero because row
quarantine is the expected result, not a whole-file failure. Accepted rows are
R-101 (quantity 2, price 12.50, source line 2) and R-105 (quantity 1, price 7.25,
source line 6). Diagnostic line numbers include the CSV header:

| Line | Order | Field | Error code |
|---|---|---|---|
| 3 | R-102 | product_id | missing_required |
| 4 | R-103 | quantity | invalid_integer |
| 5 | R-104 | unit_price | invalid_decimal |
| 7 | R-106 | record | column_count |
| 8 | R-107 | record | csv_parse_error |

Every reject retains source path, physical line number, original raw line,
parsed values (null when parsing fails), and error detail. Do not silently
replace the rejected values with guessed business data.

## Exercise and worked solution

In a **second scratch copy**, repair the deliberately bad fixture. For this
exercise only, the supplied correction contract is: R-102 has product P-11;
R-103 quantity is 2; R-104 unit price is 4.00; R-106 unit price is 6.00; R-107 unit
price is 4.00. These are explicit teaching assumptions, not recovered source
facts. One worked answer is:

```csv
order_id,product_id,quantity,unit_price
R-101,P-10,2,12.50
R-102,P-11,1,9.00
R-103,P-12,2,5.00
R-104,P-13,3,4.00
R-105,P-14,1,7.25
R-106,P-15,1,6.00
R-107,P-16,1,4.00
```

Run the unchanged checker again: expect `accepted=7 rejected=0`, exactly keys
R-101 through R-107 and an empty reject file. The automated checker tests this
solution in isolation; it never replaces the original fixture.

Then change the header to `id,...`, or append an eighth physical data line.
Each should exit nonzero before rewriting either output. Existing output files
can therefore be **stale after a failed run**: check the process exit code and
retain the prior evidence rather than treating those files as the new result.

## Scope and limits

This is a seven-physical-line, one-record-per-line teaching contract; embedded
newlines in CSV fields are not supported. Quantity uses digits-only syntax and
price uses unsigned two-decimal syntax. This is not a complete business-rule
validator: it does not enforce positive quantity, unique order keys or foreign
keys. Repeating unchanged input rewrites the same JSONL files rather than
appending, but this is not a transactional warehouse-load/idempotency proof.
Outputs are not an atomic pair on an I/O failure. Keep scratch outputs separate
from original resources and do not use this script for production data.
