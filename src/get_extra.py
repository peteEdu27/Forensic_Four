# src/get_extra.py - outside data for the What-If tab (FRED, no API key needed)
#
#   python -m src.get_extra   -> reports/fred_dallas.csv (one row per year)

from io import StringIO
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "fred_dallas.csv"
FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}"

# FRED series id -> our column name
SERIES = {
    "ATNHPIUS19124Q": "home_price_index",     # Dallas-Plano-Irving, quarterly, 1995 Q1 = 100
    "TXDALL3URN": "county_unemployment",      # Dallas County, monthly, percent
}


def fetch(series_id: str) -> pd.Series:
    resp = requests.get(FRED_CSV.format(series_id), timeout=60)
    resp.raise_for_status()
    df = pd.read_csv(StringIO(resp.text), parse_dates=["observation_date"])
    values = pd.to_numeric(df[series_id], errors="coerce")       # FRED leaves gaps blank
    by_year = values.groupby(df["observation_date"].dt.year).agg(["mean", "count"])
    # a partial year (or one with a blank month) would bias the annual mean
    return by_year.loc[by_year["count"] == by_year["count"].max(), "mean"]


def main() -> None:
    raw = {col: fetch(sid) for sid, col in SERIES.items()}
    table = pd.DataFrame(raw).rename_axis("year").reset_index()
    OUT.parent.mkdir(exist_ok=True)
    table.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(table)} years, "
          f"{int(table.year.min())}-{int(table.year.max())}")


if __name__ == "__main__":
    main()
