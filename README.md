# Supermarket Sales Analysis

Analysis of 1,000 supermarket invoices (Jan-Mar 2019, 3 branches) in **SQL**, **Python (pandas)** and an **Excel dashboard**. Every figure was produced in both SQL and Python and matches.

## Project structure

| Folder | Contents |
|---|---|
| `data/` | Cleaned dataset (CSV) |
| `sql/` | `supermarket_analysis.sql`: data checks, KPIs, branch, weekday, hour, customer and payment analysis |
| `python/` | `supermarket_analysis.py`: the same analysis in pandas, plus charts |
| `outputs/` | Charts and summary tables produced by the Python script |
| *(repo root)* | Original Excel workbook, filtered transactions CSV, dashboard (PDF and JPEG) and the written report (Word) |

## How to run

```bash
pip install pandas matplotlib
python run_sql.py                         # runs the SQL file on the CSV (SQLite)
python python/supermarket_analysis.py     # prints findings, saves charts to outputs/
python python/build_dashboard.py          # rebuilds the dashboard (JPEG and PDF)
```

## Key findings

- **Data quality:** 1,000 unique invoices, 0 missing values, and price x quantity + 5% tax reconciles to the invoice total on every row.
- **"Gross income" is not profit.** It equals the 5% tax field on all 1,000 rows, so this analysis reports **sales (322,967 in source units)**, not profit.
- **Timing matters more than product mix.** Saturday averages 37% more sales per day than Monday, and 19:00-19:59 is the busiest hour (12.3% of sales).
- **Branch B (Mandalay) has a service gap:** 17.8% of invoices are rated below 5, against 12.8% at Branch C.
- Product lines, payment methods and customer types all sit within a narrow range (15-17% shares), so they are weak levers.

![Dashboard](supermarket_sales_dashboard.jpeg)

## Recommendations

- Add staff on Saturdays and around 19:00.
- Test a Monday promotion.
- Review service quality at Branch B.
- Confirm the real profit definition before reporting any margin.

## Tools
Python (pandas, matplotlib), SQL (SQLite: CTEs, window functions, CASE), Excel dashboard.

*Author: Bella Glory Ugochukwu*
