Data Engineering with Python, dbt and Airflow — Lesson 45: Lineage
Resource: tests/file_sha256.py
Purpose: Calculate the digest of a retained file or transformation script for comparison with its build record. ([docs.python.org](https://docs.python.org/3/library/hashlib.html?utm_source=openai))

import hashlib
import sys
from pathlib import Path

if len(sys.argv) != 2:
    raise SystemExit('Usage: python3 tests/file_sha256.py PATH')

file_path = Path(sys.argv[1])
digest = hashlib.sha256()
with file_path.open('rb') as source:
    for chunk in iter(lambda: source.read(1024 * 1024), b''):
        digest.update(chunk)
print(digest.hexdigest())


Verified course plan date: 2026-11-04