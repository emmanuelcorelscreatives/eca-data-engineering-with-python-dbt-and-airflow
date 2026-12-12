# 22. Data tests

[Course index](../../../../README.md)

## Learning objective

Implement dbt checks for uniqueness, relationships and retail business conditions.

## Materials

- [Lesson 22 data-test files](resources/01-Lesson-22-data-test-files.txt) — Provides the complete dbt generic and singular test definitions used in the demonstration, plus the controlled clean and failing seed records.
- [Lesson 22 command sequence](resources/02-Lesson-22-command-sequence.txt) — Provides the exact commands for validating the project, producing controlled failures, diagnosing them, and returning to a clean test run.
- [Data-test implementation checklist](resources/03-Data-test-implementation-checklist.txt) — Helps apply the lesson’s testing pattern to another dbt model without confusing structural and business assertions.

## Self-contained local practice

Use the [complete lesson 22 lab](practice/README.md) for the exact saved seeds
and assertions, missing thin models, isolated profile, seed-before-model commands,
worked diagnosis and expected results. Original handouts remain unchanged
teaching references; use the local route instead of assuming their model
prerequisites already exist in another lesson.

## Check your understanding

The model can expose a duplicate, a missing relationship and an invalid business value.

## Next lesson

Next, document what the tables mean and who owns them.
