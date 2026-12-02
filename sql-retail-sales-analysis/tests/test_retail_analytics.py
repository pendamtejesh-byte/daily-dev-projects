"""Automated tests for database loading, SQL analysis, and report export."""

import csv
import sqlite3
import tempfile
import unittest
from pathlib import Path

from src.retail_analytics import build_database, execute_analyses, export_reports


class RetailAnalyticsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.database = self.root / "test_retail.db"
        build_database(self.database)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_database_has_normalized_tables_and_valid_relationships(self) -> None:
        with sqlite3.connect(self.database) as connection:
            table_names = {
                row[0]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                )
            }
            self.assertTrue({"customers", "products", "orders"}.issubset(table_names))
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM customers").fetchone()[0], 11)
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM products").fetchone()[0], 5)
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM orders").fetchone()[0], 20)
            self.assertEqual(connection.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_kpi_query_returns_expected_order_count_and_units(self) -> None:
        reports = execute_analyses(self.database)
        kpis = reports["overall_kpis"][1][0]
        self.assertEqual(kpis["total_orders"], 20)
        self.assertEqual(kpis["units_sold"], 51)
        self.assertGreater(kpis["total_revenue"], 0)

    def test_customer_without_orders_is_identified(self) -> None:
        reports = execute_analyses(self.database)
        idle_customers = reports["customers_without_orders"][1]
        self.assertEqual([row["customer_id"] for row in idle_customers], [11])

    def test_all_reports_export_with_headers(self) -> None:
        reports = execute_analyses(self.database)
        output_dir = self.root / "reports"
        paths = export_reports(reports, output_dir)
        self.assertEqual(len(paths), 10)
        self.assertTrue(all(path.exists() for path in paths))
        with paths[0].open("r", newline="", encoding="utf-8") as file:
            self.assertTrue(next(csv.reader(file)))


if __name__ == "__main__":
    unittest.main()
