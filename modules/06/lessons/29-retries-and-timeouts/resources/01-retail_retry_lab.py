Data Engineering with Python, dbt and Airflow — Lesson 29: Retries and timeouts
Resource: retail_retry_lab.py
Purpose: Complete, manually triggered Airflow example for testing one safe warehouse-load retry against an existing PostgreSQL connection.

from datetime import datetime, timedelta, timezone

from airflow.sdk import dag, get_current_context, task
from airflow.sdk.exceptions import AirflowFailException
from airflow.providers.postgres.hooks.postgres import PostgresHook

# Use the ID of the PostgreSQL connection already configured in Airflow.
CONN_ID = "retail_warehouse"


@dag(
    dag_id="retail_retry_lab",
    start_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
    schedule=None,
    catchup=False,
    tags=["retail"],
)
def retail_retry_lab():
    @task(
        task_id="load_demo",
        retries=1,
        retry_delay=timedelta(seconds=10),
        execution_timeout=timedelta(seconds=60),
    )
    def load_demo():
        hook = PostgresHook(postgres_conn_id=CONN_ID)

        hook.run(
            """
            CREATE TABLE IF NOT EXISTS retry_demo_accepted (
                source_fingerprint TEXT PRIMARY KEY,
                order_id TEXT NOT NULL
            )
            """
        )

        # The database call completes before the simulated failure below.
        hook.run(
            """
            INSERT INTO retry_demo_accepted (source_fingerprint, order_id)
            VALUES (%s, %s), (%s, %s)
            ON CONFLICT (source_fingerprint) DO NOTHING
            """,
            parameters=(
                "retail-orders-demo-001:order-101", "order-101",
                "retail-orders-demo-001:order-102", "order-102",
            ),
        )

        count = hook.get_first(
            """
            SELECT COUNT(*)
            FROM retry_demo_accepted
            WHERE source_fingerprint LIKE %s
            """,
            parameters=("retail-orders-demo-001:%",),
        )[0]
        print(f"Accepted rows for demo drop: {count}")

        if count != 2:
            raise AirflowFailException(
                f"Expected 2 accepted demo rows; found {count}"
            )

        if get_current_context()["ti"].try_number == 1:
            raise ConnectionError("Simulated lost acknowledgement after commit")

        print("Load completed after repeat-safe insert")

    load_demo()


retail_retry_lab()


Verified course plan date: 2026-11-04