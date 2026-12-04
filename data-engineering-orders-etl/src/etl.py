"""Extract, validate, transform, and load retail order CSV data."""
from __future__ import annotations

import csv
import json
import logging
import sqlite3
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "orders.csv"
OUTPUT_DIR = ROOT / "data" / "output"
DB_FILE = OUTPUT_DIR / "warehouse.db"
REJECT_FILE = OUTPUT_DIR / "rejected_orders.csv"
SUMMARY_FILE = OUTPUT_DIR / "etl_summary.json"
FIELDS = ["order_id", "order_date", "customer_id", "customer_name",
          "product_id", "product_name", "quantity", "unit_price"]

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def validate(row: dict[str, str]) -> str | None:
    """Return a rejection reason, or None when the row is valid."""
    if any(not (row.get(field) or "").strip() for field in FIELDS):
        return "missing_required_value"
    try:
        date.fromisoformat(row["order_date"])
    except ValueError:
        return "invalid_order_date"
    try:
        quantity = int(row["quantity"])
        price = float(row["unit_price"])
    except ValueError:
        return "quantity_or_price_not_numeric"
    if quantity <= 0 or price < 0:
        return "quantity_must_be_positive_and_price_non_negative"
    return None


def run_etl(source: Path = RAW_FILE, database: Path = DB_FILE) -> dict:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    accepted, rejected, seen = [], [], set()
    source_count = 0
    with source.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            source_count += 1
            reason = validate(row)
            if reason:
                rejected.append({**row, "rejection_reason": reason})
            elif row["order_id"] in seen:
                rejected.append({**row, "rejection_reason": "duplicate_order_id"})
            else:
                seen.add(row["order_id"])
                row["quantity"] = int(row["quantity"])
                row["unit_price"] = float(row["unit_price"])
                accepted.append(row)

    with sqlite3.connect(database) as conn:
        conn.executescript("""
            PRAGMA foreign_keys = ON;
            CREATE TABLE IF NOT EXISTS customers (
                customer_id TEXT PRIMARY KEY, customer_name TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS products (
                product_id TEXT PRIMARY KEY, product_name TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY, order_date TEXT NOT NULL,
                customer_id TEXT NOT NULL REFERENCES customers(customer_id),
                product_id TEXT NOT NULL REFERENCES products(product_id),
                quantity INTEGER NOT NULL CHECK(quantity > 0),
                unit_price REAL NOT NULL CHECK(unit_price >= 0)
            );
            DELETE FROM orders;
            DELETE FROM customers;
            DELETE FROM products;
        """)
        conn.executemany("INSERT INTO customers VALUES (?, ?)",
                         sorted({(r["customer_id"], r["customer_name"]) for r in accepted}))
        conn.executemany("INSERT INTO products VALUES (?, ?)",
                         sorted({(r["product_id"], r["product_name"]) for r in accepted}))
        conn.executemany(
            "INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)",
            [(r["order_id"], r["order_date"], r["customer_id"], r["product_id"],
              r["quantity"], r["unit_price"]) for r in accepted],
        )
        revenue = conn.execute(
            "SELECT ROUND(COALESCE(SUM(quantity * unit_price), 0), 2) FROM orders"
        ).fetchone()[0]

    if rejected:
        with REJECT_FILE.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS + ["rejection_reason"])
            writer.writeheader()
            writer.writerows(rejected)
    else:
        REJECT_FILE.unlink(missing_ok=True)

    summary = {
        "source_rows": source_count,
        "loaded_orders": len(accepted),
        "rejected_rows": len(rejected),
        "duplicate_rows_skipped": sum(r["rejection_reason"] == "duplicate_order_id" for r in rejected),
        "total_revenue": revenue,
        "warehouse": str(database),
    }
    SUMMARY_FILE.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    logger.info("ETL complete: %s", summary)
    return summary


if __name__ == "__main__":
    run_etl()
