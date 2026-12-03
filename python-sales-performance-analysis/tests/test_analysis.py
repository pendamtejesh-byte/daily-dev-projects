import tempfile
import unittest
from pathlib import Path
import pandas as pd

from src.analyze_sales import load_sales, build_reports


class SalesAnalysisTests(unittest.TestCase):
    def test_revenue_is_calculated(self):
        df = load_sales()
        self.assertEqual(df.iloc[0]["revenue"], 2500)

    def test_report_totals(self):
        df = pd.DataFrame({
            "month": ["2026-01", "2026-01", "2026-02"],
            "category": ["Books", "Games", "Books"],
            "revenue": [100.0, 200.0, 300.0],
        })
        with tempfile.TemporaryDirectory() as tmp:
            metrics = build_reports(df, Path(tmp))
            self.assertEqual(metrics["orders"], 3)
            self.assertEqual(metrics["total_revenue"], 600.0)
            self.assertEqual(metrics["top_category"], "Books")
            self.assertTrue((Path(tmp) / "monthly_sales.csv").exists())

    def test_negative_quantity_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text(
                "order_id,order_date,region,category,quantity,unit_price\n"
                "1,2026-01-01,West,Books,-1,100\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_sales(path)


if __name__ == "__main__":
    unittest.main()
