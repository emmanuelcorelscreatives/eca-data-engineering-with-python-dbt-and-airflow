# Lesson34: exact schema-compatibility gate exercise

Python3.12 standard library; no database, scheduler or network. This directory
assembles the exact contract, Python gate and four candidate drops from the
original multi-file handout. Copy it into a fresh scratch workspace and run
from the scratch root. Preserve the original inputs and gate. Runtime outcomes
for this newly assembled route are NOT RUN; expectations are static inspection.

```sh
mkdir evidence
python3 ingestion/schema_gate.py drops/baseline.csv > evidence/01-baseline.json
printf 'baseline exit: %s\n' "$?"
python3 ingestion/schema_gate.py drops/added.csv > evidence/02-added-before.json
printf 'added-before exit: %s\n' "$?"
```

Run commands separately: baseline should CONTINUE/exit0; added field
`checkout_note` is initially unapproved so STOP/exit1, with missing optional
`promo_code` still recorded. The new-field failure is expected; do not treat
optional absence as a required-field failure.

## Worked approved-addition solution

After reviewing the exact new field in this exercise only, edit two values in
scratch `contracts/retail_orders.json`: `contract_version` from1.0 to1.1,
`approved_additions` from[] to["checkout_note"]. Preserve every other contract
value. Save the before/after contract separately in your scratch evidence.
This is deliberate policy approval, not a general rule to accept unknown fields.

```sh
python3 ingestion/schema_gate.py drops/added.csv > evidence/03-added-approved.json
printf 'added-approved exit: %s\n' "$?"
python3 ingestion/schema_gate.py drops/removed.csv > evidence/04-removed.json
printf 'removed exit: %s\n' "$?"
python3 ingestion/schema_gate.py drops/type_changed.csv > evidence/05-type.json
printf 'type exit: %s\n' "$?"
```

Expected approved addition: CONTINUE/exit0, approved_additions includes
checkout_note, missing_optional includes promo_code. Removed required net_amount:
STOP/exit1, missing_required includes net_amount. Type change to `pending`:
STOP/exit1, row_errors identifies net_amount type_mismatch. Confirm the exact
stdout JSON and exit separately; a file's mere existence is not a successful
decision. Restore the exact initial contract in a new copy for another case,
not by deleting the failed evidence. This gate only records intake compatibility;
it never loads a warehouse or proves report publication blocking. Its baseline
fields/dates/amount semantics are not lesson36's snapshot-replay contract.
