# Lesson 20: four-model graph with deterministic physical inputs

This optional project supplies the exact physical table/column names assumed
by the [authored four-model example](../resources/01-Retail-dbt-model-files.txt).
The four SQL model bodies are unchanged. If you already have an established
warehouse, the original table/column adaptation route still applies instead.
Do not load these practice inputs into that warehouse.

The fixture CSVs are newly authored deterministic teaching inputs, not recovered
retail data or outputs from lessons18,21 or23. `order_date` is already a date:
no timestamp, timezone conversion, arrival timestamp or currency/net mapping
is introduced. Prices/amounts use one fixture currency, gross quantity×price
only. Product IDs are unique on the reference side; the missing-product case
is intentional and must not be repaired by dropping or joining away its line.

## Owned isolated setup

Use PostgreSQL16 tools (`initdb`, `pg_ctl`, `createdb`, `psql`), Python3.12 and
a separate dbt environment matching `requirements.lock.txt`. This is the exact
lesson24 lock (Core1.10.23, postgres adapter1.10.0), not the Airflow environment.
Use existing provisioned tools; ask your lab administrator if absent. A bare
Ubuntu image need not include PostgreSQL/dbt or `python3.12-venv`. On your own
provisioned machine, an optional new environment is `python3.12 -m venv .venv-dbt`
then `.venv-dbt/bin/python -m pip install -r requirements.lock.txt`; activate it
before running model commands. No runtime result is implied by these steps.

Copy the entire practice directory to a NEW private scratch folder. As a
non-root user create a separate disposable cluster, not the lesson21 cluster:

```sh
umask 077
LAB=$(mktemp -d /tmp/lesson20.XXXXXXXX)
mkdir "$LAB/socket"
initdb -D "$LAB/data" -U "$(id -un)" --auth-local=trust --auth-host=reject
pg_ctl -D "$LAB/data" -l "$LAB/postgres.log" \
  -o "-k $LAB/socket -c listen_addresses='' -p 55420" -w start
export PGHOST="$LAB/socket" PGPORT=55420 PGUSER="$(id -un)" PGDATABASE=retail
unset PGSERVICE PGSERVICEFILE PGHOSTADDR PGOPTIONS
createdb --maintenance-db=postgres -O "$PGUSER" retail
psql -X -v ON_ERROR_STOP=1 -c "COMMENT ON DATABASE retail IS 'lesson20-disposable-training-only';"
```

Run separately; stop on any unexpected error. Trust authentication is limited
to the private socket in the mode700 parent; no IP listener is enabled. The
marker is an explicit opt-in, not proof of isolation on its own. Keep the
cluster/directory identity; never mark an existing real database to bypass a
guard. Never print passwords, full connection strings or environment dumps.

The runner verifies a socket/directory owned by the current OS user, database
owner, local-only connection and marker. Setup refuses existing `retail_stage`
or `lesson20_models` schemas or any user relation; plain CREATE/COPY inside a
bounded transaction never replaces/truncates old input. Preserve evidence of
any refusal. This exercise does not modify a shared dbt profile.

## Baseline prediction and execution

From the scratch practice root, with the dbt environment active:

```sh
sh run.sh setup
sh run.sh baseline
```

Predict the two order lines for P10 on October1: 2×10 + 1×10 =30, three units.
P20 contributes3×4 =12; October2 P10 contributes1×5 =5. Read actual model-list,
run logs, manifest/run_results and reconciliation output under
`evidence/baseline/`. The upstream-inclusive selector must list exactly
`stg_order_lines`, `stg_products`, `int_order_lines_enriched`, `rpt_daily_sales`;
printed listing order is not execution order. Parse proves structure, run
executes SQL, and the independent SQL comparison checks actual rows.

| Date | Product | Name | Units | Gross |
|---|---|---|---:|---:|
| 2026-10-01 | P10 | Canvas tote | 3 | 30.00 |
| 2026-10-01 | P20 | Notebook | 3 | 12.00 |
| 2026-10-02 | P10 | Canvas tote | 1 | 5.00 |

Expected baseline:4 staging/intermediate order lines,2 products,3 reporting
groups,7 units and47.00 gross. These are source-derived expectations; compare
all groups and nulls, not only a grand total.

## Unmatched product challenge

```sh
sh run.sh unmatched
```

The added exact row is L5/O4, October2, P99, quantity2, unit_price7.50. No P99
product is inserted. Predict one new reporting group for P99 with a **NULL**
product_name (not the string "NULL"),2 units and15.00 gross. Existing groups
remain identical. The left join retains the line:5 staging/intermediate order
lines,2 products,4 reporting groups,9 units and62.00 gross. A missing product
is the negative condition, not an expected command failure. If an inner join
drops that line, `check.sql` rejects the missing group and wrong reconciliation.
Do not alter the four models or invent a product name to conceal the case.

Each runner invocation retains a separate evidence directory and stops on any
unexpected nonzero result; it never retries, overwrites old reports, resets
fixtures or changes a model/test to force success. The unmatched addition
requires exact baseline input and refuses repetition. For another sequence,
use a new marked disposable database and fresh scratch copy. `check.sql`
uses temp expected tables but does not mutate permanent data. A successful
example establishes this model graph only, not source freshness, docs,
scheduling or recovery.

Stop only your own cluster with `pg_ctl -D "$LAB/data" -m fast -w stop` after
saving the reports and PostgreSQL log. Preserve evidence and original fixtures.
No hosted runner, public API, Airflow or shared service is needed.
