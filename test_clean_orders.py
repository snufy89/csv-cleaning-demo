import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from clean_orders import FIELDS, read_orders

ROOT = Path(__file__).resolve().parent


class CleanOrdersTests(unittest.TestCase):
    def test_demo_matches_expected_files_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            out = Path(temporary) / "out"
            command = [sys.executable, str(ROOT / "clean_orders.py"), str(ROOT / "data" / "orders.csv"), str(out)]
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            self.assertIn("Input: 15 | Clean: 10 | Review: 5", result.stdout)
            originals = {}
            for name in ("clean_orders.csv", "review_orders.csv"):
                originals[name] = (out / name).read_bytes()
                self.assertEqual(originals[name], (ROOT / "examples" / name).read_text(encoding="utf-8").encode("utf-8"))
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            for name, content in originals.items():
                self.assertEqual((out / name).read_bytes(), content)

    def test_first_valid_duplicate_wins_and_wrong_width_is_preserved(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "input.csv"
            with source.open("w", encoding="utf-8-sig", newline="") as handle:
                csv.writer(handle).writerows([FIELDS, ("ORD-001", "Ada", "1.234"), ("ord-001", "Ada", " 2 "), ("ORD-001", "Ada", "3"), ("ORD-002", "Ben", "4", "unexpected"), ("ORD-003", "Cle")])
            clean, review = read_orders(source)
        self.assertEqual(clean, [dict(order_id="ORD-001", customer="Ada", amount="2.00")])
        self.assertEqual([row["reason"] for row in review], ["invalid_amount", "duplicate_order_id", "wrong_column_count", "wrong_column_count"])
        self.assertIn("unexpected", review[2]["extra_values"])

    def test_wrong_header_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "bad.csv"
            source.write_text("order,amount\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Expected CSV header"):
                read_orders(source)
