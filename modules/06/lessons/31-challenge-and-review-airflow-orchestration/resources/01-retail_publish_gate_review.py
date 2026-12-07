Data Engineering with Python, dbt and Airflow — Lesson 31: Challenge and review: Airflow orchestration
Resource: retail_publish_gate_review.py
Purpose: Complete isolated review Dag. Its first version intentionally contains an unsafe publication trigger rule; change only that rule when directed in the lesson.

from datetime import datetime, timezone
from pathlib import Path

from airflow.sdk import dag, get_current_context, task

ARTIFACTS = Path('/opt/airflow/dags/review_artifacts')
INPUT = ARTIFACTS / 'review_input.csv'
PUBLISHED = ARTIFACTS / 'published.flag'


@dag(
    dag_id='retail_publish_gate_review',
    schedule=None,
    start_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
    catchup=False,
    max_active_runs=1,
)
def retail_publish_gate_review():
    @task(task_id='ingest', retries=0)
    def ingest():
        if not INPUT.is_file():
            raise FileNotFoundError(str(INPUT))
        return INPUT.read_text(encoding='utf-8')

    @task(task_id='transform')
    def transform(raw):
        return raw.strip()

    @task(task_id='quality')
    def quality(value):
        if value != 'order_id\n1001':
            raise ValueError('Unexpected review input')
        return value

    @task(task_id='publish', trigger_rule='all_done')
    def publish():
        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        PUBLISHED.write_text(
            get_current_context()['run_id'] + '\n', encoding='utf-8'
        )

    transformed = transform(ingest())
    checked = quality(transformed)
    checked >> publish()


retail_publish_gate_review()


Verified course plan date: 2026-11-04