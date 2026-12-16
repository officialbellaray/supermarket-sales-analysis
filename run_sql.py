"""Load the CSV into SQLite and run the SQL analysis script.

Usage:  python run_sql.py
Prints every query result so you can check it against the Python analysis.
"""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent


def run_script(conn, sql_path):
    """Run a .sql file statement by statement and print each SELECT result."""
    text = sql_path.read_text(encoding="utf-8")
    # drop comment-only lines, then split on semicolons
    cleaned = "\n".join(l for l in text.splitlines() if not l.strip().startswith("--"))
    for stmt in (s.strip() for s in cleaned.split(";")):
        if not stmt:
            continue
        cur = conn.execute(stmt)
        if cur.description:  # a SELECT
            cols = [d[0] for d in cur.description]
            print(pd.DataFrame(cur.fetchall(), columns=cols).to_string(index=False))
            print()


def main():
    conn = sqlite3.connect(":memory:")
    pd.read_csv(ROOT / "data/supermarket_sales_clean.csv", dtype=str).to_sql("sales_raw", conn, index=False)

    for name in ("supermarket_analysis.sql",):
        print("=" * 70, f"\n{name}\n" + "=" * 70)
        run_script(conn, ROOT / "sql" / name)


if __name__ == "__main__":
    main()