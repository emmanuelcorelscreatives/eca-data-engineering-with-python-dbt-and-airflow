# Lesson11: exact-input SQLite repeat-load exercise

Python3 standard library only, including SQLite. No server, network or package
installation. The original unchanged `ingestion/load_demo.py` reads its sibling
`retail_orders.csv`; that exact four-row source is now supplied unwrapped. Copy
this entire directory to a NEW scratch workspace and run from its root:

```sh
python3 ingestion/load_demo.py
python3 ingestion/load_demo.py
```

Run separately and save both outputs if desired; do not pipe over an earlier
receipt. Expected first run: outcome=loaded, added_this_attempt=3,
accepted_for_drop=3, rejects_for_drop=1, accepted_total=3. Expected repeat:
outcome=skipped, added_this_attempt=0, same counts and same source_sha256;
run_id is new but first_run_id retains the first successful attempt. The reject
has missing order_id, source_row4, original storeS-02/total_cents700.

## Inspect the actual SQLite state (only after running)

```sh
python3 - <<'PY'
import sqlite3
from pathlib import Path
p = Path('ingestion/idempotent_demo.sqlite3').resolve()
# mode=ro prevents accidentally creating an empty DB when the path is wrong.
with sqlite3.connect(p.as_uri() + '?mode=ro', uri=True) as db:
    for table in ('source_loads', 'run_attempts', 'accepted_orders', 'rejected_orders'):
        print(table, db.execute('SELECT * FROM ' + table).fetchall())
PY
```

Worked expected accepted orders: O-1001/S-01/2599, O-1002/S-01/1450,
O-1003/S-02/3100 (integer cents; sum7149). Exactly one source_loads entry,
two distinct attempt rows loaded/skipped, three accepted rows and one retained
reject after the two runs. The transaction protects the database load decision;
source fingerprints deduplicate exact source occurrences, not global business
keys. Changing source bytes creates another snapshot and can add matching order
IDs; this is not a correction/upsert exercise. Do not change source bytes to
make a failed check look green. Keep the original CSV and SQLite receipts.

This new assembled route has offline payload/arithmetic/AST checks only.
Actual first/repeat SQLite runtime is NOT RUN; no lesson12 or29 success is
substituted for it. Generated DB/output stays only in your scratch directory.
