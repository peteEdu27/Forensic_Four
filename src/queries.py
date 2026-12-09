"""Week 11: three questions against data/case.db.
Run (after python -m src.fetch_city): python -m src.queries"""
import sqlite3, pandas as pd
from pathlib import Path

DB = Path("data/case.db")

Q1 = """SELECT servyr AS year, COUNT(*) AS murders
        FROM incidents WHERE servyr BETWEEN 2014 AND 2026
        GROUP BY servyr ORDER BY servyr"""

Q2 = """SELECT beat, COUNT(*) AS n FROM incidents
        WHERE beat IS NOT NULL GROUP BY beat ORDER BY n DESC LIMIT 5"""

# our squad's slice: murders on a residential premise
Q3 = """SELECT ROUND(100.0 * SUM(premise LIKE '%RESIDENCE%') / COUNT(*), 1) AS pct_residence
        FROM incidents"""


def top_beats(db=DB) -> pd.DataFrame:
    """Q2 as a function, so week 14's app can call it. Five busiest beats."""
    con = sqlite3.connect(db)
    try:
        return pd.read_sql(Q2, con)
    finally:
        con.close()


def murders_by_year(db=DB) -> pd.DataFrame:
    """Q1 as a function, for the app's Data Cleaning tab: year, murders."""
    con = sqlite3.connect(db)
    try:
        return pd.read_sql(Q1, con)
    finally:
        con.close()


# Aggregate exports, committed so the app runs without the gitignored case.db
CITY_BY_YEAR_FILE = Path("reports/city_by_year.csv")
TOP_BEATS_FILE = Path("reports/top_beats.csv")


def main():
    con = sqlite3.connect(DB)
    for q in (Q1, Q2, Q3):
        print(pd.read_sql(q, con), "\n")
    con.close()
    murders_by_year().astype({"year": int}).to_csv(CITY_BY_YEAR_FILE, index=False)
    top_beats().to_csv(TOP_BEATS_FILE, index=False)
    print(f"wrote {CITY_BY_YEAR_FILE} and {TOP_BEATS_FILE}")


if __name__ == "__main__":
    main()
