"""Supermarket sales analysis (Python / pandas).

Author: Bella Glory Ugochukwu
Data:   data/supermarket_sales_clean.csv  (1,000 invoices, Jan-Mar 2019, 3 branches)
Run:    python python/supermarket_analysis.py
Output: printed findings + charts and CSV summaries saved in /outputs
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------- 1. LOAD
df = pd.read_csv(ROOT / "data/supermarket_sales_clean.csv", parse_dates=["Date"])
df["Hour"] = pd.to_datetime(df["Time"], format="%H:%M:%S").dt.hour
df["Weekday"] = df["Date"].dt.day_name()

# ------------------------------------------------------- 2. QUALITY CHECKS
checks = {
    "rows": len(df),
    "duplicate invoice IDs": int(df["Invoice ID"].duplicated().sum()),
    "missing values": int(df.isna().sum().sum()),
    "price x quantity != cogs": int(((df["Unit price"] * df["Quantity"] - df["cogs"]).abs() > 0.01).sum()),
    "cogs + tax != total": int(((df["cogs"] + df["Tax 5%"] - df["Total"]).abs() > 0.01).sum()),
    "gross income == tax (rows)": int(((df["gross income"] - df["Tax 5%"]).abs() < 1e-4).sum()),
}
print("DATA QUALITY CHECKS")
for k, v in checks.items():
    print(f"  {k:<28} {v}")
print("\n  NOTE: 'gross income' equals the 5% tax field on every row, so it is NOT a")
print("  verified profit figure. This analysis reports SALES, not profit.\n")

# ------------------------------------------------------------- 3. KPIs
kpi = {
    "Invoices": len(df),
    "Total sales": round(df["Total"].sum(), 2),
    "Units sold": int(df["Quantity"].sum()),
    "Average ticket": round(df["Total"].mean(), 2),
    "Average rating": round(df["Rating"].mean(), 2),
}
print("KPIs:", {k: float(v) for k, v in kpi.items()}, "\n")


def share(series):
    return (100 * series / series.sum()).round(1)


# ----------------------------------------------------- 4. BREAKDOWNS
by_line = df.groupby("Product line").agg(sales=("Total", "sum"), invoices=("Invoice ID", "count"),
                                         rating=("Rating", "mean")).sort_values("sales", ascending=False)
by_line["pct_of_sales"] = share(by_line["sales"])

by_branch = df.groupby(["Branch", "City"]).agg(sales=("Total", "sum"), invoices=("Invoice ID", "count"),
                                               avg_ticket=("Total", "mean"), rating=("Rating", "mean"))
by_branch["pct_of_sales"] = share(by_branch["sales"])
by_branch["pct_low_rated"] = (df.assign(low=df["Rating"] < 5).groupby(["Branch", "City"])["low"].mean() * 100).round(1)

# average sales per calendar occurrence of each weekday (days with no sales would count as zero)
daily = df.groupby("Date")["Total"].sum()
all_days = pd.date_range(df["Date"].min(), df["Date"].max())
daily = daily.reindex(all_days, fill_value=0)
weekday = daily.groupby(daily.index.day_name()).mean().sort_values(ascending=False)

by_hour = df.groupby("Hour")["Total"].sum()
by_hour_pct = share(by_hour)
by_payment = share(df.groupby("Payment")["Total"].sum())
by_customer = df.groupby("Customer type").agg(sales=("Total", "sum"), avg_ticket=("Total", "mean"),
                                              rating=("Rating", "mean"))

for title, table in [("SALES BY PRODUCT LINE", by_line), ("BRANCHES", by_branch),
                     ("AVG SALES PER DAY OF WEEK", weekday.round(0)),
                     ("PEAK HOURS (% of sales)", by_hour_pct.sort_values(ascending=False).head(4)),
                     ("PAYMENT MIX (% of sales)", by_payment), ("CUSTOMER TYPE", by_customer)]:
    print(title)
    print(table.round(2).to_string(), "\n")

# ------------------------------------------------- 5. BUSINESS FINDINGS
best_day, worst_day = weekday.index[0], weekday.index[-1]
gap = 100 * (weekday.iloc[0] / weekday.iloc[-1] - 1)
peak_hour = by_hour.idxmax()
weak_branch = by_branch["pct_low_rated"].idxmax()
print("KEY FINDINGS")
print(f"  1. {best_day} is the strongest day and {worst_day} the weakest: {gap:.0f}% more sales per day.")
print(f"  2. {peak_hour}:00-{peak_hour}:59 is the busiest hour ({by_hour_pct[peak_hour]}% of sales).")
print(f"  3. Branch {weak_branch[0]} ({weak_branch[1]}) has the most low-rated invoices "
      f"({by_branch['pct_low_rated'].max()}% rated below 5).")
print(f"  4. {by_line.index[-1]} is the lowest product line ({by_line['pct_of_sales'].iloc[-1]}% of sales).")
print("  5. Product lines, payment types and customer types are all within a narrow range,")
print("     so the real levers are timing (weekday/hour) and branch service quality.\n")

# ------------------------------------------------------------ 6. CHARTS
plt.style.use("seaborn-v0_8-whitegrid")
fig, axes = plt.subplots(2, 2, figsize=(13, 8))

by_line["sales"].sort_values().plot.barh(ax=axes[0, 0], color="#2E5E9E")
axes[0, 0].set_title("Sales by product line")

order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
weekday.reindex(order).plot.bar(ax=axes[0, 1], color="#2E5E9E", rot=0)
axes[0, 1].set_title("Average sales per day of week")

by_hour.plot.bar(ax=axes[1, 0], color="#2E5E9E", rot=0)
axes[1, 0].set_title("Sales by hour of day")
axes[1, 0].set_xlabel("Hour")

low = by_branch.reset_index().set_index("Branch")["pct_low_rated"]
low.plot.bar(ax=axes[1, 1], color="#C0504D", rot=0)
axes[1, 1].set_title("% of invoices rated below 5, by branch")

fig.suptitle("Supermarket sales, Jan-Mar 2019 (source units, currency not specified)", fontsize=13)
fig.tight_layout()
fig.savefig(OUT / "supermarket_overview.png", dpi=150)

by_line.round(2).to_csv(OUT / "supermarket_by_product_line.csv")
by_branch.round(2).to_csv(OUT / "supermarket_by_branch.csv")
print("Saved charts and tables to", OUT)
