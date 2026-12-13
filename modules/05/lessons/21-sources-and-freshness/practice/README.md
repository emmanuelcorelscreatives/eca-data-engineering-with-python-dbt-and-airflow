# Lesson 21: controlled warehouse-arrival freshness

Use this opt-in exercise only in a NEW learner-owned disposable PostgreSQL
cluster with database `retail`, never in an existing warehouse or the other
lessons' databases. It supplies the declared `raw.retail_orders` and
`raw.retail_products` relations, each with one synthetic training identifier
and `ingested_at`. There is no sales/product-key mapping or business data.
The source YAML and its thresholds are unchanged: orders warn/error after
26/30 hours; product catalog after 7/9 hours. These relations are a training
setup for freshness, not evidence of arrivals from the Python pipeline.

## Prerequisites and private setup

Use non-root PostgreSQL 16 tools (`initdb`, `pg_ctl`, `createdb`, `psql`), Python
3.12 and a separate existing dbt environment matching `requirements.lock.txt`.
The lock is copied exactly from lesson24: Core 1.10.23, postgres adapter 1.10.0.
Do not use the Airflow environment. A bare Ubuntu image may not include these
tools or `python3.12-venv`; have the lab administrator provision them before
this exercise. If creating an environment on your own provisioned machine,
use `python3.12 -m venv .venv-dbt` followed by
`.venv-dbt/bin/python -m pip install -r requirements.lock.txt` and activate it.
An already matching environment avoids reinstalling. No VM compatibility or
native runtime result is established by these instructions.

Copy this whole directory to a NEW private scratch folder. The following is
for your own terminal, not a shared host. Keep the scratch directory and PG
process alive until all observations are saved. Never print a password, DSN
or environment dump into evidence. Local trust below is limited to the
private Unix socket in the mode700 parent; no IP listener is enabled.

```sh
umask 077
LAB=$(mktemp -d /tmp/lesson21.XXXXXXXX)
mkdir "$LAB/socket"
initdb -D "$LAB/data" -U "$(id -un)" --auth-local=trust --auth-host=reject
pg_ctl -D "$LAB/data" -l "$LAB/postgres.log" \
  -o "-k $LAB/socket -c listen_addresses='' -p 55421" -w start
export PGHOST="$LAB/socket" PGPORT=55421 PGUSER="$(id -un)" PGDATABASE=retail
unset PGSERVICE PGSERVICEFILE PGHOSTADDR PGOPTIONS
createdb --maintenance-db=postgres -O "$PGUSER" retail
psql -X -v ON_ERROR_STOP=1 -c "COMMENT ON DATABASE retail IS 'lesson21-disposable-training-only';"
```

Run the commands separately and stop on any unexpected error. Keep this exact
cluster identity; do not aim a marker at a preexisting database. The marker
is an explicit learner acknowledgement, not proof of isolation by itself.
The runner requires a socket/directory owned by the current OS user, the
`retail` database owned by the connecting DB role, local transport, and this
marker. Setup refuses an existing `raw` schema or any user relation, and uses
plain transactional CREATE statements, not overwrite/drop/truncate. An
interrupted or repeated setup must be investigated, not retried blindly.

## Capture the initial real insert and age

From the scratch practice directory with the dbt environment active:

```sh
sh run.sh setup
sh run.sh initial
```

The setup uses `clock_timestamp()` defaults when the learner actually inserts
the two rows. Read `evidence/initial/arrival-ages.txt`, source-list and parse
logs, the freshness exit, and `target/sources.json` under the same case folder.
Expect exactly two source nodes, one row per relation and recent non-null
arrival maxima. Predict pass only if the measured ages remain within each
warning threshold. A long delay after setup can change that prediction.
Read the actual `max_loaded_at`, `snapshotted_at`, age, criteria and status
from dbt; do not replace them with sample timestamps or a presumed PASS.

## Explicit training lateness and restoration

```sh
sh run.sh warn
sh run.sh error
# The error freshness invocation should return nonzero; inspect it separately.
sh run.sh fresh
```

Run each separately, not as a fail-fast chain. Stop on an unexpected parse,
connection or SQL error. Only the error case's freshness command is intended
to return nonzero; a nonzero exit alone is not the expected outcome.

| Mode | Assigned order/catalog ages at scenario update | Expected promptly afterward |
|---|---|---|
| initial | Actual insert time, no backdating | Pass if actual ages are at or below 26/7h |
| warn | 28h / 8h before actual update | Both warn; orders below30h and catalog below9h |
| error | 32h / 10h before actual update | Both error and freshness nonzero |
| fresh | Actual update time, no backdating | Both pass if checked promptly |

Older timestamps are explicitly simulated late training states, not original
production history. Scenario updates require the marked schema/tables and
exact one-row training IDs; they never change thresholds or fixture counts.
The runner saves a separate case directory and refuses to reuse it. It does
not auto-retry errors or reset old evidence. Compare SQL's measured ages with
dbt's later timestamps: the checks occur at different moments. Near a threshold
or after a long wait, actual age takes precedence over the table prediction.
The fresh case resets these synthetic rows only; it is not a source reload or
proof of pipeline recovery. No transformation models need to be run.

`inspect.sql` is read-only and uses UTC for displayed timestamps. The authored
source descriptions are retained as reference; this synthetic opt-in setup
does not claim the Python pipeline loaded these tables. Data freshness alone
does not establish completeness or business validity.

## Stop your own cluster and keep evidence

After reviewing all four actual reports, run `pg_ctl -D "$LAB/data" -m fast -w stop`
only for the cluster you created above. Preserve its log and the scratch
`evidence/` directory. Do not clear shared data, delete prior evidence, or
stop another PostgreSQL service. No hosted runner, Docker, Airflow, public API
or external data is required.
