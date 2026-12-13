import csv
from pathlib import Path


def validate_orders(path: Path) -> list[dict[str, str]]:
    with path.open('r', encoding='utf-8', newline='') as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != ['order_id', 'customer_id', 'amount_cents']:
            raise ValueError('unexpected orders header')
        rows = list(reader)

    if not rows:
        raise ValueError('empty orders file')

    seen = set()
    for record_number, row in enumerate(rows, start=2):
        # DictReader puts overflow cells under None and pads short records with None.
        if None in row or any(value is None for value in row.values()):
            raise ValueError(f'wrong number of fields in CSV record {record_number}')
        order_id = row['order_id']
        if not order_id or not row['customer_id']:
            raise ValueError('missing order or customer identifier')
        if order_id in seen:
            raise ValueError(f'duplicate order_id: {order_id}')
        seen.add(order_id)
        try:
            amount = int(row['amount_cents'])
        except (TypeError, ValueError) as exc:
            raise ValueError(f'bad amount_cents for {order_id}') from exc
        if amount <= 0:
            raise ValueError(f'bad amount_cents for {order_id}')
    return rows
