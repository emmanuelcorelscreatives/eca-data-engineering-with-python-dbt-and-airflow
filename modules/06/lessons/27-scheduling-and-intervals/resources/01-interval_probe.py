Data Engineering with Python, dbt and Airflow — Lesson 27: Scheduling and intervals
Resource: interval_probe.py
Purpose: Run a deterministic, file-free check of the daily interval and filename choice.

from datetime import datetime, timedelta, timezone

start = datetime(2026, 10, 20, 0, 0, tzinfo=timezone.utc)
end = start + timedelta(days=1)
expected_arrival = datetime(2026, 10, 21, 0, 45, tzinfo=timezone.utc)
task_started = datetime(2026, 10, 21, 3, 10, tzinfo=timezone.utc)
source_path = f"/landing/orders_{start:%Y-%m-%d}.csv"

following_start = end
following_end = following_start + timedelta(days=1)
following_task_started = datetime(2026, 10, 22, 4, 20, tzinfo=timezone.utc)
following_path = f"/landing/orders_{following_start:%Y-%m-%d}.csv"

assert source_path == "/landing/orders_2026-10-20.csv"
assert end == following_start
assert following_path == "/landing/orders_2026-10-21.csv"

print(f"interval start: {start.isoformat()}")
print(f"interval end: {end.isoformat()}")
print(f"expected arrival: {expected_arrival.isoformat()}")
print(f"hypothetical task start: {task_started.isoformat()}")
print(f"selected path: {source_path}")
print(f"following interval start: {following_start.isoformat()}")
print(f"following interval end: {following_end.isoformat()}")
print(f"following hypothetical task start: {following_task_started.isoformat()}")
print(f"following selected path: {following_path}")


Verified course plan date: 2026-11-04