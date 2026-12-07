Data Engineering with Python, dbt and Airflow — Lesson 8: File and API extraction
Resource: ingestion/extract_sources.py
Purpose: Complete runnable extraction script for a bounded CSV read and a controlled paginated product API request.

import csv
import json
from itertools import islice
from pathlib import Path
from typing import Any

import requests


FILE_PATH = Path("data/incoming/orders_2026-11-03.csv")
FILE_ENCODING = "utf-8"
FILE_BATCH_SIZE = 3

API_URL = "https://dummyjson.com/products"
API_ENCODING = "utf-8"
API_PAGE_SIZE = 3
API_MAX_PAGES = 2
API_TIMEOUT = (5, 15)


def read_file_batch(
    path: Path,
    encoding: str,
    batch_size: int,
) -> list[dict[str, str]]:
    if batch_size < 1:
        raise ValueError("batch_size must be at least 1")

    with path.open(mode="r", encoding=encoding, newline="") as source_file:
        reader = csv.DictReader(source_file)
        rows = list(islice(reader, batch_size))

    print(
        f"FILE path={path} encoding={encoding} "
        f"rows_at_most={batch_size} rows_received={len(rows)}"
    )
    print(json.dumps(rows, ensure_ascii=False, indent=2))
    return rows


def read_api_batches(
    url: str,
    encoding: str,
    page_size: int,
    max_pages: int,
    timeout: tuple[int, int],
) -> list[dict[str, Any]]:
    if page_size < 1:
        raise ValueError("page_size must be at least 1")
    if max_pages < 1:
        raise ValueError("max_pages must be at least 1")

    rows: list[dict[str, Any]] = []
    skip = 0

    for page_number in range(1, max_pages + 1):
        params = {
            "limit": page_size,
            "skip": skip,
            "select": "id,title,price,category",
            "sortBy": "id",
            "order": "asc",
        }

        response = requests.get(url, params=params, timeout=timeout)
        response.encoding = encoding
        response.raise_for_status()
        payload = response.json()

        page_rows = payload["products"]
        response_skip = int(payload.get("skip", skip))
        response_limit = int(payload.get("limit", page_size))
        total = int(payload["total"])

        print(f"API request={response.url} encoding={response.encoding}")
        print(
            f"API page={page_number} requested={page_size} "
            f"received={len(page_rows)} skip={response_skip} "
            f"response_limit={response_limit} total={total}"
        )
        print(json.dumps(page_rows, ensure_ascii=False, indent=2))

        rows.extend(page_rows)
        next_skip = response_skip + len(page_rows)

        if (
            not page_rows
            or len(page_rows) < page_size
            or next_skip >= total
        ):
            break

        skip = next_skip

    print(
        f"API summary page_size={page_size} max_pages={max_pages} "
        f"rows_at_most={page_size * max_pages} "
        f"rows_received={len(rows)}"
    )
    return rows


if __name__ == "__main__":
    read_file_batch(
        path=FILE_PATH,
        encoding=FILE_ENCODING,
        batch_size=FILE_BATCH_SIZE,
    )

    read_api_batches(
        url=API_URL,
        encoding=API_ENCODING,
        page_size=API_PAGE_SIZE,
        max_pages=API_MAX_PAGES,
        timeout=API_TIMEOUT,
    )


Verified course plan date: 2026-11-04