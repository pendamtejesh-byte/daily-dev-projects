# CSV Quality Checker

A beginner-friendly Python command-line tool that profiles a CSV file and reports common data-quality issues.

## Features
- Shows row and column counts, column names, inferred data types, and missing-value counts.
- Detects duplicate rows.
- Reports distinct-value counts for each column.
- Exports a machine-readable JSON report.
- Includes sample data and automated tests.

## Tech stack
- Python 3.10+
- pandas

## Project structure
```text
python-csv-quality-checker/
├── data/
│   └── sample_customers.csv
├── reports/
│   └── .gitkeep
├── src/
│   └── csv_quality.py
├── tests/
│   └── test_csv_quality.py
├── requirements.txt
└── README.md
```

## Setup
```bash
python -m venv .venv
```

Activate the environment:

**Windows**
```bash
.venv\\Scripts\\activate
```

**macOS/Linux**
```bash
source .venv/bin/activate
```

Install dependencies:
```bash
pip install -r requirements.txt
```

## Run
From the project root:
```bash
python src/csv_quality.py data/sample_customers.csv --output reports/sample_report.json
```

The terminal displays a readable summary and the JSON report is saved to `reports/sample_report.json`.

## Example findings from the sample file
- 8 rows and 5 columns
- 1 duplicate row
- Missing values in `age` and `city`
- A JSON report with per-column type, missing count, and unique count

## Run tests
```bash
python -m unittest discover -s tests -v
```

## Why this project matters
Data teams often receive CSV files from different systems. This tool provides a quick first check before analysis or loading data into a database.

## Possible improvements
- Add configurable validation rules (for example, email format checks).
- Support Excel files.
- Add HTML reports and visualizations.
- Add a CI workflow with GitHub Actions.

## Author
Created as a portfolio project for a Computer Engineering fresher.
