"""Real local DAG.test negative fixture; requires a NEW empty lab database."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
EXPECTED = [
    ("retail-orders-demo-001:order-101", "order-101"),
    ("retail-orders-demo-001:order-102", "order-102"),
    ("retail-orders-demo-001:unexpected", "unexpected"),
]


def check(output):
    import psycopg2

    for key in ("PGHOST", "PGPORT", "PGUSER", "PGDATABASE"):
        if not os.environ.get(key):
            raise ValueError("Set explicit disposable database destination: " + key)
    host = os.environ["PGHOST"]
    if not (host.startswith("/") or host in ("127.0.0.1", "localhost")):
        raise ValueError("Only a local lab endpoint is allowed")
    # Reconstruct connection parameters: do not inherit a PG service/URI/options.
    params = {"host": host, "port": int(os.environ["PGPORT"]),
              "user": os.environ["PGUSER"], "dbname": os.environ["PGDATABASE"],
              "password": os.environ.get("PGPASSWORD", ""), "connect_timeout": 5}
    with closing(psycopg2.connect(**params)) as conn, conn.cursor() as cur:
        cur.execute("SELECT count(*) FROM information_schema.tables WHERE "
                    "table_schema NOT IN ('pg_catalog','information_schema')")
        if cur.fetchone()[0]:
            raise ValueError("New empty disposable database required; nothing cleared")
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    home = output / "airflow-home"
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("AIRFLOW", "PG"))}
    env.update(
        PYTHONDONTWRITEBYTECODE="1", AIRFLOW_HOME=str(home),
        AIRFLOW__CORE__DAGS_FOLDER=str(ROOT), AIRFLOW__CORE__LOAD_EXAMPLES="False",
        AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=f"sqlite:///{home}/airflow.db",
        AIRFLOW_CONN_RETAIL_WAREHOUSE=json.dumps({
            "conn_type": "postgres", "host": host, "port": params["port"],
            "login": params["user"], "password": params["password"],
            "schema": params["dbname"],
        }),
    )

    def execute(args, name):
        with (output / name).open("x") as log:
            subprocess.run(args, cwd=ROOT, env=env, stdout=log,
                           stderr=subprocess.STDOUT, check=True, timeout=180)

    execute([sys.executable, str(Path(sys.executable).with_name("airflow")),
             "db", "migrate"], "migrate.log")
    with closing(psycopg2.connect(**params)) as conn, conn.cursor() as cur:
        cur.execute("CREATE TABLE retry_demo_accepted ("
                    "source_fingerprint TEXT PRIMARY KEY, order_id TEXT NOT NULL)")
        cur.executemany("INSERT INTO retry_demo_accepted VALUES (%s,%s)", EXPECTED)
        conn.commit()
    code = """import json,sys,pendulum
from pathlib import Path
from retail_retry_lab import retail_retry_lab
dag = retail_retry_lab()
task = dag.get_task('load_demo')
assert task.retries == 1 and task.retry_delay.total_seconds() == 10
assert task.execution_timeout.total_seconds() == 60
r = dag.test(logical_date=pendulum.datetime(2026,12,3,tz='UTC'))
(ti,) = r.get_task_instances()
state = {'runId': r.run_id, 'state': str(r.state), 'taskState': str(ti.state),
         'tryNumber': ti.try_number, 'configuredRetries': task.retries}
Path(sys.argv[1]).write_text(json.dumps(state, indent=2)+'\\n')
"""
    execute([sys.executable, "-c", code, str(output / "state.json")], "count.log")
    state = json.loads((output / "state.json").read_text())
    assert state["state"] == state["taskState"] == "failed", state
    assert state["tryNumber"] == 1 and state["configuredRetries"] == 1, state
    log = (output / "count.log").read_text()
    assert "Expected 2 accepted demo rows; found 3" in log
    assert "Simulated lost acknowledgement after commit" not in log
    assert "Load completed after repeat-safe insert" not in log
    with closing(psycopg2.connect(**params)) as conn, conn.cursor() as cur:
        cur.execute("SELECT source_fingerprint,order_id FROM retry_demo_accepted "
                    "ORDER BY source_fingerprint")
        rows = cur.fetchall()
    assert rows == EXPECTED, rows
    result = {"status": "PASS", "scope": "Actual local Airflow DAG.test and "
              "PostgreSQL count-invariant failure; no scheduler/worker or "
              "timeout-expiry proof", **state, "rows": rows}
    (output / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("new_evidence_directory", type=Path)
    check(parser.parse_args().new_evidence_directory)
