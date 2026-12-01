"""Tests for the CSV quality profiler."""

import tempfile
import unittest
from pathlib import Path

from src.csv_quality import profile_csv


class ProfileCsvTests(unittest.TestCase):
    def test_profile_detects_missing_and_duplicate_values(self):
        csv_content = (
            "id,name,city\n"
            "1,Asha,Pune\n"
            "2,Ravi,\n"
            "2,Ravi,\n"
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            csv_path = Path(temp_dir) / "sample.csv"
            csv_path.write_text(csv_content, encoding="utf-8")

            result = profile_csv(csv_path)

        self.assertEqual(result["row_count"], 3)
        self.assertEqual(result["column_count"], 3)
        self.assertEqual(result["duplicate_rows"], 1)
        self.assertEqual(result["columns"]["city"]["missing_values"], 2)

    def test_missing_file_raises_error(self):
        with self.assertRaises(FileNotFoundError):
            profile_csv("this_file_does_not_exist.csv")


if __name__ == "__main__":
    unittest.main()
