# 46. Performance and cost

[Course index](../../../../README.md)

## Learning objective

Measure end-to-end runtime and establish practical resource-use bounds for the training workload.

## Materials

- [performance_notes.md](resources/01-performance_notes.md) — Record comparable retail runs, observed local resource use, and separately identified planning bounds.
- [sample_stats.py](resources/02-sample_stats.py) — Capture repeatable, timestamped Docker CPU, memory, network, and block-I/O snapshots for the running Compose project.

## Check your understanding

You have measured runtime and stated the workload's resource limits.

## Next lesson

Next, package the setup, operating instructions and known limitations.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [sample_stats.py](practice/sample_stats.py)

## Measure the connected local route without Docker assumptions

The [connected capstone](../44-end-to-end-run/practice/README.md) uses local
processes, not a Compose deployment. After setup and from its `practice/`
directory, wrap the checker in `/usr/bin/time` on Linux:

```sh
/usr/bin/time -v -o capstone-time.txt \
  .venv-airflow/bin/python check_capstone.py evidence --dbt "$PWD/.venv-dbt/bin/dbt"
```

Use a fresh empty training database and new evidence directory for a clean
repeat. Record CPU allocation, tool versions, fixture sizes, total wall time
and maximum RSS. The latter is a peak process statistic, **not** a sum of
simultaneous Airflow, dbt and separately running PostgreSQL memory. Capture
PostgreSQL separately if needed. `run_results.json` gives dbt node timings;
those do not measure ingestion or scheduler latency. Do not use Airflow's
reported elapsed time from a backdated logical date as measured wall time.
No cloud-cost or scaling estimate follows from this tiny fixture.

The supplied Compose sampler is for a separately configured Compose stack;
never run it against unrelated containers to fill this local worksheet.
