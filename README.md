# Data Analytics Portfolio: Bella Glory Ugochukwu

Two projects, each analysed twice: once in **SQL** and once in **Python (pandas)**, so every number can be cross-checked.

| Project | Data | SQL | Python |
|---|---|---|---|
| Supermarket sales analysis | 1,000 invoices, 3 branches, Jan-Mar 2019 | `sql/supermarket_analysis.sql` | `python/supermarket_analysis.py` |
| Cardiac patient analysis | 1,319 patient records, 9 variables | `sql/medical_analysis.sql` | `python/medical_analysis.py` |

An Excel dashboard for the supermarket project is in `dashboard/supermarket_sales_dashboard.pdf`.

## How to run

```bash
pip install pandas matplotlib openpyxl
python run_sql.py                          # loads the CSVs into SQLite and runs both .sql files
python python/supermarket_analysis.py      # prints findings, saves charts to outputs/
python python/medical_analysis.py
```

## Supermarket sales: key findings

- **Data quality:** 1,000 unique invoices, 0 missing values, and price x quantity + 5% tax reconciles to the invoice total on every row.
- **The "gross income" column is not profit.** It equals the 5% tax field on all 1,000 rows, so this analysis reports sales only and does not claim profit.
- **Timing matters more than product mix.** Saturday averages 37% more sales per day than Monday, and 19:00-19:59 is the busiest hour (12.3% of sales).
- **Branch B (Mandalay) has a service gap:** 17.8% of its invoices are rated below 5, against 12.8% at Branch C.
- Product lines, payment methods and customer types all sit within a narrow range (15-17% shares), so they are weak levers.

**Recommendations:** staff up for Saturday and the 19:00 peak; review service at Branch B; test a Monday promotion; confirm the real profit definition before any margin reporting.

## Cardiac patient dataset: key findings

- 1,319 records, 0 missing, 0 duplicates, but **4 implausible vital signs remained** (three heart rates of 1,111 bpm and one systolic pressure of 42). They are flagged and excluded from the heart-rate and blood-pressure averages.
- 61.4% of patients (810) are positive. The share rises with age: 38.8% under 40, 77.1% at 70 and over. It is higher in men (64.7%) than in women (55.0%).
- Average troponin is about 22x higher, and CK-MB about 9x higher, in positive cases.
- A simple rule (troponin > 0.014 or CK-MB > 5) flags 99.4% of positive cases and clears 93.9% of negatives.

**Limits:** this is a descriptive analysis of one dataset, not a clinical tool. The positive rate is far above any general population, so the sample is not representative. The result label is probably defined partly from these cardiac markers, so the marker rule's accuracy is partly circular.

## Tools
Python (pandas, matplotlib), SQL (SQLite: CTEs, window functions, CASE), Excel (Pivot Tables, dashboards).
