# Lesson9: exact-input immutable landing exercise

Python3.8+ standard library and a local filesystem supporting hard links; no
network, database or service. Copy this `practice/` directory to a new scratch
workspace. The three `incoming/` payloads are extracted verbatim from the
original wrapped resources; `land.py` is unchanged. Run from the scratch root.
Do not run this exercise over prior evidence. Runtime is NOT RUN for this new
assembled route; expected results below are source-derived, not observed PASS.

## Preserve and inspect the first receipt

```sh
python3 land.py --input incoming/orders.csv --source retail_files --origin retail-drop/orders.csv --batch-id file-batch-001 --arrival-id receipt-001 --name orders.csv
python3 -m json.tool landing/retail_files/file-batch-001/receipt-001/manifest.json
```

Expect exact two-order payload bytes at the receipt path, a SHA256/byte count
matching `incoming/orders.csv`, and manifest provenance for the supplied
source/origin/batch/arrival. Run the same first command again separately: expect
nonzero existing-arrival refusal and BOTH old payload/manifest unchanged.
A refused receipt is the correct negative outcome, not a reason to delete it.

## Preserve the second file delivery and saved API page

```sh
python3 land.py --input incoming/orders_updated.csv --source retail_files --origin retail-drop/orders.csv --batch-id file-batch-002 --arrival-id receipt-002 --name orders.csv
python3 land.py --input incoming/page1.json --source catalog_api --origin 'controlled-api/products?page=1' --batch-id api-batch-001 --arrival-id receipt-001 --name page1.json
```

Expected file1 orders1001/1002; file2 orders1001/1002/1003. Their bytes/hashes
must differ, while the first receipt remains byte-identical. The API payload
is a SAVED synthetic two-product P10/P11 page, not a live request. Inspect each
manifest and compare landed bytes to its source. A worked diagnostic is the
extra order1003 in the second delivery: same origin does NOT mean replace old
arrival. Use new batch/arrival IDs to preserve the second source, as above.

The original `landing-demo-commands` handout includes read-only byte/hash
comparisons. This is source preservation, not schema/business validation or
accepted loading. A manifest published last marks a complete receipt, but the
payload/manifest pair is not one atomic multi-file transaction; concurrent or
crashed incomplete receipts require reconciliation, never blind overwrite.
No changes are made to the earlier L12 or capstone's separate landing contracts.
