# End-to-End E-commerce Analytics Pipeline

An advanced portfolio project that ingests raw e-commerce CSV data, validates it, transforms it, loads it into a SQLite warehouse, and produces business KPI reports.

## What problem does it solve?
A business receives customer, product, and order files from different systems. This pipeline turns those raw files into clean, structured, queryable data and produces a repeatable sales report.

## Architecture
```
Raw CSV files
    |
    v
Ingestion + schema validation
    |
    v
Cleaning + transformation (Pandas)
    |
    v
SQLite analytics warehouse
    |
    +----> SQL analytics
    |
    +----> JSON KPI report
```

## Features
- Validates required columns and rejects invalid records.
- Checks duplicate IDs, missing values, invalid quantities, prices, and unknown foreign keys.
- Builds clean customer, product, and order tables.
- Loads data into SQLite with primary keys and foreign keys.
- Generates revenue, order count, average order value, and category performance KPIs.
- Writes a structured JSON report and a pipeline log.
- Includes automated tests.

## Tech stack
Python 3.10+, Pandas, SQLite, pytest.

## Project structure
```
ecommerce-analytics-pipeline/
├── data/raw/
│   ├── customers.csv
│   ├── products.csv
│   └── orders.csv
├── reports/
├── src/
│   ├── __init__.py
│   └── pipeline.py
├── tests/
│   └── test_pipeline.py
├── .gitignore
├── Dockerfile
├── requirements.txt
└── README.md
```

## Run locally
1. Install Python 3.10 or newer.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`
4. Run: `python -m src.pipeline`
5. The database is created at `reports/ecommerce_warehouse.db`; KPI output is written to `reports/kpi_report.json`.

## Run tests
`pytest -q`

## Run with Docker
`docker build -t ecommerce-analytics-pipeline .`
`docker run --rm -v "$(pwd)/reports:/app/reports" ecommerce-analytics-pipeline`

## Example business questions
- What is total revenue and average order value?
- Which product categories generate the most revenue?
- Which customers have the highest lifetime spend?
- How does revenue change month by month?

## Data and limitations
The CSV files contain fictional sample data created for this project. Revenue is calculated as quantity multiplied by unit price; costs, returns, tax, and shipping are not modeled. This is a learning portfolio project, not a production deployment.

## Interview explanation
"I built an end-to-end ETL pipeline. It ingests raw e-commerce CSV files, validates data quality, transforms and loads the data into a relational warehouse, then generates business KPIs using SQL. I also added automated tests, logging, and Docker support."
