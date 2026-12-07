# Two-source ingestion: complete local guided build

Use Python 3.10+, a dedicated disposable PostgreSQL database, and a local
filesystem that supports hard links. Set `PG_DSN` in your local environment to
that database through your approved connection setup. Check the destination
before running; setup creates tables inside schema `ingestion`. Never paste a
DSN containing credentials into Git, terminal captures or review records.

From this directory in an isolated virtual environment:

```sh
python -m pip install -r requirements.txt
python ingestion/product_api.py
```

In a second terminal in this directory using the same environment:

```sh
python ingestion/ingest.py fixtures/orders.csv
python ingestion/ingest.py fixtures/orders.csv
```

If the default loopback port 8765 is busy, use `product_api.py --port` with an
unused port and set `LAB_API_PORT` to that number in the ingest terminal. Stop
the catalog process with Ctrl+C when finished. On Windows, use the corresponding
Python activation and environment syntax. The API fixture only listens on
127.0.0.1. No external catalog is needed.

| Run against an initially empty lab | File read | API read | Accepted seen | Rejected seen | Accepted inserted | Rejected inserted |
|---|---:|---:|---:|---:|---:|---:|
| First | 3 | 3 | 4 | 2 | 4 | 2 |
| Same bytes and pages, repeated | 3 | 3 | 4 | 2 | 0 | 0 |

Before running, predict both rejects. The worked answer is O-103 (quantity 0,
CSV record 4, counting the header as 1) and P-12 (price `oops`, page 2 item 2).
Compare the two reports' fingerprints, run IDs and counters. Inspect the raw
bytes in `landing/` against their hashes and use the original handout's read-only
queries to check stored records. `row:4` is a logical CSV record locator, not a
physical line number if the CSV uses multiline quoted fields. Try a **copy**
with an unexpected header: ingestion should stop without a new successful
`ingestion.runs` row; already landed bytes can remain for investigation.

Content hashes deduplicate repeat source occurrences, not business keys. Changes
to inputs yield new snapshots. Keep different validation versions separate; the
exercise is not an automatic migration between accepted and rejected tables.
File reads and pagination are bounded, and completed objects are linked into
place without replacing an existing object. This is not a distributed lock or
an atomic transaction across files, HTTP and PostgreSQL. A database commit may
precede a report failure; inspect durable run evidence before retrying.

The expected results were exercised with real local HTTP and PostgreSQL 16;
these results are not a claim that your run, dbt or Airflow has succeeded.
