#!/bin/sh
# Invoke with sh run.sh MODE; keep evidence in this scratch project.
set -eu
umask 077
cd -P -- "$(dirname -- "$0")"
[ "$#" -eq 1 ] || { printf '%s\n' 'Usage: sh run.sh setup|initial|warn|error|fresh' >&2; exit 2; }
mode=$1
case "$mode" in setup|initial|warn|error|fresh) ;; *) exit 2 ;; esac
fail() { printf '%s\n' "$1" >&2; exit 2; }
[ "${PGDATABASE:-}" = retail ] || fail 'Set PGDATABASE=retail for the disposable lab.'
case "${PGHOST:-}" in /*) ;; *) fail 'Set PGHOST to the absolute private Unix socket directory.' ;; esac
case "$PGHOST" in *,*) fail 'Use one socket directory, not a host list.' ;; esac
[ -n "${PGUSER:-}" ] || fail 'Set the disposable cluster owner in PGUSER.'
case "${PGPORT:-}" in ''|*[!0-9]*) fail 'Set the private lab PGPORT.' ;; esac
[ -S "$PGHOST/.s.PGSQL.$PGPORT" ] || fail 'Private PostgreSQL socket is absent.'
[ -O "$PGHOST" ] && [ -O "$PGHOST/.s.PGSQL.$PGPORT" ] || fail 'Socket and directory must be owned by this OS user.'
[ -z "${PGSERVICE:-}${PGSERVICEFILE:-}${PGHOSTADDR:-}${PGOPTIONS:-}" ] || fail 'Unset libpq service/host-address/options overrides.'
# Protect against accidental settings drift; the directory and cluster must still be yours.
export PGCONNECT_TIMEOUT=5 DBT_SEND_ANONYMOUS_USAGE_STATS=false
psql_lab() { psql -X -v ON_ERROR_STOP=1 "$@"; }
identity=$(psql_lab -Atc "SELECT current_database() = 'retail' AND inet_client_addr() IS NULL AND current_user = session_user AND current_user = pg_get_userbyid(datdba) AND shobj_description(oid, 'pg_database') = 'lesson21-disposable-training-only' FROM pg_database WHERE datname = current_database();")
[ "$identity" = t ] || fail 'Wrong database, connection, owner or disposable-lab marker.'
case "$mode" in setup) ;; *) command -v dbt >/dev/null || fail 'Activate the isolated dbt lab environment.' ;; esac
mkdir -p evidence
out="evidence/$mode"
mkdir "$out" || fail 'That evidence directory already exists; preserve it and use a fresh scratch copy for a new sequence.'
if [ "$mode" = setup ]; then
    psql_lab -f setup.sql > "$out/setup.txt" 2>&1
    exit
fi
if [ "$mode" != initial ]; then
    psql_lab -v scenario="$mode" -f scenario.sql > "$out/scenario.txt" 2>&1
fi
psql_lab -f inspect.sql > "$out/arrival-ages.txt" 2>&1
# One target/log directory per mode preserves previous observations.
export DBT_TARGET_PATH="$out/target" DBT_LOG_PATH="$out/logs"
dbt parse --profiles-dir profiles > "$out/parse.txt" 2>&1
dbt ls --profiles-dir profiles --resource-type source > "$out/source-list.txt" 2>&1
if dbt source freshness --profiles-dir profiles --select source:retail_raw > "$out/freshness.txt" 2>&1; then
    status=0
else
    status=$?
fi
printf '%s\n' "$status" > "$out/freshness-exit.txt"
printf 'Evidence: %s; freshness exit: %s\n' "$out" "$status"
exit "$status"
