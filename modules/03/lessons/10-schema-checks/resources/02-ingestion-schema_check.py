Data Engineering with Python, dbt and Airflow — Lesson 10: Schema checks
Resource: ingestion/schema_check.py
Purpose: Complete runnable checker that separates accepted records from rejects with diagnostic context.

import csv
import json
import re
from decimal import Decimal
from itertools import islice
from pathlib import Path

INPUT = Path("fixtures/orders_sample.csv")
ACCEPTED = Path("accepted/orders_sample.jsonl")
REJECTED = Path("rejects/orders_sample.jsonl")
FIELDS = ["order_id", "product_id", "quantity", "unit_price"]
MAX_ROWS = 7


def check_values(values):
    errors = []
    for field, value in zip(FIELDS, values):
        if value == "":
            errors.append({
                "field": field,
                "code": "missing_required",
                "detail": "empty value",
            })

    quantity = values[2]
    if quantity and not re.fullmatch(r"[0-9]+", quantity):
        errors.append({
            "field": "quantity",
            "code": "invalid_integer",
            "detail": repr(quantity),
        })

    price = values[3]
    if price and not re.fullmatch(r"[0-9]+[.][0-9]{2}", price):
        errors.append({
            "field": "unit_price",
            "code": "invalid_decimal",
            "detail": repr(price),
        })
    return errors


def write_record(handle, record):
    handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def main():
    with INPUT.open(encoding="utf-8", newline="") as source:
        header = next(csv.reader([source.readline()], strict=True), [])
        if header != FIELDS:
            raise ValueError("header does not match file contract")
        batch = list(islice(source, MAX_ROWS + 1))

    if len(batch) > MAX_ROWS:
        raise ValueError("batch exceeds 7 data lines")

    ACCEPTED.parent.mkdir(parents=True, exist_ok=True)
    REJECTED.parent.mkdir(parents=True, exist_ok=True)
    accepted_count = 0
    rejected_count = 0

    with ACCEPTED.open("w", encoding="utf-8") as good, REJECTED.open(
        "w", encoding="utf-8"
    ) as bad:
        for line_number, raw_line in enumerate(batch, start=2):
            raw = raw_line.rstrip("\r\n")
            try:
                values = next(csv.reader([raw_line], strict=True), [])
            except csv.Error as exc:
                values = None
                errors = [{
                    "field": "record",
                    "code": "csv_parse_error",
                    "detail": str(exc),
                }]
            else:
                if len(values) != len(FIELDS):
                    errors = [{
                        "field": "record",
                        "code": "column_count",
                        "detail": f"expected {len(FIELDS)} columns, got {len(values)}",
                    }]
                else:
                    errors = check_values(values)

            if errors:
                reject = {
                    "source": str(INPUT),
                    "line": line_number,
                    "raw": raw,
                    "parsed": values,
                    "errors": errors,
                }
                write_record(bad, reject)
                rejected_count += 1
            else:
                accepted = {
                    "source": str(INPUT),
                    "line": line_number,
                    "order_id": values[0],
                    "product_id": values[1],
                    "quantity": int(values[2]),
                    "unit_price": str(Decimal(values[3])),
                }
                write_record(good, accepted)
                accepted_count += 1

    print(f"accepted={accepted_count} rejected={rejected_count}")


if __name__ == "__main__":
    main()


Verified course plan date: 2026-11-04