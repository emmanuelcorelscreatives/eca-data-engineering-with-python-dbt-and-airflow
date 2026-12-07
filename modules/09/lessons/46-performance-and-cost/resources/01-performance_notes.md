Data Engineering with Python, dbt and Airflow — Lesson 46: Performance and cost
Resource: performance_notes.md
Purpose: Record comparable retail runs, observed local resource use, and separately identified planning bounds.

# Retail performance record

## Tested workload
- Retail file and source-drop identifier:
- File size:
- Controlled API batch and page limit:
- Pipeline code version:
- Safe repeat-run procedure used:
- Maximum concurrent retail runs:
- Docker CPU allocation or host CPU capacity:
- Docker memory allocation or host memory capacity:
- Other significant work running on this machine:

## Run measurements
| Run | Airflow run ID | Input identifier | Final state | Run duration | Extract task duration | Load task duration | dbt task duration | Quality task duration | Publication task duration | Retries or waiting noted | Sampler CSV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | | | | | | | | | | | |
| 2 | | | | | | | | | | | |
| 3 | | | | | | | | | | | |

Use the actual task names and add or remove task columns to match the Dag. Record accepted and rejected counts for each run alongside the input identifier if they are needed to confirm comparable work.

## Observed resource use
- Highest sampled memory for each container, with container name and CSV filename:
- Highest simultaneous sum of container memory, with sample number and CSV filename:
- CPU pattern during the longest task, with supporting sample times:
- Docker volume usage before the run series:
- Docker volume usage after the run series:
- Other Docker activity between storage readings:
- Free space on the Docker host or virtual machine:
- Stage that repeatedly took the most time:

## Planning bounds for this tested workload
- Largest tested file drop and controlled API batch:
- Permitted concurrent runs:
- Tested CPU and memory allocation:
- Slowest successful observed duration:
- Runtime threshold: slowest successful duration × 1.5, rounded up to a whole minute:
- Highest simultaneous sampled container memory:
- Memory planning threshold: that sampled total × 1.25, rounded up to a convenient whole MiB value:
- Storage allowance and reason it leaves room for retained copies, logs, and another safe run:
- Action if an input, duration, memory reading, or storage use exceeds this envelope:

Observed values are measurements of the stated local workload. Planning thresholds include deliberate headroom; they are not enforced limits or hosted cost figures.

Verified course plan date: 2026-11-04