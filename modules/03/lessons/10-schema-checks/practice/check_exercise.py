"""Run the real lesson checker in disposable directories, using only stdlib."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


class SchemaExercise(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory(prefix="schema10-")
        self.addCleanup(self.scratch.cleanup)
        self.work = Path(self.scratch.name)
        (self.work / "fixtures").mkdir()
        shutil.copyfile(ROOT / "fixtures/orders_sample.csv", self.input)

    @property
    def input(self):
        return self.work / "fixtures/orders_sample.csv"

    def execute(self):
        return subprocess.run(
            [sys.executable, str(ROOT / "ingestion/schema_check.py")],
            cwd=self.work, capture_output=True, text=True, timeout=15, check=False,
        )

    def records(self, name):
        return [json.loads(line) for line in
                (self.work / name / "orders_sample.jsonl").read_text().splitlines()]

    def test_original_and_repeat(self):
        result = self.execute()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "accepted=2 rejected=5")
        accepted = self.records("accepted")
        rejected = self.records("rejects")
        self.assertEqual(accepted, [
            {"source": "fixtures/orders_sample.csv", "line": 2,
             "order_id": "R-101", "product_id": "P-10", "quantity": 2,
             "unit_price": "12.50"},
            {"source": "fixtures/orders_sample.csv", "line": 6,
             "order_id": "R-105", "product_id": "P-14", "quantity": 1,
             "unit_price": "7.25"},
        ])
        expected = [(3, "product_id", "missing_required"),
                    (4, "quantity", "invalid_integer"),
                    (5, "unit_price", "invalid_decimal"),
                    (7, "record", "column_count"),
                    (8, "record", "csv_parse_error")]
        self.assertEqual([(r["line"], r["errors"][0]["field"],
                           r["errors"][0]["code"]) for r in rejected], expected)
        lines = self.input.read_text().splitlines()
        for r in rejected:
            self.assertEqual(r["source"], "fixtures/orders_sample.csv")
            self.assertEqual(r["raw"], lines[r["line"] - 1])
            self.assertTrue(r["errors"][0]["detail"])
        self.assertIsNone(rejected[-1]["parsed"])
        before = [(self.work / n / "orders_sample.jsonl").read_bytes()
                  for n in ("accepted", "rejects")]
        self.assertEqual(self.execute().returncode, 0)
        self.assertEqual(before, [(self.work / n / "orders_sample.jsonl").read_bytes()
                                  for n in ("accepted", "rejects")])

    def test_repaired_solution(self):
        self.input.write_text(
            "order_id,product_id,quantity,unit_price\n"
            "R-101,P-10,2,12.50\nR-102,P-11,1,9.00\n"
            "R-103,P-12,2,5.00\nR-104,P-13,3,4.00\n"
            "R-105,P-14,1,7.25\nR-106,P-15,1,6.00\n"
            "R-107,P-16,1,4.00\n"
        )
        result = self.execute()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "accepted=7 rejected=0")
        self.assertEqual([r["order_id"] for r in self.records("accepted")],
                         [f"R-{n}" for n in range(101, 108)])
        self.assertEqual(self.records("rejects"), [])

    def test_bad_header_and_eighth_row_do_not_overwrite_outputs(self):
        self.assertEqual(self.execute().returncode, 0)
        before = [(self.work / n / "orders_sample.jsonl").read_bytes()
                  for n in ("accepted", "rejects")]
        original = self.input.read_text()
        cases = [(original.replace("order_id,", "id,", 1),
                  "header does not match file contract"),
                 (original + "R-108,P-17,1,1.00\n", "batch exceeds 7 data lines")]
        for content, message in cases:
            with self.subTest(message=message):
                self.input.write_text(content)
                result = self.execute()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertEqual(before, [
                    (self.work / n / "orders_sample.jsonl").read_bytes()
                    for n in ("accepted", "rejects")])


if __name__ == "__main__":
    unittest.main(verbosity=2)
