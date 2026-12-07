Data Engineering with Python, dbt and Airflow — Lesson 37: Challenge and review: Backfills and schema change
Resource: review_case.py
Purpose: Runnable, standard-library-only training case for checking a historical correction and an incompatible-drop stop. Save this content as review_case.py.

import csv
import hashlib
import json
import sys
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

FIELDS = ('order_id', 'order_date', 'net_amount')
MONEY = Decimal('0.01')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def money(text):
    try:
        value = Decimal(text)
    except InvalidOperation as exc:
        raise ValueError(f'invalid money value: {text!r}') from exc
    require(value.is_finite() and value == value.quantize(MONEY),
            f'money must have at most two decimal places: {text!r}')
    return value


def write_csv(path, fields, rows):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        writer.writerows(rows)


def read_sales(path):
    with path.open(encoding='utf-8', newline='') as stream:
        reader = csv.DictReader(stream)
        require(tuple(reader.fieldnames or ()) == FIELDS,
                f'{path}: expected columns {FIELDS}')
        result = {}
        for row in reader:
            require(None not in row and all(value is not None for value in row.values()),
                    f'{path}: row width differs from header')
            key = row['order_id']
            require(bool(key.strip()) and key not in result, f'{path}: missing or duplicate order_id {key!r}')
            date.fromisoformat(row['order_date'])
            result[key] = (row['order_date'], money(row['net_amount']))
    return result


def read_expected(path):
    with path.open(encoding='utf-8', newline='') as stream:
        reader = csv.DictReader(stream)
        require(tuple(reader.fieldnames or ()) == ('order_date', 'row_count', 'net_total'),
                f'{path}: unexpected expected-summary columns')
        result = {}
        for row in reader:
            require(None not in row and all(value is not None for value in row.values()),
                    f'{path}: row width differs from header')
            day = row['order_date']
            date.fromisoformat(day)
            require(day not in result, f'{path}: duplicate date {day}')
            count = int(row['row_count'])
            require(count >= 0, f'{path}: negative count')
            result[day] = (count, money(row['net_total']))
    return result


def totals(sales):
    result = defaultdict(lambda: [0, Decimal('0.00')])
    for day, amount in sales.values():
        result[day][0] += 1
        result[day][1] += amount
    return {day: tuple(values) for day, values in result.items()}


def seed(folder):
    folder.mkdir(parents=True, exist_ok=True)
    before = [('O-100', '2026-10-03', '40.00'),
              ('O-101', '2026-10-03', '60.00'),
              ('O-200', '2026-10-04', '30.00')]
    after = [('O-100', '2026-10-03', '45.00'),
             ('O-101', '2026-10-03', '60.00'),
             ('O-200', '2026-10-04', '30.00')]
    write_csv(folder / 'before.csv', FIELDS, before)
    write_csv(folder / 'after.csv', FIELDS, after)
    write_csv(folder / 'post_failure.csv', FIELDS, after)
    write_csv(folder / 'expected.csv', ('order_date', 'row_count', 'net_total'),
              [('2026-10-03', '2', '105.00'), ('2026-10-04', '1', '30.00')])
    plan = {'corrected_order_id': 'O-100', 'business_date': '2026-10-03',
            'before_amount': '40.00', 'after_amount': '45.00',
            'expected_delta': '5.00'}
    (folder / 'plan.json').write_text(json.dumps(plan, indent=2) + '\n', encoding='utf-8')
    drop = {'order_id': 'O-300', 'order_date': '2026-10-04',
            'unit_price': {'amount': '12.00'}}
    raw = (json.dumps(drop, indent=2) + '\n').encode('utf-8')
    (folder / 'changed_drop.json').write_bytes(raw)
    failure = {'fixture': True, 'run_id': 'sample-schema-01',
               'source_file': 'changed_drop.json',
               'source_sha256': hashlib.sha256(raw).hexdigest(),
               'field': 'unit_price', 'expected_type': 'decimal',
               'observed_type': 'object', 'phase': 'contract_validation',
               'status': 'failed', 'published': False}
    (folder / 'failure.json').write_text(json.dumps(failure, indent=2) + '\n', encoding='utf-8')
    print(f'Training files written to {folder}')


def verify(folder):
    before = read_sales(folder / 'before.csv')
    after = read_sales(folder / 'after.csv')
    expected = read_expected(folder / 'expected.csv')
    plan = json.loads((folder / 'plan.json').read_text(encoding='utf-8'))
    key = plan['corrected_order_id']
    day = plan['business_date']
    require(set(before) == set(after), 'correction changed the order key set')
    require(key in before and key in after, 'corrected order missing')
    require(before[key] == (day, money(plan['before_amount'])), 'prior order differs from plan')
    require(after[key] == (day, money(plan['after_amount'])), 'corrected amount or date differs from plan')
    require(money(plan['after_amount']) - money(plan['before_amount']) == money(plan['expected_delta']),
            'planned delta is inconsistent')
    for other in before.keys() - {key}:
        require(before[other] == after[other], f'unplanned change to {other}')
    prior_totals = totals(before)
    actual_totals = totals(after)
    require(set(actual_totals) == set(expected), 'business-date set differs from expectation')
    require(actual_totals == expected,
            f'after counts or totals differ: actual={actual_totals}, expected={expected}')
    require(prior_totals[day][0] == actual_totals[day][0], 'corrected date row count changed')
    require(actual_totals[day][1] - prior_totals[day][1] == money(plan['expected_delta']),
            'historical total did not change by the planned amount')
    for other_day in prior_totals.keys() - {day}:
        require(prior_totals[other_day] == actual_totals[other_day],
                f'unplanned aggregate change to {other_day}')

    failure = json.loads((folder / 'failure.json').read_text(encoding='utf-8'))
    require(bool(failure.get('run_id')), 'missing run identifier')
    require(failure.get('source_file') == 'changed_drop.json', 'wrong changed-drop name')
    raw = (folder / 'changed_drop.json').read_bytes()
    require(failure.get('source_sha256') == hashlib.sha256(raw).hexdigest(),
            'failure record does not fingerprint the saved changed drop')
    drop = json.loads(raw)
    require(isinstance(drop.get('unit_price'), dict), 'test drop is not the specified object change')
    for field, value in [('field', 'unit_price'), ('expected_type', 'decimal'),
                         ('observed_type', 'object'), ('phase', 'contract_validation'),
                         ('status', 'failed'), ('published', False)]:
        require(failure.get(field) == value, f'failure record: unexpected {field}')
    post_failure = read_sales(folder / 'post_failure.csv')
    require(post_failure == after, 'failed drop altered published rows')
    if failure.get('fixture') is True:
        print('FIXTURE CHECKS PASS — training files only; not a platform run')
    else:
        print('FILE CHECKS PASS — attach actual task logs and publication evidence')


def fault(folder, kind):
    name, old, new = ('after.csv', '45.00', '50.00') if kind == 'fault-mismatch' else (
        'post_failure.csv', '45.00', '99.00')
    path = folder / name
    rows = read_sales(path)
    require(rows.get('O-100', (None, None))[1] == money(old),
            f'{path}: expected untouched training value {old}; reseed first')
    rows['O-100'] = (rows['O-100'][0], money(new))
    write_csv(path, FIELDS, [(key, day, f'{amount:.2f}')
                             for key, (day, amount) in rows.items()])
    print(f'Training fault written to {path}')


def main():
    require(len(sys.argv) == 3, 'usage: python3 review_case.py seed|verify|fault-mismatch|fault-unsafe DIRECTORY')
    action, folder = sys.argv[1], Path(sys.argv[2])
    require(action in {'seed', 'verify', 'fault-mismatch', 'fault-unsafe'}, 'unknown action')
    if action == 'seed':
        seed(folder)
    elif action == 'verify':
        verify(folder)
    else:
        fault(folder, action)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        raise SystemExit(f'CHECK FAILED: {exc}') from exc


Verified course plan date: 2026-11-04