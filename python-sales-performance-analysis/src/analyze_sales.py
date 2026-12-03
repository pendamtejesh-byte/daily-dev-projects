"""Analyze retail sales data and export business reports."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "sales.csv"
REPORT_DIR = ROOT / "reports"


def load_sales(path: Path = DATA_FILE) -> pd.DataFrame:
    """Load orders, validate required columns, and derive revenue."""
    df = pd.read_csv(path, parse_dates=["order_date"])
    required = {"order_id", "order_date", "region", "category", "quantity", "unit_price"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    if df.empty:
        raise ValueError("Sales dataset is empty.")
    if (df["quantity"] < 0).any() or (df["unit_price"] < 0).any():
        raise ValueError("Quantity and unit_price must be non-negative.")
    df["revenue"] = df["quantity"] * df["unit_price"]
    df["month"] = df["order_date"].dt.to_period("M").astype(str)
    return df


def build_reports(df: pd.DataFrame, output_dir: Path = REPORT_DIR) -> dict:
    """Create monthly and category summaries plus a revenue chart."""
    output_dir.mkdir(parents=True, exist_ok=True)
    monthly = (df.groupby("month", as_index=False)["revenue"]
               .sum().sort_values("month"))
    category = (df.groupby("category", as_index=False)["revenue"]
                .sum().sort_values("revenue", ascending=False))
    monthly.to_csv(output_dir / "monthly_sales.csv", index=False)
    category.to_csv(output_dir / "category_sales.csv", index=False)

    ax = monthly.plot(x="month", y="revenue", kind="bar", legend=False,
                      title="Monthly Revenue", ylabel="Revenue (INR)")
    ax.set_xlabel("Month")
    plt.tight_layout()
    plt.savefig(output_dir / "monthly_revenue.png", dpi=150)
    plt.close()

    return {
        "orders": int(len(df)),
        "total_revenue": float(df["revenue"].sum()),
        "average_order_value": float(df["revenue"].mean()),
        "top_category": str(category.iloc[0]["category"]),
    }


def main() -> None:
    sales = load_sales()
    metrics = build_reports(sales)
    print("SALES PERFORMANCE SUMMARY")
    print(f"Orders: {metrics['orders']}")
    print(f"Total revenue: INR {metrics['total_revenue']:,.2f}")
    print(f"Average order value: INR {metrics['average_order_value']:,.2f}")
    print(f"Top category: {metrics['top_category']}")
    print(f"Reports saved in: {REPORT_DIR}")


if __name__ == "__main__":
    main()
