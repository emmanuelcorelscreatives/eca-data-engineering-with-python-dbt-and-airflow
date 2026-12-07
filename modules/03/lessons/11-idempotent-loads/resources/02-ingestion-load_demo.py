Data Engineering with Python, dbt and Airflow — Lesson 11: Idempotent loads
Resource: ingestion/load_demo.py
Purpose: Runnable Python demonstration of source fingerprinting, per-attempt run IDs, atomic load decisions, persistent counts, and inspectable rejects. Save beside the sample CSV and run from the repository root.

import csv
import hashlib
import io
import json
import sqlite3
import uuid
from pathlib import Path

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "retail_orders.csv"
DB = BASE / "idempotent_demo.sqlite3"
SOURCE_NAME = "retail/orders"


def prepare_batch(source_bytes):
    accepted = []
    rejected = []
    text = source_bytes.decode("utf-8")
    reader = csv.DictReader(io.StringIO(text, newline=""))

    for source_row, row in enumerate(reader, start=2):
        if (row.get("order_id") and row.get("store_id")
                and (row.get("total_cents") or "").isdigit()):
            accepted.append((source_row, row["order_id"],
                             row["store_id"], int(row["total_cents"])))
        else:
            rejected.append((source_row, json.dumps(row, sort_keys=True),
                             "missing or malformed required field"))
    return accepted, rejected


def main():
    source_bytes = SOURCE.read_bytes()
    fingerprint = hashlib.sha256(source_bytes).hexdigest()
    run_id = str(uuid.uuid4())
    accepted, rejected = prepare_batch(source_bytes)

    con = sqlite3.connect(DB)
    try:
        con.executescript("""
            CREATE TABLE IF NOT EXISTS source_loads (
                source_name TEXT NOT NULL,
                fingerprint TEXT NOT NULL,
                first_run_id TEXT NOT NULL,
                PRIMARY KEY (source_name, fingerprint)
            );
            CREATE TABLE IF NOT EXISTS run_attempts (
                run_id TEXT PRIMARY KEY,
                source_name TEXT NOT NULL,
                fingerprint TEXT NOT NULL,
                outcome TEXT NOT NULL CHECK (outcome IN ('loaded', 'skipped'))
            );
            CREATE TABLE IF NOT EXISTS accepted_orders (
                run_id TEXT NOT NULL,
                source_name TEXT NOT NULL,
                fingerprint TEXT NOT NULL,
                source_row INTEGER NOT NULL,
                order_id TEXT NOT NULL,
                store_id TEXT NOT NULL,
                total_cents INTEGER NOT NULL,
                PRIMARY KEY (source_name, fingerprint, source_row)
            );
            CREATE TABLE IF NOT EXISTS rejected_orders (
                run_id TEXT NOT NULL,
                source_name TEXT NOT NULL,
                fingerprint TEXT NOT NULL,
                source_row INTEGER NOT NULL,
                raw_record TEXT NOT NULL,
                reason TEXT NOT NULL,
                PRIMARY KEY (source_name, fingerprint, source_row)
            );
        """)

        try:
            con.execute("BEGIN IMMEDIATE")
            existing = con.execute(
                "SELECT first_run_id FROM source_loads "
                "WHERE source_name = ? AND fingerprint = ?",
                (SOURCE_NAME, fingerprint),
            ).fetchone()

            if existing:
                outcome = "skipped"
                first_run_id = existing[0]
                added_this_attempt = 0
            else:
                outcome = "loaded"
                first_run_id = run_id
                added_this_attempt = len(accepted)
                con.execute(
                    "INSERT INTO source_loads VALUES (?, ?, ?)",
                    (SOURCE_NAME, fingerprint, first_run_id),
                )
                con.executemany(
                    "INSERT INTO accepted_orders VALUES (?, ?, ?, ?, ?, ?, ?)",
                    [(run_id, SOURCE_NAME, fingerprint, *row)
                     for row in accepted],
                )
                con.executemany(
                    "INSERT INTO rejected_orders VALUES (?, ?, ?, ?, ?, ?)",
                    [(run_id, SOURCE_NAME, fingerprint, *row)
                     for row in rejected],
                )

            con.execute(
                "INSERT INTO run_attempts VALUES (?, ?, ?, ?)",
                (run_id, SOURCE_NAME, fingerprint, outcome),
            )
            con.commit()
        except Exception:
            con.rollback()
            raise

        accepted_for_drop = con.execute(
            "SELECT COUNT(*) FROM accepted_orders "
            "WHERE source_name = ? AND fingerprint = ?",
            (SOURCE_NAME, fingerprint),
        ).fetchone()[0]
        rejects_for_drop = con.execute(
            "SELECT COUNT(*) FROM rejected_orders "
            "WHERE source_name = ? AND fingerprint = ?",
            (SOURCE_NAME, fingerprint),
        ).fetchone()[0]
        accepted_total = con.execute(
            "SELECT COUNT(*) FROM accepted_orders"
        ).fetchone()[0]
        reject_example = con.execute(
            "SELECT source_row, raw_record, reason FROM rejected_orders "
            "WHERE source_name = ? AND fingerprint = ? "
            "ORDER BY source_row LIMIT 1",
            (SOURCE_NAME, fingerprint),
        ).fetchone()

        print("run_id=", run_id)
        print("source_sha256=", fingerprint)
        print("first_run_id=", first_run_id)
        print("outcome=", outcome)
        print("added_this_attempt=", added_this_attempt)
        print("accepted_for_drop=", accepted_for_drop)
        print("rejects_for_drop=", rejects_for_drop)
        print("accepted_total=", accepted_total)
        print("reject_example=", reject_example)
    finally:
        con.close()


if __name__ == "__main__":
    main()


Verified course plan date: 2026-11-04