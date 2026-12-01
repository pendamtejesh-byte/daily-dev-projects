# SQL Retail Sales Analysis

A beginner-to-intermediate SQL portfolio project that analyzes a small retail store's sales, customers, and product performance using SQLite.

## Why this project matters
Retail teams use sales analysis to understand which products generate revenue, which customers purchase most often, and how sales change over time. This project demonstrates how to answer those questions with SQL.

## Business questions answered
1. What is the total revenue and number of orders?
2. Which products generate the most revenue?
3. Which categories perform best?
4. Who are the highest-value customers?
5. What is the monthly revenue trend?
6. What is the average order value?
7. Which products have not sold?

## Skills demonstrated
- Relational database design and primary/foreign keys
- SELECT, WHERE, GROUP BY, ORDER BY
- JOINs and aggregate functions
- CASE expressions and date grouping
- Common Table Expressions (CTEs)
- Business-focused data interpretation

## Project structure
```
sql-retail-sales-analysis/
├── data/
│   ├── customers.csv
│   └── orders.csv
├── sql/
│   ├── schema.sql
│   └── analysis.sql
└── README.md
```

## Run with SQLite
1. Install SQLite.
2. Open a terminal in this project folder and start SQLite:
   `sqlite3 retail_sales.db`
3. Run the schema:
   `.read sql/schema.sql`
4. Import the sample data:
   `.mode csv`
   `.import --skip 1 data/customers.csv customers`
   `.import --skip 1 data/orders.csv orders`
5. Run the analysis:
   `.read sql/analysis.sql`

If your SQLite version does not support `.import --skip 1`, use `.import data/customers.csv customers` and `.import data/orders.csv orders` after creating empty tables without headers, or use a newer SQLite CLI.

## Important note
The included dataset is fictional and created for learning and demonstration. It does not represent a real company.

## Portfolio talking point
"I designed a small retail database and wrote SQL queries to analyze revenue, product performance, customer value, and monthly trends. The goal was to turn raw transaction data into useful business insights."
