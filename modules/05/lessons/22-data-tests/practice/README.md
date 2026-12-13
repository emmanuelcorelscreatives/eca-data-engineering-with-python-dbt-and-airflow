# Lesson 22: complete local dbt assertion exercise

## Contract and provenance

This standalone project fills the missing `dim_products` and `fct_order_items`
model dependency in the original lesson. Its seed values, YAML assertions and
singular value test are extracted unchanged from
[the original file handout](../resources/01-Lesson-22-data-test-files.txt).
The other original [commands](../resources/02-Lesson-22-command-sequence.txt)
and [checklist](../resources/03-Data-test-implementation-checklist.txt) remain
teaching references. Use the complete sequence here: seed **both** inputs before
building either model. This is not lesson 18's warehouse or lesson 24's graph.

One fact row is one supplied order item occurrence. The thin models project all
seed rows without joining, deduplicating, filtering or correcting them. This is
necessary so assertions can expose the deliberately bad rows. Money is quantity
× unit_price in one fixture currency, with no discounts, refunds or conversion.

## Setup — only in a dedicated local scratch environment

Use Python 3.12 and PostgreSQL 16. Make a scratch copy of this `practice/`
directory before changing the active seed. Create a NEW empty disposable local
database; the lab writes `retail_lesson22` and dbt's failure-audit schema.
Set explicit `PGHOST`, `PGPORT`, `PGUSER`, `PGDATABASE`, and private `PGPASSWORD`
only if required. Verify those settings identify your own lab, not a shared
warehouse. Prefer an absolute private Unix socket directory for `PGHOST`.
The profile consumes the settings but does not enforce local ownership/emptiness;
that remains a required operator check before commands below. Never save a
password in Git, an evidence transcript, or a copied profile.

Use a separate dbt virtual environment, NEVER the Airflow environment. Reuse
lesson 24's [Python 3.12 dependency lock](../../24-guided-build-dbt-transformations-and-tests/practice/requirements.lock.txt)
(Core 1.10.23 / postgres adapter 1.10.0).

On Ubuntu 24.04 with the system Python 3.12, install `python3.12-venv`
on your own training machine if `venv` reports that `ensurepip` is missing
(or ask your lab administrator). If you already have a separate Python 3.12
dbt environment matching this lock, activate it and skip this setup block.
If creating the environment from the tracked practice directory, run:

```sh
python3.12 -m venv .venv-dbt
.venv-dbt/bin/python -m pip install -r ../../24-guided-build-dbt-transformations-and-tests/practice/requirements.lock.txt
.venv-dbt/bin/python -m pip check
```

In a detached scratch copy, use an absolute path to the supplied lock instead.
These are student setup instructions, not a claim that installation or this
project's runtime has been verified. Activate the isolated dbt environment for
the remaining commands, run from the scratch `practice/` directory, and set:

```sh
export DBT_SEND_ANONYMOUS_USAGE_STATS=false
# Set PGHOST/PGPORT/PGUSER/PGDATABASE for your NEW disposable database privately.
# Establish that database identity before any seed/build operation.
psql -X -v ON_ERROR_STOP=1 -c 'SELECT current_database(), current_user;'
psql -X -v ON_ERROR_STOP=1 -c "SELECT table_schema,table_name FROM information_schema.tables WHERE table_schema NOT IN ('pg_catalog','information_schema');"
# STOP if user tables exist or the destination is not your dedicated lab.
mkdir evidence
```

The local profile is always passed explicitly. `variants/*.txt` files are inert:
only the single CSV under `seeds/` is active. Each case uses a new target/log
folder so later invocations do not overwrite earlier artifacts. Stop on any
unexpected nonzero exit; only the negative **test** invocation should fail.

## Clean baseline

```sh
cp variants/clean-retail_order_items.csv.txt seeds/retail_order_items.csv
dbt seed --full-refresh --profiles-dir profiles --target-path evidence/clean/seed-target --log-path evidence/clean/seed-logs
dbt run --profiles-dir profiles --target-path evidence/clean/run-target --log-path evidence/clean/run-logs
dbt test --store-failures --profiles-dir profiles --target-path evidence/clean/test-target --log-path evidence/clean/test-logs
```

Expect 2 products, 3 fact rows, distinct keys `1001-1`, `1001-2`, `1002-1` and
amount **75.00** (`2×10 + 1×25 + 3×10`). All configured assertions should pass.
Inspect actual `manifest.json` and `run_results.json` in each target directory;
compare your observations with the bounded verification below.

## Negative input and worked diagnosis

```sh
cp variants/negative-retail_order_items.csv.txt seeds/retail_order_items.csv
dbt seed --full-refresh --profiles-dir profiles --target-path evidence/negative/seed-target --log-path evidence/negative/seed-logs
dbt run --profiles-dir profiles --target-path evidence/negative/run-target --log-path evidence/negative/run-logs
# Expected nonzero TEST outcome; preserve it rather than changing the assertions.
if dbt test --store-failures --profiles-dir profiles --target-path evidence/negative/test-target --log-path evidence/negative/test-logs; then
  printf 'Unexpected zero exit; inspect evidence and stop.\n'
else
  printf 'negative test exit: %s\n' "$?" | tee evidence/negative/test-exit.txt
fi
```

Expect 2 products and 5 fact rows, amount **85.00** (`75+1×10+0×(-2)`). The
original three distinct defect types must be detected:

| Assertion | Worked reason for failure |
|---|---|
| `unique_fct_order_items_order_item_key` | `1001-1` appears twice. |
| `valid_fct_order_items_product` | One row references absent product `P999`. |
| `assert_valid_order_item_values` | `1003-1` has quantity 0 and unit_price -2.00. |

A nonzero exit alone is not proof: confirm the three named tests failed for
the intended conditions, not a connection, compilation or SQL error.
Not-null assertions and product uniqueness should still pass. Do not prescribe
a framework-wide failure-row count: inspect the actual named test artifacts
and stored failure relations. One row violates both quantity and price, while
one repeated key involves two occurrences. A correct total alone cannot reveal
these defects; the quantity-zero row contributes no amount despite its negative
price. Use read-only SQL in this lab to diagnose without mutating its tables:

```sql
SELECT count(*) AS fact_rows, sum(quantity*unit_price) AS amount
FROM retail_lesson22.fct_order_items;
SELECT order_item_key, count(*) FROM retail_lesson22.fct_order_items
GROUP BY order_item_key HAVING count(*) > 1;
SELECT f.order_item_key, f.product_id FROM retail_lesson22.fct_order_items f
LEFT JOIN retail_lesson22.dim_products p USING (product_id)
WHERE p.product_id IS NULL;
SELECT order_item_key,quantity,unit_price FROM retail_lesson22.fct_order_items
WHERE quantity IS NULL OR quantity<=0 OR unit_price IS NULL OR unit_price<0;
```

## Restore the exact input, not a weaker test

```sh
cp variants/clean-retail_order_items.csv.txt seeds/retail_order_items.csv
dbt seed --full-refresh --profiles-dir profiles --target-path evidence/restored/seed-target --log-path evidence/restored/seed-logs
dbt run --profiles-dir profiles --target-path evidence/restored/run-target --log-path evidence/restored/run-logs
dbt test --store-failures --profiles-dir profiles --target-path evidence/restored/test-target --log-path evidence/restored/test-logs
```

Expected: all original assertions pass again, exact original 3 fact rows and
2 products, amount75.00. Preserve separate clean, negative and restored query
captures alongside artifacts/logs; do not treat stale files or a printed
expectation as success. Restore only the scratch seed; retain the exact original
negative variant and failed evidence. Do not filter the faulty rows in the models
or weaken a test to make the exercise green.

## Verification limits and cleanup

The exact seed, model and test files were verified on 2026-12-12 with
Python 3.12, dbt Core 1.10.23, postgres adapter 1.10.0, and a fresh PostgreSQL
16 database reachable only through a private Unix socket. The non-root local
run checked the connection, loaded both seeds before the models in each phase,
and captured distinct node results and SQL snapshots.

| Local phase | Fact rows | Products | Amount | Observed dbt tests |
|---|---:|---:|---:|---|
| Clean | 3 | 2 | 75.00 | 7 passed |
| Negative | 5 | 2 | 85.00 | 4 passed; exactly the 3 named tests above failed |
| Restored | 3 | 2 | 75.00 | 7 passed; exact clean fact and product rows restored |

The negative results and failure-table contents were captured before restoration.
The dedicated database process was stopped afterward. Earlier attempts stopped
at harness preflight or CLI argument errors before running any data phase;
those stops are not test or database failures. Your own run still needs its
own evidence. This exercise does not
publish reports, deploy a scheduler, invoke hosted CI, or establish whole-course
readiness. It requires no cloud, hosted data service or paid calls. After a real
run, stop only your own disposable instance and retain evidence; never stop a
shared service or drop a shared database. Failure-audit tables may be replaced by
later tests, so retain negative test artifacts/query captures before restoration.
