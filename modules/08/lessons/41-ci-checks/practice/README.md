# Lesson 41: Python fixture checks

This folder assembles the Python portion of the [original CI handout](../resources/01-Retail-CI-example-files.txt).
Run from this `practice/` directory in a disposable copy, using Python 3.12
and an existing isolated environment with `pytest` (and `ruff` for linting).
This portion needs no PostgreSQL, dbt, network or hosted runner. Do not replace
the original two CSV fixtures or the deliberately failing demonstration.

```sh
ruff check ci_lab/ingestion ci_lab/tests
python -m pytest -q ci_lab/tests/test_orders.py
python -m pytest -q ci_lab/tests/demo_bad_fixture.py
python -m pytest -q ci_lab/tests/test_orders.py
```

Run each command separately. The regular suite contains the two original checks
and two row-width cases. The clean file has three orders totaling 2,500 cents;
the exact duplicate fixture is rejected with `duplicate order_id: O-101`.
Only the explicit `demo_bad_fixture.py` invocation should fail: it does not
expect that exception. Read the diagnostic, then rerun the regular suite
without editing either fixture.

## Exercise and worked diagnosis

A CSV header can match while an individual record has too many or too few
fields. Predict what should happen if a fourth cell is appended to the first
order. `csv.DictReader` stores extra cells under a `None` key and pads short
records with `None` values. Checking only the named columns can miss overflow.
The validator checks both cases before validating identifiers or amounts and reports
`wrong number of fields in CSV record 2` for either derived case. Record 2 is
the second logical CSV record counting the header, not a physical line number
when quoted fields span lines. Empty cells still go through the original
business rules. The regression cases create their own temporary inputs; the
supplied clean and duplicate files remain byte-for-byte unchanged.

For the dbt and hosted workflow sections, follow the linked handout’s separate
training setup. Check the actual output for each step. Python fixture checks
do not establish that the dbt model or a pipeline recovery succeeded.
