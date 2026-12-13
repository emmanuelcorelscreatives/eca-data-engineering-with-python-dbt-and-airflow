from pathlib import Path

import pytest

from ci_lab.ingestion.check_orders import validate_orders

FIXTURES = Path(__file__).resolve().parents[1] / 'fixtures'


def test_valid_orders() -> None:
    rows = validate_orders(FIXTURES / 'orders_valid.csv')
    assert len(rows) == 3
    assert sum(int(row['amount_cents']) for row in rows) == 2500


def test_duplicate_orders_are_rejected() -> None:
    with pytest.raises(ValueError, match='duplicate order_id: O-101'):
        validate_orders(FIXTURES / 'orders_duplicate.csv')


@pytest.mark.parametrize('bad_record', ['O-101,C-1,1250,unexpected', 'O-101,C-1'])
def test_wrong_number_of_fields_is_rejected(tmp_path: Path, bad_record: str) -> None:
    probe = tmp_path / 'wrong_width.csv'
    probe.write_text(f'order_id,customer_id,amount_cents\n{bad_record}\n', encoding='utf-8')
    with pytest.raises(ValueError, match='wrong number of fields in CSV record 2'):
        validate_orders(probe)
