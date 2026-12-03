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
├── data/
│   └── sales.csv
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
- Python 3.9+
- pandas
- matplotlib

## Setup
```bash
python -m venv .venv
```
Activate the environment, then run:
- Windows: `.venv\\Scripts\\activate`
- macOS/Linux: `source .venv/bin/activate`

Install dependencies:
```bash
pip install -r requirements.txt
```

## Run the analysis
From this project directory:
```bash
python -m src.analyze_sales
```
The script reads `data/sales.csv`, prints key metrics, and writes reports to `reports/`. It also creates `reports/monthly_revenue.png`.

## Run tests
```bash
python -m unittest discover -s tests -v
```

## Sample findings
The included sample dataset contains 12 orders. The checked-in report files show:
- Total revenue: **₹19,400**
- Orders: **12**
- Average order value: **₹1,616.67**

These are illustrative sample-data results, not real business figures.

## Skills demonstrated
CSV data loading, data cleaning, date handling, pandas aggregation, sorting, visualization, modular Python, and unit testing.

## Possible improvements
Add a larger real-world dataset, customer-level metrics, interactive filters, or a Streamlit dashboard.
