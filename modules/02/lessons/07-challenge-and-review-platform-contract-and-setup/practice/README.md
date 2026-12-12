# Lesson7: bounded changed-drop review on the lesson6 skeleton

This route fixes an unintended service-name mismatch: lesson6's supplied Compose
service is `db`, with database/role `retail`. The original lesson7 handout calls
it `warehouse`. Use `verify_setup.py` here, which changes only that service argv
token to `db`; all original handouts remain preserved. This does not reconcile
lesson4's different `warehouse`/`retail_local` deployment or prove Docker startup.
Do not rename/restart an existing service to make a worksheet pass.

## Setup / exact input

Use your OWN disposable, already configured [lesson 6 scratch skeleton](../../06-guided-build-platform-contract-and-setup/practice/README.md). Do not run
against Studio, shared Compose services or a production warehouse. Python3 and
Docker Compose are needed only for a future actual setup exercise. This route
has static source/input checks, **no Docker/runtime proof**.

From that scratch root, copy this directory's `verify_setup.py`, `contracts/`
and `data/` into it, preserving paths. Copy individual files without overwriting
unrelated existing files. The exact approved input is
`data/drops/retail/orders_2026-10-31.csv`; keep its two rows unchanged.
Its required identity query is `retail|retail|1` through Compose service `db`.
Never run the repository-layout creation commands over an existing submission.

The existing `.env` may include private warehouse credentials. Do not replace
it or print it. In a private editor add/replace only `RETAIL_DROP_DIR` with the
stale line from `stale-drop-setting.txt`. Keep credentials unchanged, and do
not put passwords or full `.env` copies in the evidence directory.

## Exercise and solution

Run each command separately from the scratch skeleton root:

```sh
mkdir verification
python3 verify_setup.py > verification/setup_review_before.txt 2>&1
printf 'before exit: %s\n' "$?"
```

Expected before state: `configured_drop=data/incoming/retail/orders_2026-10-31.csv`,
`drop_present=False`, nonzero exit. It stops before the warehouse query. Consult
the supplied contract; do not move the input to satisfy the stale setting.
The worked correction is ONLY:

```text
RETAIL_DROP_DIR=data/drops/retail
```

Rerun the SAME checker and retain a separate after capture:

```sh
python3 verify_setup.py > verification/setup_review_after.txt 2>&1
printf 'after exit: %s\n' "$?"
```

Expected after state, if the existing lesson6 environment actually works:
`drop_present=True`, `warehouse_result=retail|retail|1`,
`setup_verified=true`, exit0. If Docker/connection/identity fails, STOP and retain
that error; the corrected directory is not permission to repair services, clear
volumes or change users. Use the original review record to separate the path
correction from any unrelated setup failure. Observations remain NOT RUN until
this exact route is exercised in an authorized disposable deployment.
