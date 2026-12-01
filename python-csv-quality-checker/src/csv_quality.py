"""Profile a CSV file and report common data-quality issues."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd


def profile_csv(csv_path: str | Path) -> dict[str, Any]:
    """Return a JSON-serializable quality profile for a CSV file."""
    path = Path(csv_path)
    if not path.is_file():
        raise FileNotFoundError(f"CSV file not found: {path}")

    frame = pd.read_csv(path)
    columns: dict[str, dict[str, Any]] = {}

    for name in frame.columns:
        series = frame[name]
        columns[str(name)] = {
            "data_type": str(series.dtype),
            "missing_values": int(series.isna().sum()),
            "unique_values": int(series.nunique(dropna=True)),
        }

    return {
        "file_name": path.name,
        "row_count": int(len(frame)),
        "column_count": int(len(frame.columns)),
        "duplicate_rows": int(frame.duplicated().sum()),
        "columns": columns,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Profile a CSV and identify basic data-quality issues."
    )
    parser.add_argument("csv_file", help="Path to the input CSV file")
    parser.add_argument(
        "--output",
        help="Optional path for saving the JSON report",
    )
    args = parser.parse_args()

    report = profile_csv(args.csv_file)
    print(json.dumps(report, indent=2))

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"\nReport saved to: {output_path}")


if __name__ == "__main__":
    main()
