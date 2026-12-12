import csv
import json
import sys
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

contract = json.loads(
    Path("contracts/retail_orders.json").read_text(encoding="utf-8")
)
source_file = Path(sys.argv[1])
required = set(contract["required"])
optional = set(contract["optional"])
approved = set(contract["approved_additions"])
row_errors = []

with source_file.open(encoding="utf-8-sig", newline="") as source:
    reader = csv.DictReader(source)
    header = reader.fieldnames or []
    incoming = set(header)
    missing_required = sorted(required - incoming)
    missing_optional = sorted(optional - incoming)
    new_fields = sorted(incoming - required - optional)
    approved_additions = sorted(set(new_fields) & approved)
    unapproved_additions = sorted(set(new_fields) - approved)

    if len(header) != len(incoming):
        row_errors.append({"field": "header", "problem": "duplicate_name"})

    if not missing_required and not unapproved_additions and not row_errors:
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                row_errors.append({
                    "line": reader.line_num,
                    "field": "row",
                    "problem": "wrong_number_of_cells"
                })
                continue

            received_date = row["order_date"]
            try:
                if date.fromisoformat(received_date).isoformat() != received_date:
                    raise ValueError("unexpected date form")
            except ValueError:
                row_errors.append({
                    "line": reader.line_num,
                    "field": "order_date",
                    "problem": "type_mismatch",
                    "received": received_date
                })

            received_amount = row["net_amount"]
            try:
                if not Decimal(received_amount).is_finite():
                    raise InvalidOperation
            except InvalidOperation:
                row_errors.append({
                    "line": reader.line_num,
                    "field": "net_amount",
                    "problem": "type_mismatch",
                    "received": received_amount
                })

decision = (
    "STOP" if missing_required or unapproved_additions or row_errors
    else "CONTINUE"
)
record = {
    "source": contract["source"],
    "file": str(source_file),
    "contract_version": contract["contract_version"],
    "decision": decision,
    "missing_required": missing_required,
    "missing_optional": missing_optional,
    "new_fields": new_fields,
    "approved_additions": approved_additions,
    "unapproved_additions": unapproved_additions,
    "row_errors": row_errors
}
print(json.dumps(record, indent=2))
sys.exit(0 if decision == "CONTINUE" else 1)
