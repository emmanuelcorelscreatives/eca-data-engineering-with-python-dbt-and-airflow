Data Engineering with Python, dbt and Airflow — Lesson 36: Guided build: Backfills and schema change
Resource: resources/check_drop.py
Purpose: Decide compatibility, validate a selected snapshot, preserve input evidence, and write a canonical working copy only on acceptance.

import csv
import io
import os
import tempfile
import uuid
import hashlib
import json
import sys
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

CONTRACT_VERSION = 'retail_orders_v1'
REQUIRED = {'order_id', 'sold_on', 'amount'}
OPTIONAL = {'coupon_code'}
CANONICAL = ['order_id', 'sold_on', 'amount']


def check(source, interval):
    raw = source.read_bytes()
    decision = {
        'contract_version': CONTRACT_VERSION,
        'source_file': str(source),
        'sha256': hashlib.sha256(raw).hexdigest(),
        'interval_date': interval.isoformat(),
        'observed_columns': [],
        'decision': 'rejected',
        'reason': '',
    }
    normalized = []
    try:
        with io.StringIO(raw.decode('utf-8'), newline='') as handle:
            reader = csv.DictReader(handle)
            header = reader.fieldnames or []
            decision['observed_columns'] = header
            if len(header) != len(set(header)):
                raise ValueError('duplicate header name')
            if not REQUIRED.issubset(header):
                raise ValueError('required column missing')
            if set(header) - REQUIRED - OPTIONAL:
                raise ValueError('column not declared by this contract')
            seen = set()
            for row in reader:
                if None in row or any(value is None for value in row.values()):
                    raise ValueError('row width does not match header')
                order_id = row['order_id'].strip()
                if not order_id or order_id in seen:
                    raise ValueError('empty or duplicate order_id')
                seen.add(order_id)
                sold_on = date.fromisoformat(row['sold_on'])
                if sold_on != interval or row['sold_on'] != interval.isoformat():
                    raise ValueError('row outside selected interval')
                amount = Decimal(row['amount'])
                if not amount.is_finite() or not 0 <= amount <= Decimal('9999999999.99') or amount != amount.quantize(Decimal('0.01')):
                    raise ValueError('invalid amount in cents')
                normalized.append([order_id, sold_on.isoformat(), f'{amount:.2f}'])
            if not normalized:
                raise ValueError('empty snapshot')
        decision['decision'] = 'accepted'
        decision['reason'] = 'required columns and row checks passed'
    except (ValueError, InvalidOperation, UnicodeError, csv.Error) as exc:
        decision['reason'] = str(exc)

    evidence = Path('evidence')
    evidence.mkdir(exist_ok=True)
    attempt = evidence / ('attempt-' + uuid.uuid4().hex)
    attempt.mkdir(exist_ok=False)
    # Frozen input and decision for every attempt, including rejection.
    (attempt / 'source.csv').write_bytes(raw)
    working = evidence / f'normalized_{interval.isoformat()}.csv'
    if decision['decision'] == 'accepted':
        content = io.StringIO(newline='')
        writer = csv.writer(content)
        writer.writerow(CANONICAL)
        writer.writerows(normalized)
        normalized_bytes = content.getvalue().encode('utf-8')
        (attempt / 'normalized.csv').write_bytes(normalized_bytes)
        decision['normalized_sha256'] = hashlib.sha256(normalized_bytes).hexdigest()
    decision['attempt_directory'] = str(attempt)
    record_bytes = (json.dumps(decision, indent=2) + '\n').encode('utf-8')
    (attempt / 'decision.json').write_bytes(record_bytes)

    def replace_complete(path, data):
        with tempfile.NamedTemporaryFile(dir=evidence, delete=False) as output:
            staged = Path(output.name)
            try:
                output.write(data)
                output.flush()
                os.fsync(output.fileno())
                output.close()
                os.replace(staged, path)
            finally:
                staged.unlink(missing_ok=True)

    if decision['decision'] == 'accepted':
        replace_complete(working, normalized_bytes)
    else:
        # Invalidate only the mutable working alias; prior attempt bytes remain.
        working.unlink(missing_ok=True)
    record = evidence / f'decision_{interval.isoformat()}.json'
    replace_complete(record, record_bytes)
    print(f"{decision['decision']}: {record}; retained {attempt}")
    if decision['decision'] != 'accepted':
        raise SystemExit(1)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: python resources/check_drop.py SOURCE.csv YYYY-MM-DD')
    check(Path(sys.argv[1]), date.fromisoformat(sys.argv[2]))



Verified course plan date: 2026-11-04