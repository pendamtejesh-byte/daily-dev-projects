# Python Sales Performance Analysis

A beginner-friendly data analysis project that turns raw retail order data into useful business insights using **Python, pandas, and Matplotlib**.

## Business questions
- What is the total revenue and average order value?
- How do sales change month by month?
- Which product category generates the most revenue?
- Which region contributes the most sales?

## Project structure
```
python-sales-performance-analysis/
├── data/sales.csv
├── reports/
│   ├── category_sales.csv
│   └── monthly_sales.csv
├── src/
│   ├── __init__.py
│   └── analyze_sales.py
├── tests/
│   └── test_analysis.py
├── .gitignore
├── requirements.txt
└── README.md
```

## Requirements
Python 3.9+, pandas, and matplotlib.

## Setup
```bash
python -m venv .venv
```
Activate it (Windows: `.venv\\Scripts\\activate`; macOS/Linux: `source .venv/bin/activate`), then:
```bash
pip install -r requirements.txt
```

## Run
From this project directory:
```bash
python -m src.analyze_sales
python -m unittest discover -s tests -v
```
The script reads `data/sales.csv`, prints key metrics, and writes monthly/category CSV reports plus `reports/monthly_revenue.png`.

## Sample findings
The included fictional dataset contains 12 orders:
- Total revenue: **₹26,500**
- Orders: **12**
- Average order value: **₹2,208.33**
- Highest-revenue category: **Electronics (₹12,700)**

These figures are illustrative, not real business results.

## Skills demonstrated
CSV loading, validation, date handling, pandas aggregation, visualization, modular Python, and unit testing.

## Possible improvements
Add a larger real-world dataset, customer-level metrics, interactive filters, or a Streamlit dashboard.
