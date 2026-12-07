"""Run three real Airflow Dag.test cases in a fresh, disposable SQLite home."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent


def run(output):
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    home = output / 'airflow-home'
    artifacts = output / 'artifacts'
    artifacts.mkdir()
    # Do not inherit another Airflow installation's DB, executor or credentials.
    env = {key: value for key, value in os.environ.items() if not key.startswith('AIRFLOW')}
    env.update({
        'AIRFLOW_HOME': str(home),
        'AIRFLOW__CORE__DAGS_FOLDER': str(ROOT),
        'AIRFLOW__CORE__LOAD_EXAMPLES': 'False',
        'AIRFLOW__CORE__EXECUTOR': 'SequentialExecutor',
        'AIRFLOW__CORE__ENABLE_XCOM_PICKLING': 'False',
        'AIRFLOW__DATABASE__SQL_ALCHEMY_CONN': f'sqlite:///{home / "airflow.db"}',
        'AIRFLOW__CORE__DAGS_ARE_PAUSED_AT_CREATION': 'True',
        'RETAIL_REVIEW_DIR': str(artifacts),
    })
    cli = Path(sys.executable).with_name('airflow')
    with (output / 'db-migrate.log').open('x') as log:
        subprocess.run([str(cli), 'db', 'migrate'], env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
    results = []
    marker = artifacts / 'published.flag'
    for name, module, date, ingest, publish in (
        ('unsafe', 'retail_publish_gate_review', '2026-10-20', 'failed', 'success'),
        ('blocked', 'retail_publish_gate_repaired', '2026-10-21', 'failed', 'upstream_failed'),
        ('recovered', 'retail_publish_gate_repaired', '2026-10-22', 'success', 'success'),
    ):
        before = marker.read_bytes() if marker.exists() else None
        if name == 'recovered':
            (artifacts / 'review_input.csv').write_text('order_id\n1001\n', encoding='utf-8')
        state_file = output / f'{name}.json'
        command = (
            'import importlib, json, sys, pendulum; from pathlib import Path; '
            'm=importlib.import_module(sys.argv[1]); '
            'd=m.review_dag; '
            'r=d.test(logical_date=pendulum.parse(sys.argv[2])); '
            'Path(sys.argv[3]).write_text(json.dumps({"runId":r.run_id,"runState":str(r.state),'
            '"tasks":{x.task_id:str(x.state) for x in r.get_task_instances()}}))'
        )
        with (output / f'{name}.log').open('x') as log:
            subprocess.run([sys.executable, '-c', command, module, date, str(state_file)],
                           cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
        state = json.loads(state_file.read_text())
        assert state['tasks']['ingest'] == ingest, state
        assert state['tasks']['publish'] == publish, state
        expected_middle = 'success' if name == 'recovered' else 'upstream_failed'
        assert state['tasks']['transform'] == state['tasks']['quality'] == expected_middle, state
        assert state['runState'] == ('failed' if name == 'blocked' else 'success'), state
        if name == 'blocked':
            assert before is not None and marker.read_bytes() == before
        else:
            assert marker.read_text(encoding='utf-8').strip() == state['runId']
        results.append({'case': name, **state, 'markerUnchanged': name == 'blocked'})
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('new_output_directory', type=Path)
    print(json.dumps(run(parser.parse_args().new_output_directory), indent=2))
