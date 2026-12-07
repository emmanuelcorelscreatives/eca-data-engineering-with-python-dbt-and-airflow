Data Engineering with Python, dbt and Airflow — Lesson 27: Scheduling and intervals
Resource: dags/retail_interval_demo.py
Purpose: Show the corresponding Airflow 3 scheduled-run interval selection without reading or loading a source.

import pendulum
from airflow.sdk import dag, get_current_context, task
from airflow.timetables.interval import CronDataIntervalTimetable


@dag(
    dag_id="retail_interval_demo",
    start_date=pendulum.datetime(2026, 10, 19, tz="UTC"),
    schedule=CronDataIntervalTimetable("0 0 * * *", timezone="UTC"),
    catchup=False,
)
def retail_interval_demo():
    @task
    def select_drop():
        context = get_current_context()
        start = context["data_interval_start"]
        end = context["data_interval_end"]
        source_path = f"/landing/orders_{start.format('YYYY-MM-DD')}.csv"

        print(f"interval start: {start}")
        print(f"interval end: {end}")
        print(f"selected path: {source_path}")
        print(f"actual task start: {context['ti'].start_date}")

    select_drop()


retail_interval_demo()


Verified course plan date: 2026-11-04