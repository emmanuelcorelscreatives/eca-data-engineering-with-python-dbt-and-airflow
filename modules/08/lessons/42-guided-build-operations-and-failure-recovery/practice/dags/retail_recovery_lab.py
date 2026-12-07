import csv
import hashlib
import io
from contextlib import closing
from decimal import Decimal
from pathlib import Path

import pendulum
from airflow.sdk import dag, task
from airflow.providers.postgres.hooks.postgres import PostgresHook

CONN_ID = 'retail_warehouse'
DROP = Path(__file__).with_name('retail_recovery.csv')
MARKER = Path(__file__).with_name('retail_recovery.fail')


EXPECTED = [('1001', Decimal('12.50')), ('1002', Decimal('7.25')), ('1003', Decimal('20.00'))]


def read_fixture():
    # The same captured bytes determine provenance and parsed rows.
    raw = DROP.read_bytes()
    reader = csv.reader(io.StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
    if next(reader, None) != ['order_id', 'total']:
        raise ValueError('Expected order_id,total header')
    rows = list(reader)
    if rows != [[key, format(total, '.2f')] for key, total in EXPECTED]:
        raise ValueError('Recovery lab requires the exact three-order fixture in order')
    return hashlib.sha256(raw).hexdigest(), EXPECTED


def warehouse():
    return PostgresHook(postgres_conn_id=CONN_ID).get_conn()


@dag(
    dag_id='retail_recovery_lab',
    schedule=None,
    start_date=pendulum.datetime(2025, 1, 1, tz='UTC'),
    catchup=False,
    max_active_runs=1,
    tags=['retail', 'recovery'],
)
def retail_recovery_lab():
    @task(retries=0)
    def extract_retail():
        source_sha256, rows = read_fixture()
        print(f'source_sha256={source_sha256}', flush=True)
        with closing(warehouse()) as conn:
            with conn.cursor() as cur:
                cur.execute('CREATE SCHEMA IF NOT EXISTS recovery_lab')
                cur.execute('''
                    CREATE TABLE IF NOT EXISTS recovery_lab.accepted_orders (
                        source_sha256 text NOT NULL,
                        order_id text NOT NULL,
                        total numeric(12, 2) NOT NULL,
                        PRIMARY KEY (source_sha256, order_id)
                    )
                ''')
            conn.commit()
            for position, (order_id, total) in enumerate(rows, start=1):
                if position == 2 and MARKER.exists():
                    raise RuntimeError('Injected extraction failure before order 1002')
                with conn.cursor() as cur:
                    cur.execute('''
                        INSERT INTO recovery_lab.accepted_orders
                            (source_sha256, order_id, total)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (source_sha256, order_id) DO NOTHING
                        RETURNING order_id
                    ''', (source_sha256, order_id, total))
                    inserted = cur.fetchone() is not None
                conn.commit()
                state = 'inserted' if inserted else 'existing'
                print(f'order_id={order_id} {state}', flush=True)
        return source_sha256

    @task
    def check_retail(source_sha256: str):
        with closing(warehouse()) as conn:
            with conn.cursor() as cur:
                cur.execute('''
                    SELECT count(*), coalesce(sum(total), 0)
                    FROM recovery_lab.accepted_orders
                    WHERE source_sha256 = %s
                ''', (source_sha256,))
                count, total = cur.fetchone()
                cur.execute('''
                    SELECT order_id, total FROM recovery_lab.accepted_orders
                    WHERE source_sha256 = %s ORDER BY order_id
                ''', (source_sha256,))
                rows = cur.fetchall()
        print(
            f'source_sha256={source_sha256} '
            f'accepted_count={count} accepted_total={total} rows={rows}',
            flush=True,
        )
        if count != 3 or total != Decimal('39.75') or rows != EXPECTED:
            raise ValueError('Accepted orders do not match the fixture')
        return source_sha256

    @task
    def publish_retail(source_sha256: str):
        with closing(warehouse()) as conn:
            with conn.cursor() as cur:
                cur.execute('''
                    CREATE TABLE IF NOT EXISTS recovery_lab.reporting (
                        source_sha256 text PRIMARY KEY,
                        order_count bigint NOT NULL,
                        order_total numeric(12, 2) NOT NULL
                    )
                ''')
                cur.execute('''
                    INSERT INTO recovery_lab.reporting
                        (source_sha256, order_count, order_total)
                    SELECT source_sha256, count(*), sum(total)
                    FROM recovery_lab.accepted_orders
                    WHERE source_sha256 = %s
                    GROUP BY source_sha256
                    ON CONFLICT (source_sha256) DO UPDATE
                    SET order_count = EXCLUDED.order_count,
                        order_total = EXCLUDED.order_total
                    RETURNING order_count, order_total
                ''', (source_sha256,))
                result = cur.fetchone()
            conn.commit()
        print(
            f'source_sha256={source_sha256} '
            f'published_count={result[0]} published_total={result[1]}',
            flush=True,
        )

    publish_retail(check_retail(extract_retail()))


retail_recovery_lab()
