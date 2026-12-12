# Lesson 6: assembled platform skeleton

The seven files here are extracted from the original skeleton handout. The
`.gitignore` contains its two supplied entries; the sample and configuration
match its seven-column order-line contract. Use a new scratch copy, not the
course repo, an existing deployment, or lesson 4's differently configured
warehouse. This route is **statically checked only**; Compose startup, image
availability and connectivity have not been observed for this assembled copy.

## Future learner setup in an isolated Docker environment

Use your own disposable Compose environment with a recent Compose CLI and
Python 3. Before starting, confirm the configured bind ports (5432 and 8080 on
loopback) are unused there. If either is in use, stop and use a different
isolated lab rather than restarting or reconfiguring an existing service.
Create `orchestration/dags` in your scratch copy if absent. Read the original
[setup commands](../resources/02-Setup-commands.txt) for platform-specific syntax.
For a POSIX shell in the scratch directory:

```sh
mkdir -p orchestration/dags
cp .env.example .env
# Edit only the scratch .env; use your own private password, never commit it.
docker compose config --quiet
docker compose up -d --wait --wait-timeout 180
python3 scripts/check_setup.py
```

The checker tests four expected conditions: exact configured sample path, exact
CSV header order, running `airflow` and `db` services, and the inside-container
identity `retail|retail`. Preserve `reports/setup-check.txt`. A success checks
connectivity by that route only; it does not validate the sample's row values,
prove the planned API is running, or verify Airflow tasks or scheduler behavior.
A failure is useful evidence: retain the first failed comparison and diagnose
its specific boundary, rather than changing multiple settings or clearing data.

## Worked expected result and next exercise

The source file is `data/incoming/orders_2026-11-03.csv`; inspect its header
against `config/platform.json`. Do not substitute the same-named lesson 8 CSV:
its field contract differs. If the learner actually observes all four PASS
comparisons, preserve that report and use the
[lesson 7 changed-drop exercise](../../07-challenge-and-review-platform-contract-and-setup/practice/README.md)
against the same scratch skeleton. Its correction changes only `RETAIL_DROP_DIR`;
the checker queries this skeleton's `db`, not lesson 4's `warehouse`. Keep the
lesson 6 sample/identity record, the changed drop and both lesson 7 results.
Stop only your own scratch project when finished; retain its evidence and do
not remove shared services or volumes. No image/tool versions were changed here.
