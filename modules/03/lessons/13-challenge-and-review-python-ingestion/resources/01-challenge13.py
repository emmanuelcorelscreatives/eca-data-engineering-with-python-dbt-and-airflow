Data Engineering with Python, dbt and Airflow — Lesson 13: Challenge and review: Python ingestion
Resource: challenge13.py
Purpose: Self-contained repeat-and-reject practice fixture, comparison tool, and persistent decision records. Save as challenge13.py. Run python3 challenge13.py init, followed by python3 challenge13.py check duplicate, python3 challenge13.py check missing_reject, and python3 challenge13.py check corrected. A failing check exits with status 1; run the next command separately. On Windows, use py -3 in place of python3 and Get-Content in place of cat.

import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path('challenge13')
ACCEPTED = ['source_fingerprint', 'order_id', 'quantity', 'unit_price']
REJECTS = ['source_fingerprint', 'line_number', 'raw_record', 'reason']
SOURCE = 'order_id,quantity,unit_price\nR-101,2,12.50\nR-102,1,8.00\nR-103,not_a_number,4.00\n'


def write_csv(name, fields, rows):
    with (ROOT / name).open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def read_csv(name, fields):
    with (ROOT / name).open('r', encoding='utf-8', newline='') as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != fields:
            raise ValueError(f'{name}: expected columns {fields}')
        return list(reader)


def write_json(name, value):
    (ROOT / name).write_text(
        json.dumps(value, indent=2) + '\n', encoding='utf-8'
    )


def init():
    ROOT.mkdir(exist_ok=True)
    drop = ROOT / 'drop.csv'
    drop.write_text(SOURCE, encoding='utf-8', newline='')
    fingerprint = hashlib.sha256(drop.read_bytes()).hexdigest()
    good = [
        dict(source_fingerprint=fingerprint, order_id='R-101',
             quantity='2', unit_price='12.50'),
        dict(source_fingerprint=fingerprint, order_id='R-102',
             quantity='1', unit_price='8.00'),
    ]
    bad = [
        dict(source_fingerprint=fingerprint, line_number='4',
             raw_record='R-103,not_a_number,4.00',
             reason='quantity is not an integer')
    ]
    observations = {
        'first': (good, bad),
        'duplicate': (good + [good[0].copy()], bad),
        'missing_reject': (good, []),
        'corrected': (good, bad),
    }
    for case, (accepted, rejects) in observations.items():
        accepted_name = f'accepted_{case}.csv'
        rejects_name = f'rejects_{case}.csv'
        write_csv(accepted_name, ACCEPTED, accepted)
        write_csv(rejects_name, REJECTS, rejects)
        write_json(f'{case}.json', {
            'run_id': 'attempt-1' if case == 'first' else f'attempt-2-{case}',
            'source_name': 'drop.csv',
            'source_fingerprint': fingerprint,
            'accepted_csv': accepted_name,
            'rejects_csv': rejects_name,
        })
    print('Created challenge13/drop.csv and staged observation files.')


def signature(rows, fields):
    return Counter(tuple(row[field] for field in fields) for row in rows)


def check(case):
    if case not in ('duplicate', 'missing_reject', 'corrected'):
        raise ValueError('Case must be duplicate, missing_reject, or corrected')
    first = json.loads((ROOT / 'first.json').read_text(encoding='utf-8'))
    repeat = json.loads((ROOT / f'{case}.json').read_text(encoding='utf-8'))
    actual = hashlib.sha256((ROOT / first['source_name']).read_bytes()).hexdigest()
    before = read_csv(first['accepted_csv'], ACCEPTED)
    after = read_csv(repeat['accepted_csv'], ACCEPTED)
    rejected_before = read_csv(first['rejects_csv'], REJECTS)
    rejected_after = read_csv(repeat['rejects_csv'], REJECTS)
    expected_bad = {
        'source_fingerprint': actual,
        'line_number': '4',
        'raw_record': 'R-103,not_a_number,4.00',
        'reason': 'quantity is not an integer',
    }
    all_rows = before + after + rejected_before + rejected_after
    checks = {
        'same_source_bytes': (
            first['source_name'] == repeat['source_name']
            and first['source_fingerprint'] == actual
            and repeat['source_fingerprint'] == actual
        ),
        'distinct_attempts': first['run_id'] != repeat['run_id'],
        'baseline_expected': len(before) == 2 and rejected_before == [expected_bad],
        'accepted_count_unchanged': len(before) == len(after),
        'accepted_rows_unchanged': signature(before, ACCEPTED) == signature(after, ACCEPTED),
        'fingerprints_in_evidence': all(
            row['source_fingerprint'] == actual for row in all_rows
        ),
        'rejected_row_inspectable': rejected_after == [expected_bad],
    }
    decision = 'PASS' if all(checks.values()) else 'FAIL'
    report = {
        'case': case,
        'first_run_id': first['run_id'],
        'repeat_run_id': repeat['run_id'],
        'source_fingerprint': actual,
        'accepted_before': len(before),
        'accepted_after': len(after),
        'rejects_before': len(rejected_before),
        'rejects_after': len(rejected_after),
        'checks': checks,
        'decision': decision,
    }
    write_json(f'decision_{case}.json', report)
    print(f'accepted: {len(before)} -> {len(after)}')
    print(f'rejects: {len(rejected_before)} -> {len(rejected_after)}')
    for name, passed in checks.items():
        print(f'{name}: {"PASS" if passed else "FAIL"}')
    print(f'decision={decision}')
    return 0 if decision == 'PASS' else 1


def main():
    if len(sys.argv) == 2 and sys.argv[1] == 'init':
        init()
        return 0
    if len(sys.argv) == 3 and sys.argv[1] == 'check':
        return check(sys.argv[2])
    print('Usage: python3 challenge13.py init | check duplicate|missing_reject|corrected')
    return 2


if __name__ == '__main__':
    raise SystemExit(main())


Verified course plan date: 2026-11-04