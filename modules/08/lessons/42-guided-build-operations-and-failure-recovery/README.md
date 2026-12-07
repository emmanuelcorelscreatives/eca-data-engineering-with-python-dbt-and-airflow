# 42. Guided build: Operations and failure recovery

[Course index](../../../../README.md)

## Learning objective

Recover a deliberately failed extraction without duplicating accepted rows.

## Materials

- [Retail recovery fixture](resources/01-Retail-recovery-fixture.txt) — An unchanged, three-order source drop for the controlled failure and replay.
- [Isolated Airflow recovery DAG](resources/02-Isolated-Airflow-recovery-DAG.txt) — A runnable Airflow 3 DAG that commits one accepted order, fails before the second when a marker exists, and gates reporting on a successful check.
- [Recovery snapshot query](resources/03-Recovery-snapshot-query.txt) — Compare persisted accepted orders, duplicate keys, and published output at each recovery boundary.
- [Recovery commands and runbook](resources/04-Recovery-commands-and-runbook.txt) — Carry out the controlled interruption, narrowly scoped Airflow clear, and three saved database checks.

## Check your understanding

The pipeline recovers from extraction failure without duplicating accepted data.

## Next lesson

Next, see whether the runbook lets you repeat that recovery reliably.

## Runnable practice

Use the [complete isolated lab](practice/README.md) for the pinned toolchain,
executable DAG and SQL, same-run recovery instructions, and expected evidence.
The wrapped downloads above are a reading reference, not files to execute
without removing their wrapper.
