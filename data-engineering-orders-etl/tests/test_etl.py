import csv
import tempfile
import unittest
from pathlib import Path

from src.etl import run_etl, validate


class ValidationTests(unittest.TestCase):
    def test_rejects_invalid_date(self):
        row = dict(order_id="1", order_date="yesterday", customer_id="C1",
                   customer_name="A", product_id="P1", product_name="Pen",
                   quantity="1", unit_price="10")
        self.assertEqual(validate(row), "invalid_order_date")

    def test_accepts_valid_row(self):
        row = dict(order_id="1", order_date="2026-11-01", customer_id="C1",
                   customer_name="A", product_id="P1", product_name="Pen",
                   quantity="2", unit_price="10")
        self.assertIsNone(validate(row))


class PipelineTests(unittest.TestCase):
    def test_loads_valid_rows_and_skips_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "orders.csv"
            rows = [
                ["1", "2026-11-01", "C1", "A", "P1", "Pen", "2", "10"],
                ["1", "2026-11-01", "C1", "A", "P1", "Pen", "2", "10"],
                ["2", "bad-date", "C2", "B", "P2", "Book", "1", "20"],
            ]
            with source.open("w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["order_id", "order_date", "customer_id", "customer_name",
                                 "product_id", "product_name", "quantity", "unit_price"])
                writer.writerows(rows)
            result = run_etl(source, root / "warehouse.db")
            self.assertEqual(result["source_rows"], 3)
            self.assertEqual(result["loaded_orders"], 1)
            self.assertEqual(result["rejected_rows"], 2)
            self.assertEqual(result["total_revenue"], 20.0)


if __name__ == "__main__":
    unittest.main()
