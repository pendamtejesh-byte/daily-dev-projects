"""Load sample retail data into SQLite and export SQL analysis reports."""

from __future__ import annotations

import argparse
import csv
import sqlite3
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
SCHEMA_FILE = ROOT / "sql" / "schema.sql"
ANALYSIS_FILE = ROOT / "sql" / "analysis.sql"
DEFAULT_DATABASE = ROOT / "retail_sales.db"
DEFAULT_REPORTS_DIR = ROOT / "reports"


def read_csv(path: Path) -> list[dict[str, str]]:
    """Read a UTF-8 CSV file and return its rows as dictionaries."""
    with path.open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def build_database(
    database_path: Path = DEFAULT_DATABASE,
    data_dir: Path = DATA_DIR,
    schema_file: Path = SCHEMA_FILE,
) -> Path:
    """Create a fresh normalized database and load the supplied CSV files."""
    database_path = Path(database_path)
    database_path.parent.mkdir(parents=True, exist_ok=True)

    customers = read_csv(Path(data_dir) / "customers.csv")
    order_rows = read_csv(Path(data_dir) / "orders.csv")

    # Build a product dimension from the product attributes in the source file.
    products: dict[str, tuple[str, float]] = {}
    for row in order_rows:
        name = row["product_name"].strip()
        details = (row["category"].strip(), float(row["unit_price"]))
        if name in products and products[name] != details:
            raise ValueError(f"Inconsistent category or price for product: {name}")
        products[name] = details

    with sqlite3.connect(database_path) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(Path(schema_file).read_text(encoding="utf-8"))

        connection.executemany(
            """INSERT INTO customers (customer_id, customer_name, city, signup_date)
               VALUES (:customer_id, :customer_name, :city, :signup_date)""",
            customers,
        )

        product_ids = {name: index for index, name in enumerate(sorted(products), start=1)}
        connection.executemany(
            """INSERT INTO products (product_id, product_name, category, unit_price)
               VALUES (?, ?, ?, ?)""",
            [
                (product_ids[name], name, details[0], details[1])
                for name, details in sorted(products.items())
            ],
        )

        connection.executemany(
            """INSERT INTO orders (order_id, customer_id, product_id, order_date, quantity)
               VALUES (?, ?, ?, ?, ?)""",
            [
                (
                    int(row["order_id"]),
                    int(row["customer_id"]),
                    product_ids[row["product_name"].strip()],
                    row["order_date"],
                    int(row["quantity"]),
                )
                for row in order_rows
            ],
        )

        violations = connection.execute("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise ValueError(f"Foreign-key validation failed: {violations}")

    return database_path


def load_named_queries(query_file: Path = ANALYSIS_FILE) -> dict[str, str]:
    """Read SQL sections separated by '-- name: query_name' markers."""
    queries: dict[str, list[str]] = {}
    current_name: str | None = None

    for line in Path(query_file).read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("-- name:"):
            current_name = line.split(":", 1)[1].strip()
            if not current_name or current_name in queries:
                raise ValueError("SQL query names must be non-empty and unique")
            queries[current_name] = []
        elif current_name is not None:
            queries[current_name].append(line)

    cleaned = {name: "\n".join(lines).strip() for name, lines in queries.items()}
    if not cleaned or any(not sql for sql in cleaned.values()):
        raise ValueError("No valid named SQL queries were found")
    return cleaned


def execute_analyses(
    database_path: Path = DEFAULT_DATABASE,
    query_file: Path = ANALYSIS_FILE,
) -> dict[str, tuple[list[str], list[dict[str, Any]]]]:
    """Execute each named query and retain column names, including empty results."""
    reports: dict[str, tuple[list[str], list[dict[str, Any]]]] = {}
    with sqlite3.connect(database_path) as connection:
        connection.row_factory = sqlite3.Row
        for name, sql in load_named_queries(query_file).items():
            cursor = connection.execute(sql)
            columns = [description[0] for description in cursor.description or []]
            rows = [dict(row) for row in cursor.fetchall()]
            reports[name] = (columns, rows)
    return reports


def export_reports(
    reports: dict[str, tuple[list[str], list[dict[str, Any]]]],
    output_dir: Path = DEFAULT_REPORTS_DIR,
) -> list[Path]:
    """Write each query result to a separate CSV file."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    for name, (columns, rows) in reports.items():
        output_path = output_dir / f"{name}.csv"
        with output_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
        written.append(output_path)
    return written


def run_analysis(
    database_path: Path = DEFAULT_DATABASE,
    output_dir: Path = DEFAULT_REPORTS_DIR,
) -> dict[str, tuple[list[str], list[dict[str, Any]]]]:
    """Build the database, execute SQL analyses, and export report CSV files."""
    build_database(database_path)
    reports = execute_analyses(database_path)
    export_reports(reports, output_dir)
    return reports


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the retail sales SQL analysis project.")
    parser.add_argument("--database", type=Path, default=DEFAULT_DATABASE)
    parser.add_argument("--reports-dir", type=Path, default=DEFAULT_REPORTS_DIR)
    args = parser.parse_args()

    reports = run_analysis(args.database, args.reports_dir)
    kpis = reports["overall_kpis"][1][0]
    print("Retail sales analysis completed successfully.")
    print(f"Database: {args.database}")
    print(f"Reports exported: {len(reports)}")
    print(f"Orders: {kpis['total_orders']} | Revenue: {kpis['total_revenue']:.2f} | Units sold: {kpis['units_sold']}")
    print(f"Report folder: {args.reports_dir}")


if __name__ == "__main__":
    main()
