"""Builds the one-page dashboard (JPEG and PDF) from the cleaned data."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "supermarket_sales_clean.csv", parse_dates=["Date"])
INK, MUTED, GRID, BG = "#14213d", "#5f6b7a", "#e6e9ee", "#f3f5f8"
BLUE, PALE = "#2a78d6", "#b7d3f2"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK})

fig = plt.figure(figsize=(16, 11), facecolor=BG)
def card(x, y, w, h):
    fig.add_artist(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.006",
                   transform=fig.transFigure, fc="white", ec=GRID, zorder=-1))
def title(x, y, text, sub):
    fig.text(x, y, text, size=13, weight="bold")
    fig.text(x, y - .021, sub, size=9.5, color=MUTED)

fig.text(.03, .955, "Supermarket Sales Performance", size=25, weight="bold")
fig.text(.03, .928, "3 branches  |  January to March 2019  |  Sales include 5% tax, currency not specified in source",
         size=11, color=MUTED)

total, n = df["Total"].sum(), len(df)
kpis = [("TOTAL SALES", f"{total:,.0f}"), ("INVOICES", f"{n:,}"),
        ("UNITS SOLD", f"{df['Quantity'].sum():,}"), ("AVERAGE BASKET", f"{total/n:,.2f}"),
        ("AVERAGE RATING", f"{df['Rating'].mean():.2f} / 10")]
for i, (label, value) in enumerate(kpis):
    x = .03 + i * .19
    card(x, .815, .18, .09)
    fig.text(x + .012, .878, label, size=9.5, color=MUTED)
    fig.text(x + .012, .835, value, size=23, weight="bold")

def axes(rect):
    ax = fig.add_axes(rect)
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(length=0, labelsize=9.5, colors=MUTED)
    return ax
def columns(rect, labels, values, fmt, top):
    ax = axes(rect)
    bars = ax.bar(labels, values, color=[BLUE if v == max(values) else PALE for v in values], width=.68)
    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width()/2, v, fmt(v), ha="center", va="bottom", size=9)
    ax.set_yticks([]); ax.set_ylim(0, max(values) * top)
def hbars(rect, s, labels, mark):
    ax = axes(rect)
    ax.barh(labels, s, color=[BLUE if i == mark else PALE for i in range(len(s))], height=.62)
    for i, v in enumerate(s):
        ax.text(v, i, f"  {v:,.0f}" if v > 100 else f"  {v:.1f}%", va="center", size=9.5)
    ax.set_xticks([]); ax.set_xlim(0, max(s) * 1.18); ax.invert_yaxis()

card(.03, .50, .46, .29); card(.51, .50, .46, .29)
daily = df.groupby("Date")["Total"].sum()
wd = daily.groupby(daily.index.day_name()).mean().reindex(
    ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"])
title(.045, .76, "Saturday is the strongest day", "Average sales per trading day")
columns([.045, .53, .43, .17], [d[:3] for d in wd.index], list(wd), lambda v: f"{v:,.0f}", 1.15)

hr = df.groupby(pd.to_datetime(df["Time"], format="%H:%M:%S").dt.hour)["Total"].sum()
title(.525, .76, "Demand peaks at 19:00", "Total sales by hour of day")
columns([.525, .53, .43, .17], [f"{h}:00" for h in hr.index], list(hr), lambda v: f"{v/1000:.1f}k", 1.15)

for x in (.03, .345, .66): card(x, .17, .31, .305)
pl = df.groupby("Product line")["Total"].sum().sort_values(ascending=False)
title(.045, .445, "Product lines are closely matched", "Total sales")
hbars([.15, .19, .175, .20], pl, list(pl.index), 0)

br = df.groupby("Branch").agg(sales=("Total","sum"), city=("City","first"))
low = df["Rating"].lt(5).groupby(df["Branch"]).mean() * 100
names = [f"{b}  {br.city[b]}" for b in br.index]
title(.36, .445, "Branch sales", "Total sales")
hbars([.43, .325, .21, .085], br.sales, names, list(br.sales).index(br.sales.max()))
fig.text(.36, .295, "Share of invoices rated below 5", size=10, weight="bold")
hbars([.43, .185, .21, .095], low, names, list(low).index(low.max()))

title(.675, .445, "Who buys and how they pay", "Share of total sales")
for col, rect, y in (("Customer type", [.745, .32, .2, .065], .395), ("Payment", [.745, .185, .2, .095], .29)):
    s = df.groupby(col)["Total"].sum().sort_values(ascending=False) / total * 100
    fig.text(.675, y, col, size=10, weight="bold")
    hbars(rect, s, list(s.index), 0)

card(.03, .03, .94, .115)
fig.text(.045, .115, "Recommended actions", size=13, weight="bold")
for x, head, body in (
    (.045, "1. Staff for the peaks", "Add cover on Saturdays and around 19:00."),
    (.36, "2. Lift Monday sales", "Test a Monday promotion and measure the change."),
    (.675, "3. Review Branch B service", "It has the highest share of low ratings.")):
    fig.text(x, .082, head, size=11, weight="bold", color="#1c5cab")
    fig.text(x, .055, body, size=10)
fig.text(.03, .01, "Profit is not shown: the source 'gross income' field equals the 5% tax. Analyst: Bella Glory Ugochukwu",
         size=9, color=MUTED)

for ext in ("jpeg", "pdf"):
    fig.savefig(ROOT / f"supermarket_sales_dashboard.{ext}", dpi=150, facecolor=BG)
