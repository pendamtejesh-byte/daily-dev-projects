# Retail Orders ETL Pipeline

A beginner-friendly data engineering project that builds a small analytics warehouse from raw order CSV files.

## What it does
1. Extracts raw orders from `data/raw/orders.csv`.
2. Validates required fields, dates, quantities, and prices.
3. Transforms clean records and removes duplicate order IDs.
4. Loads customers, products, and orders into a SQLite star-style warehouse.
5. Writes rejected rows to `data/output/rejected_orders.csv` and a run summary to `data/output/etl_summary.json`.

## Project structure
```
data-engineering-orders-etl/
├── data/raw/orders.csv
├── data/output/.gitkeep
├── src/__init__.py
├── src/etl.py
├── tests/__init__.py
├── tests/test_etl.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Requirements
- Python 3.10+
- No third-party packages (uses Python standard library)

## Run
From this project directory:

```bash
python -m src.etl
python -m unittest discover -s tests -v
```

The pipeline creates `data/output/warehouse.db`, `rejected_orders.csv`, and `etl_summary.json`.

## Example input
The sample contains 8 rows, including one repeated order ID and one invalid row. The ETL keeps valid unique orders and records rejected rows separately.

## Example output
For the included sample data:
- Source rows: 8
- Loaded orders: 6
- Rejected rows: 1
- Duplicate rows skipped: 1
- Revenue: calculated from valid orders by the pipeline

## Warehouse tables
- `customers`: one row per customer
- `products`: one row per product
- `orders`: order facts linked to customer and product IDs

## Useful SQL
```sql
SELECT p.product_name, SUM(o.quantity) AS units_sold,
       ROUND(SUM(o.quantity * o.unit_price), 2) AS revenue
FROM orders o
JOIN products p ON p.product_id = o.product_id
GROUP BY p.product_name
ORDER BY revenue DESC;
```

## Learning outcomes
CSV ingestion, data validation, deduplication, ETL design, relational modeling, SQLite, logging, and automated tests.

## Commit message
`Build validated retail orders ETL pipeline with SQLite warehouse`
