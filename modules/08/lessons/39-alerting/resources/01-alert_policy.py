Data Engineering with Python, dbt and Airflow — Lesson 39: Alerting
Resource: alert_policy.py
Purpose: Run a labeled, deterministic simulation of retail failed-run and delayed-source notification conditions.

from datetime import datetime

PIPELINE = "retail_daily"
SOURCE = "orders_csv"
RUN_ID = "scheduled__2026-10-19T00:00:00+00:00"
INTERVAL_START = "2026-10-19T00:00:00+00:00"
INTERVAL_END = "2026-10-20T00:00:00+00:00"
EXPECTED_AT = "2026-10-20T01:30:00+00:00"
DEADLINE_AT = "2026-10-20T02:00:00+00:00"
DESTINATION = "retail-oncall"

# Independent, simulated snapshots; the final one repeats a failed signal.
OBSERVATIONS = [
    {
        "name": "on-time arrival",
        "observed_at": "2026-10-20T01:40:00+00:00",
        "state": "success",
        "arrived_at": "2026-10-20T01:35:00+00:00",
        "failed_task": None,
    },
    {
        "name": "not due",
        "observed_at": "2026-10-20T01:50:00+00:00",
        "state": "running",
        "arrived_at": None,
        "failed_task": None,
    },
    {
        "name": "late source",
        "observed_at": "2026-10-20T02:15:00+00:00",
        "state": "running",
        "arrived_at": None,
        "failed_task": None,
    },
    {
        "name": "failed run",
        "observed_at": "2026-10-20T03:10:00+00:00",
        "state": "failed",
        "arrived_at": "2026-10-20T01:35:00+00:00",
        "failed_task": "extract_orders",
    },
    {
        "name": "repeat failed signal",
        "observed_at": "2026-10-20T03:12:00+00:00",
        "state": "failed",
        "arrived_at": "2026-10-20T01:35:00+00:00",
        "failed_task": "extract_orders",
    },
]


def instant(value):
    return datetime.fromisoformat(value)


def decide(observation):
    if observation["state"] == "failed" and observation["failed_task"]:
        task = observation["failed_task"]
        return (
            "FAILED_RUN",
            task,
            f"Final failed task: {task}",
            f"Open Airflow logs for task {task} in this run; inspect the first relevant error.",
        )

    arrived = observation["arrived_at"]
    if arrived is None and instant(observation["observed_at"]) > instant(DEADLINE_AT):
        return (
            "LATE_SOURCE",
            SOURCE,
            f"No {SOURCE} arrival recorded for this interval by the alert deadline",
            f"Check landing inventory for {SOURCE} for this interval.",
        )

    return None


def print_notification(observation, decision):
    kind, boundary_key, boundary, next_check = decision
    print("SIMULATED NOTIFICATION; NOT DELIVERED")
    print(f"Kind: {kind} | Destination: {DESTINATION}")
    print(f"Pipeline: {PIPELINE} | Run: {RUN_ID}")
    print(f"Interval: {INTERVAL_START} to {INTERVAL_END}")
    print(f"Observed: {observation['observed_at']}")
    if kind == "LATE_SOURCE":
        print(f"Expected: {EXPECTED_AT} | Alert deadline: {DEADLINE_AT}")
    print(f"Boundary: {boundary}")
    print(f"Next check: {next_check}")
    print()


def main():
    seen = set()  # Simulation-only suppression within this execution.
    for observation in OBSERVATIONS:
        decision = decide(observation)
        if decision is None:
            print(f"SIMULATION: NO ALERT | {observation['name']}")
            continue

        kind, boundary_key, _, _ = decision
        identity = (PIPELINE, RUN_ID, kind, boundary_key)
        if identity in seen:
            print(f"SIMULATION: SUPPRESSED REPEAT | {observation['name']} | {identity}")
            continue

        seen.add(identity)
        print_notification(observation, decision)


if __name__ == "__main__":
    main()

# From the directory containing this file, run: python alert_policy.py
# On an installation that names the interpreter python3: python3 alert_policy.py

Verified course plan date: 2026-11-04