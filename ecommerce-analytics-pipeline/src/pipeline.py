"""End-to-end e-commerce ETL pipeline: CSV -> validation -> SQLite -> KPI report."""
from __future__ import annotations

import json
import logging
import sqlite3
from pathlib import Path
from typing import Dict

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "raw"
REPORT_DIR = ROOT / "reports"
DB_PATH = REPORT_DIR / "ecommerce_warehouse.db"
REPORT_PATH = REPORT_DIR / "kpi_report.json"
LOG_PATH = REPORT_DIR / "pipeline.log"

logging.basicConfig(
    filename=LOG_PATH,
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = {
    "customers": {"customer_id", "customer_name", "city"},
    "products": {"product_id", "product_name", "category", "unit_price"},
    "orders": {"order_id", "customer_id", "product_id", "order_date", "quantity"},
}


def read_csv(name: str) -> pd.DataFrame:
    """Read one source file and verify its expected columns."""
    path = DATA_DIR / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(f"Required input file not found: {path}")
    frame = pd.read_csv(path)
    missing = REQUIRED_COLUMNS[name] - set(frame.columns)
    if missing:
        raise ValueError(f"{name}.csv is missing columns: {sorted(missing)}")
    logger.info("Read %s rows from %s", len(frame), path.name)
    return frame


def load_and_validate() -> Dict[str, pd.DataFrame]:
    """Load source files and reject invalid records with clear errors."""
    customers = read_csv("customers")
    products = read_csv("products")
    orders = read_csv("orders")

    for name, frame, key in [
        ("customers", customers, "customer_id"),
        ("products", products, "product_id"),
        ("orders", orders, "order_id"),
    ]:
        if frame[key].isna().any() or frame[key].duplicated().any():
            raise ValueError(f"{name} contains missing or duplicate {key}")

    if customers[["customer_name", "city"]].isna().any().any():
        raise ValueError("customers contains missing names or cities")
    if products[["product_name", "category", "unit_price"]].isna().any().any():
        raise ValueError("products contains missing required values")
    if (products["unit_price"] < 0).any():
        raise ValueError("products contains negative unit prices")
    if orders[["customer_id", "product_id", "order_date", "quantity"]].isna().any().any():
        raise ValueError("orders contains missing required values")
    if (orders["quantity"] <= 0).any():
        raise ValueError("orders contains non-positive quantities")

    orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")
    if orders["order_date"].isna().any():
        raise ValueError("orders contains invalid order_date values")

    unknown_customers = set(orders["customer_id"]) - set(customers["customer_id"])
    unknown_products = set(orders["product_id"]) - set(products["product_id"])
    if unknown_customers or unknown_products:
        raise ValueError("orders contains customer_id or product_id not found in master data")

    orders["order_date"] = orders["order_date"].dt.strftime("%Y-%m-%d")
    logger.info("Validation completed successfully")
    return {"customers": customers, "products": products, "orders": orders}


def transform(data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Create a denormalized fact dataset for reporting."""
    fact = (
        data["orders"]
        .merge(data["customers"], on="customer_id", how="left", validate="many_to_one")
        .merge(data["products"], on="product_id", how="left", validate="many_to_one")
    )
    fact["revenue"] = fact["quantity"] * fact["unit_price"]
    fact["sales_month"] = pd.to_datetime(fact["order_date"]).dt.strftime("%Y-%m")
    if fact["revenue"].isna().any():
        raise ValueError("Transformation produced missing revenue")
    logger.info("Transformed %s order rows", len(fact))
    return fact


def load_warehouse(data: Dict[str, pd.DataFrame], fact: pd.DataFrame, db_path: Path = DB_PATH) -> None:
    """Load clean dimensions and fact table into SQLite."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as connection:
        data["customers"].to_sql("dim_customers", connection, if_exists="replace", index=False)
        data["products"].to_sql("dim_products", connection, if_exists="replace", index=False)
        fact.to_sql("fact_sales", connection, if_exists="replace", index=False)
        connection.execute("CREATE INDEX IF NOT EXISTS idx_fact_sales_month ON fact_sales(sales_month)")
        connection.execute("CREATE INDEX IF NOT EXISTS idx_fact_sales_category ON fact_sales(category)")
    logger.info("Warehouse loaded at %s", db_path)


def create_kpi_report(db_path: Path = DB_PATH, report_path: Path = REPORT_PATH) -> dict:
    """Query the warehouse and write a JSON summary."""
    with sqlite3.connect(db_path) as connection:
        row = connection.execute(
            """
            SELECT COUNT(DISTINCT order_id),
                   COALESCE(SUM(revenue), 0),
                   COALESCE(AVG(revenue), 0),
                   COALESCE(SUM(quantity), 0)
            FROM fact_sales
            """
        ).fetchone()
        category_rows = connection.execute(
            """
            SELECT category, ROUND(SUM(revenue), 2) AS revenue
            FROM fact_sales
            GROUP BY category
            ORDER BY revenue DESC
            """
        ).fetchall()
        monthly_rows = connection.execute(
            """
            SELECT sales_month, ROUND(SUM(revenue), 2) AS revenue
            FROM fact_sales
            GROUP BY sales_month
            ORDER BY sales_month
            """
        ).fetchall()

    report = {
        "total_orders": int(row[0]),
        "total_revenue": round(float(row[1]), 2),
        "average_order_value": round(float(row[2]), 2),
        "units_sold": int(row[3]),
        "revenue_by_category": [
            {"category": category, "revenue": float(revenue)}
            for category, revenue in category_rows
        ],
        "monthly_revenue": [
            {"month": month, "revenue": float(revenue)}
            for month, revenue in monthly_rows
        ],
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    logger.info("KPI report written to %s", report_path)
    return report


def run_pipeline() -> dict:
    """Run the complete ETL workflow."""
    logger.info("Pipeline started")
    data = load_and_validate()
    fact = transform(data)
    load_warehouse(data, fact)
    report = create_kpi_report()
    logger.info("Pipeline completed successfully")
    return report


if __name__ == "__main__":
    print(json.dumps(run_pipeline(), indent=2))
