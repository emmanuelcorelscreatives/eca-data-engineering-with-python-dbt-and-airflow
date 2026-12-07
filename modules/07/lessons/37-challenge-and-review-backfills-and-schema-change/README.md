# 37. Challenge and review: Backfills and schema change

[Course index](../../../../README.md)

## Learning objective

Verify historical corrections reconcile and an incompatible source change stops with useful evidence.

## Materials

- [review_case.py](resources/01-review_case.py) — Wrapped teaching reference for checking a historical correction and an incompatible-drop stop. Run the extracted copy below.
- [PostgreSQL export pattern](resources/02-PostgreSQL-export-pattern.txt) — Client-side CSV export pattern for taking comparable reporting snapshots. Adapt the example table and column expressions to the established warehouse before execution.
- [Challenge evidence worksheet](resources/03-Challenge-evidence-worksheet.txt) — A compact record for the independent two-drop exercise, planned for approximately 85 minutes of practice outside the video.

## Check your understanding

You can show both a reconciled correction and a defensible stop.

## Next lesson

Next, make run health visible to the people operating the platform.

## Run the file-review exercise

Use Python 3.12 (standard library) from this lesson directory. Use a fresh
local `practice/review-demo` directory: `seed` overwrites the named training
files, so never point it at real evidence or the lesson 36 working directory.

```sh
python3 practice/review_case.py seed practice/review-demo
python3 practice/review_case.py verify practice/review-demo
python3 practice/review_case.py fault-mismatch practice/review-demo
python3 practice/review_case.py verify practice/review-demo
# Expect failure above. Reseed before the separate case.
python3 practice/review_case.py seed practice/review-demo
python3 practice/review_case.py fault-unsafe practice/review-demo
python3 practice/review_case.py verify practice/review-demo
# Expect failure above. Restore training files and verify again.
python3 practice/review_case.py seed practice/review-demo
python3 practice/review_case.py verify practice/review-demo
```

[Runnable source](practice/review_case.py). On October 3 only `O-100` changes,
from 40.00 to 45.00; the two-row total changes from 100.00 to 105.00. The October
4 row stays at 30.00. The mismatch case makes the correction 50.00 and fails
against the plan. The unsafe case changes the post-failure value to 99.00 and
fails exact row comparison. Try appending an extra CSV field or changing a
byte of the saved incompatible JSON: the verifier should reject the row shape
or fingerprint, respectively. Reseed to get back to a clean pass.

A clean pass validates the packaged example files only. `failure.json` is
seeded training evidence, not a task log and not proof of publication blocking.
For the independent exercise, use the export pattern and worksheet above with
an isolated reporting target, save real before/after/failure captures, and
attach actual task logs. The October 3–4 fixtures and `order_date`/`net_amount`
columns do not match the October 14–15 `retail_replay` table in lesson 36.
