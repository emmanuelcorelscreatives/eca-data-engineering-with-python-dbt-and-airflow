# Lesson 23: document the date-and-currency report

This optional project uses the exact saved reporting SQL and the
[authored model-properties example](../resources/01-Retail-reporting-documentation-example.txt).
The independent CSV has five explicitly authored order lines. Their dates,
currencies and net amounts are supplied directly; no time zone, currency
conversion, gross-to-net calculation or mapping from lesson20 is assumed.
The upstream model projects those fields unchanged. `O1` occurs twice on the
same date/currency so `count(*)` is visibly not a distinct order count.

## Work the properties merge

Compare `models/marts/rpt_daily_sales.sql` with the properties. The model
selects two grouping columns, counts lines, and sums the supplied net amounts
within each currency. There is no basis here for inventing tax/discount rules.
The completed active YAML is the worked merge. To practice it in a fresh
scratch copy, compare `reference/starter-properties.yml.txt` (one existing
model and an `order_date` not-null test) with
`reference/authored-properties.yml.txt` (the authored description and owner
block). Start from the starter in your editor, merge descriptions/owner under
the existing model and existing `order_date` column entry, and compare with
the completed YAML before saving it in `models/marts/rpt_daily_sales.yml`.
Keep the single model entry and the existing test. The `.txt` references are
not parsed by dbt. The test is specific to this training example, not a change
to the authored handout or a substitute for checking report meaning.

## Start your own disposable Unix-only database

Use non-root PostgreSQL 16 tools (`initdb`, `pg_ctl`, `createdb`, `psql`),
Python 3.12 and a separate dbt environment matching `requirements.lock.txt`,
copied exactly from lesson24 (Core 1.10.23 / postgres adapter 1.10.0). Use
existing provisioned tools; an Ubuntu base image may lack them or the venv
package. If needed on your own provisioned machine, create a separate env
with `python3.12 -m venv .venv-dbt` and install the lock with
`.venv-dbt/bin/python -m pip install -r requirements.lock.txt`. Do not use an
Airflow environment or add tools to a shared lab yourself.

Copy this whole practice directory to a fresh private scratch folder. Start
a new cluster just for this lesson, never reuse a course or shared database:

```sh
umask 077
LAB=$(mktemp -d /tmp/lesson23.XXXXXXXX)
mkdir "$LAB/socket"
initdb -D "$LAB/data" -U "$(id -un)" --auth-local=trust --auth-host=reject
pg_ctl -D "$LAB/data" -l "$LAB/postgres.log" \
  -o "-k $LAB/socket -c listen_addresses='' -p 55423" -w start
export PGHOST="$LAB/socket" PGPORT=55423 PGUSER="$(id -un)" PGDATABASE=retail
unset PGSERVICE PGSERVICEFILE PGHOSTADDR PGOPTIONS
createdb --maintenance-db=postgres -O "$PGUSER" retail
psql -X -v ON_ERROR_STOP=1 -c "COMMENT ON DATABASE retail IS 'lesson23-disposable-training-only';"
```

Run commands separately and stop on unexpected errors. Trust is limited to
the owned socket in a private mode700 parent; there is no IP listener. Never
mark an existing database to pass the guard, or print passwords/DSNs. The
runner requires an owned Unix socket, matching local DB owner and marker;
setup refuses preexisting user relations or either lesson schema. Setup uses
transactional plain CREATE/COPY, not replacement. The document run checks
exact input, schema markers, and an empty model schema before dbt writes.

## Run and verify SQL, test and documentation artifacts

From the scratch practice root with the separate dbt environment active:

```sh
sh run.sh setup
sh run.sh document
```

Expected exact report (two dates, two independent currency groups per date):

| Order date | Currency | Order-line count | Net sales amount |
|---|---|---:|---:|
| 2026-10-01 | EUR | 1 | 9.25 |
| 2026-10-01 | USD | 2 | 27.50 |
| 2026-10-02 | EUR | 1 | 3.00 |
| 2026-10-02 | USD | 1 | 5.50 |

The USD October 1 row counts two lines but only one distinct order. Do not
sum USD and EUR as one monetary total. Compare actual outputs under
`evidence/document/`: parse/list and run show the two models, `report.txt`
reports exact rows, and the retained `not_null` test has its own
`test-target/run_results.json`. Each step stops on error; do not erase evidence
or retry into a partially built or populated database.

`dbt docs generate` writes `docs-target/manifest.json`, `catalog.json`, and
`index.html`. Inspect `artifact-check.txt` and these files: the checker verifies
all four descriptions, model owner `Retail analytics`, report→fact lineage,
actual catalog columns, and the one retained test's observed result. These
checks are distinct from model execution and do not establish how a browser
renders the docs. A browser preview, if needed, is the separate action in the
lesson, not part of this runner. No server is started here.

After saving evidence, stop only your own PostgreSQL instance with
`pg_ctl -D "$LAB/data" -m fast -w stop`. Keep original inputs and logs. Use a
fresh practice copy and database for another complete run.
