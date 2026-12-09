"""Download DART's monthly ridership from the Federal Transit Administration.
Run: python -m src.get_dart   -> data/dart_monthly.json (raw) + data/dart_ridership.csv"""
# src/get_dart.py - the What-If page's outside dataset
#
# Source: Federal Transit Administration, National Transit Database,
# "Complete Monthly Ridership (with adjustments and estimates)", dataset
# 8bui-9xvu on data.transportation.gov. DART's NTD id is 60056.
# No key needed. The raw download is cached in data/ (gitignored), like the
# other sources, so a rerun reads the cache instead of the API.
#
# What it can't tell us (also on the site): DART serves 13 cities, not just
# Dallas, and the FTA fills recent months that an agency hasn't reported yet
# with its own estimates.
import json
from pathlib import Path

import pandas as pd
import requests

URL = "https://data.transportation.gov/resource/8bui-9xvu.json"
DART_NTD_ID = "60056"
RAW = Path("data/dart_monthly.json")
OUT = Path("data/dart_ridership.csv")
PAGE = 5000


def fetch_all() -> list[dict]:
    if RAW.exists():
        print("using cache", RAW)
        return json.loads(RAW.read_text())
    rows, offset = [], 0
    while True:
        r = requests.get(URL, params={
            "$select": "ntd_id,agency,mode,tos,date,upt",
            "$where": f"ntd_id = '{DART_NTD_ID}'",
            "$order": "date,mode,tos", "$limit": PAGE, "$offset": offset,
        }, timeout=120)
        r.raise_for_status()
        page = r.json()
        rows.extend(page)
        if len(page) < PAGE:
            break
        offset += PAGE
    RAW.parent.mkdir(exist_ok=True)
    RAW.write_text(json.dumps(rows))
    print(f"saved: {RAW} ({len(rows)} rows)")
    return rows


def by_year(rows: list[dict]) -> pd.DataFrame:
    """One row per calendar year: total trips (all modes) and how many months reported.

    The file has one row per month per mode (bus, light rail, ...), so a year's
    total is the sum over every mode and month. A year with fewer than 12 months
    is the year still in progress and is flagged partial.
    """
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"])
    # upt = "unlinked passenger trips": every boarding counts, so a transfer is 2 trips
    df["upt"] = pd.to_numeric(df["upt"], errors="coerce")
    df["year"] = df["date"].dt.year
    out = df.groupby("year").agg(
        trips=("upt", "sum"),
        months=("date", "nunique"),
    ).reset_index()
    out["trips"] = out["trips"].astype("int64")
    out["partial"] = out["months"] < 12
    return out


def main() -> None:
    per_year = by_year(fetch_all())
    per_year.to_csv(OUT, index=False)
    print(per_year.to_string(index=False))
    print(f"saved: {OUT}")


if __name__ == "__main__":
    main()
