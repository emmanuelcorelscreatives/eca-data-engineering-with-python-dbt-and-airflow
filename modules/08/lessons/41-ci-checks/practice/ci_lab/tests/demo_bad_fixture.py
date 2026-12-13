from pathlib import Path

from ci_lab.ingestion.check_orders import validate_orders

FIXTURES = Path(__file__).resolve().parents[1] / 'fixtures'


def test_broken_fixture_is_valid() -> None:
    validate_orders(FIXTURES / 'orders_duplicate.csv')
