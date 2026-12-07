# 28. Connections and secrets

[Course index](../../../../README.md)

## Learning objective

Configure task access without embedding credentials in code literals.

## Materials

- [Retail warehouse access check](resources/01-Retail-warehouse-access-check.txt) — A manually triggered Airflow task that checks access to an existing warehouse table without placing credentials in source code.
- [Private access review](resources/02-Private-access-review.txt) — A short review to complete before sharing the task file.
- [Official technical references](resources/03-Official-technical-references.txt) — Reference points for the demonstrated connection lookup, task interface, and PostgreSQL privilege checks.

## Check your understanding

Tasks can access their dependencies without publishing credentials.

## Next lesson

Next, set bounded behavior for tasks that can safely retry.
