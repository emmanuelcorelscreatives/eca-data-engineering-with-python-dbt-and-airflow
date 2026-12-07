import csv
import hashlib
import io
import json
import os
import sys
import tempfile
import uuid
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import psycopg

MAX_BYTES = 1_000_000
MAX_PAGES = 10
def api_url():
    port = int(os.environ.get("LAB_API_PORT", "8765"))
    if not 1 <= port <= 65535:
        raise ValueError("LAB_API_PORT out of range")
    return f"http://127.0.0.1:{port}/products"
HEADER = ["order_id", "sku", "quantity", "unit_price"]
ROOT = Path(__file__).resolve().parents[1]

DDL = """
CREATE SCHEMA IF NOT EXISTS ingestion;
CREATE TABLE IF NOT EXISTS ingestion.accepted (
    source_kind text NOT NULL, source_fingerprint text NOT NULL,
    record_locator text NOT NULL, run_id uuid NOT NULL,
    source_location text NOT NULL, payload jsonb NOT NULL,
    PRIMARY KEY (source_kind, source_fingerprint, record_locator));
CREATE TABLE IF NOT EXISTS ingestion.rejects (
    source_kind text NOT NULL, source_fingerprint text NOT NULL,
    record_locator text NOT NULL, run_id uuid NOT NULL,
    source_location text NOT NULL, reason text NOT NULL, payload jsonb NOT NULL,
    PRIMARY KEY (source_kind, source_fingerprint, record_locator));
CREATE TABLE IF NOT EXISTS ingestion.runs (
    run_id uuid PRIMARY KEY, file_fingerprint text NOT NULL,
    api_fingerprint text NOT NULL, file_records integer NOT NULL,
    api_records integer NOT NULL, accepted_seen integer NOT NULL,
    rejected_seen integer NOT NULL, accepted_inserted integer NOT NULL,
    rejected_inserted integer NOT NULL);
"""

def digest(data):
    return hashlib.sha256(data).hexdigest()

def save_immutable(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    # Publish only a complete, flushed object; never replace an existing name.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        interim = Path(output.name)
        try:
            output.write(data)
            output.flush()
            os.fsync(output.fileno())
            output.close()
            try:
                os.link(interim, path)
            except FileExistsError:
                if path.read_bytes() != data:
                    raise ValueError(f"Existing landing object differs: {path}")
        finally:
            interim.unlink(missing_ok=True)
    return str(path.relative_to(ROOT))

def capture_file(path):
    with path.open("rb") as source:
        data = source.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Order file exceeds size limit")
    fingerprint = digest(data)
    landing = save_immutable(ROOT / "landing/files" / f"{fingerprint}.csv", data)
    return data, fingerprint, landing

def capture_api():
    pages, page_hashes, visited = [], [], set()
    page = 1
    while page is not None:
        if page in visited or len(pages) >= MAX_PAGES:
            raise ValueError("Repeated page or API page limit reached")
        visited.add(page)
        url = api_url() + "?" + urlencode({"page": page})
        with urlopen(url, timeout=5) as response:
            if response.status != 200:
                raise ValueError(f"Unexpected API status: {response.status}")
            data = response.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("API page exceeds size limit")
        page_hash = digest(data)
        save_immutable(ROOT / "landing/api/pages" / f"{page_hash}.json", data)
        body = json.loads(data.decode("utf-8"))
        if not isinstance(body, dict) or not isinstance(body.get("items"), list):
            raise ValueError("Unexpected API page shape")
        if "next_page" not in body:
            raise ValueError("Missing next_page")
        following = body["next_page"]
        if following is not None and (type(following) is not int or following < 1):
            raise ValueError("Invalid next_page")
        pages.append((page, url, body["items"]))
        page_hashes.append(page_hash)
        page = following
    manifest = json.dumps({"page_hashes": page_hashes}, separators=(",", ":")).encode("utf-8")
    fingerprint = digest(manifest)
    location = save_immutable(ROOT / "landing/api/snapshots" / fingerprint / "manifest.json", manifest)
    return pages, fingerprint, location

def price_ok(value):
    if not isinstance(value, str) or len(value) > 18:
        return False
    try:
        amount = Decimal(value)
        return amount.is_finite() and 0 <= amount <= Decimal("9999999999.99") and amount == amount.quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        return False

def read_orders(data):
    reader = csv.reader(io.StringIO(data.decode("utf-8"), newline=""), strict=True)
    if next(reader, None) != HEADER:
        raise ValueError("Unexpected order header")
    records = []
    for row_number, cells in enumerate(reader, start=2):
        payload = {"header": HEADER, "cells": cells}
        reason = None
        if len(cells) != len(HEADER):
            reason = "wrong number of columns"
        else:
            order_id, sku, quantity, price = cells
            if not order_id.strip() or not sku.strip():
                reason = "missing order_id or sku"
            elif not quantity.isascii() or not quantity.isdecimal() or len(quantity) > 10 or not 1 <= int(quantity) <= 2147483647:
                reason = "quantity must be a positive 32-bit integer"
            elif not price_ok(price):
                reason = "invalid unit_price"
        records.append((f"row:{row_number}", payload, reason))
    return records

def read_products(pages):
    records = []
    for page, url, items in pages:
        for position, item in enumerate(items, start=1):
            reason = None
            if not isinstance(item, dict):
                reason = "product is not an object"
            elif not isinstance(item.get("product_id"), str) or not item["product_id"].strip():
                reason = "missing product_id"
            elif not isinstance(item.get("name"), str) or not item["name"].strip():
                reason = "missing name"
            elif not price_ok(item.get("price")):
                reason = "invalid price"
            records.append((f"page:{page}:item:{position}", url, item, reason))
    return records

def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python ingestion/ingest.py fixtures/orders.csv")
    dsn = os.environ.get("PG_DSN")
    if not dsn:
        raise SystemExit("Set PG_DSN to the existing local PostgreSQL connection string")
    source = Path(sys.argv[1]).resolve()
    file_data, file_fp, file_landing = capture_file(source)
    pages, api_fp, api_manifest = capture_api()
    orders = read_orders(file_data)
    products = read_products(pages)
    candidates = ([("file", file_fp, locator, str(source), payload, reason)
                   for locator, payload, reason in orders] +
                  [("api", api_fp, locator, url, payload, reason)
                   for locator, url, payload, reason in products])
    run_id = uuid.uuid4()
    accepted_seen = rejected_seen = accepted_inserted = rejected_inserted = 0
    with psycopg.connect(dsn) as conn:
        with conn.cursor() as cur:
            cur.execute(DDL)
            for kind, fingerprint, locator, location, payload, reason in candidates:
                if reason is None:
                    accepted_seen += 1
                    cur.execute("""INSERT INTO ingestion.accepted
                        (source_kind, source_fingerprint, record_locator, run_id, source_location, payload)
                        VALUES (%s, %s, %s, %s, %s, %s::jsonb)
                        ON CONFLICT DO NOTHING RETURNING 1""",
                        (kind, fingerprint, locator, run_id, location, json.dumps(payload)))
                    accepted_inserted += int(cur.fetchone() is not None)
                else:
                    rejected_seen += 1
                    cur.execute("""INSERT INTO ingestion.rejects
                        (source_kind, source_fingerprint, record_locator, run_id, source_location, reason, payload)
                        VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb)
                        ON CONFLICT DO NOTHING RETURNING 1""",
                        (kind, fingerprint, locator, run_id, location, reason, json.dumps(payload)))
                    rejected_inserted += int(cur.fetchone() is not None)
            cur.execute("""INSERT INTO ingestion.runs VALUES
                (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (run_id, file_fp, api_fp, len(orders), len(products), accepted_seen,
                 rejected_seen, accepted_inserted, rejected_inserted))
    report = {"run_id": str(run_id), "file_fingerprint": file_fp,
              "api_fingerprint": api_fp, "file_landing": file_landing,
              "api_manifest": api_manifest, "file_records": len(orders),
              "api_records": len(products), "accepted_seen": accepted_seen,
              "rejected_seen": rejected_seen, "accepted_inserted": accepted_inserted,
              "rejected_inserted": rejected_inserted}
    report_path = ROOT / "reports" / f"{run_id}.json"
    save_immutable(report_path, (json.dumps(report, indent=2) + "\n").encode("utf-8"))
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
