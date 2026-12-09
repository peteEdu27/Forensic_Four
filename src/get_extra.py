# src/get_extra.py - outside data for the What-If tab (FRED + CDC, no API key needed)
#
#   python -m src.get_extra   -> reports/fred_dallas.csv (one row per year)

import io
import zipfile
import xml.etree.ElementTree as ET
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
    "MHITX48113A052NCEN": "median_income",   # Dallas County median household income, annual
    "TXALCOTAX": "liquor_tax",               # Texas alcohol tax collections, annual (thousands $)
}

CDC_DIVORCE_URL = ("https://cdc.gov/nchs/data/dvs/marriage-divorce/"
                   "state-divorce-rates-90-95-00-24.xlsx")


def fetch(series_id: str) -> pd.Series:
    resp = requests.get(FRED_CSV.format(series_id), timeout=60)
    resp.raise_for_status()
    df = pd.read_csv(StringIO(resp.text), parse_dates=["observation_date"])
    values = pd.to_numeric(df[series_id], errors="coerce")
    by_year = values.groupby(df["observation_date"].dt.year).agg(["mean", "count"])
    return by_year.loc[by_year["count"] == by_year["count"].max(), "mean"]


def fetch_texas_divorce() -> pd.DataFrame:
    """Parse CDC state divorce rates Excel file without openpyxl.
    Returns DataFrame with columns [year, divorce_rate]."""
    resp = requests.get(CDC_DIVORCE_URL, timeout=60)
    resp.raise_for_status()
    z = zipfile.ZipFile(io.BytesIO(resp.content))
    sheet = z.read("xl/worksheets/sheet1.xml").decode()
    shared_xml = z.read("xl/sharedStrings.xml").decode()
    ns = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}

    stree = ET.fromstring(shared_xml)
    shared = [t.text or "" for t in stree.findall(".//x:t", ns)]

    def row_vals(row):
        vals = []
        for c in row.findall("x:c", ns):
            t = c.get("t")
            v = c.find("x:v", ns)
            if v is None:
                vals.append(None)
            elif t == "s":
                vals.append(shared[int(v.text)])
            else:
                vals.append(v.text)
        return vals

    rows = ET.fromstring(sheet).findall(".//x:row", ns)
    all_rows = [row_vals(r) for r in rows]

    # find the year header row: starts with "" and contains "2024" and "1990"
    years = None
    for vals in all_rows:
        if vals and vals[0] is None and "2024" in vals and "1990" in vals:
            years = [int(v) for v in vals if v and str(v).strip().isdigit()]
            break

    # find Texas data row
    texas = None
    for vals in all_rows:
        if vals and vals[0] == "Texas":
            texas = vals[1:]  # drop state name column
            break

    if years is None or texas is None:
        return pd.DataFrame({"year": pd.Series(dtype=int),
                             "divorce_rate": pd.Series(dtype=float)})

    pairs = [(yr, float(v)) for yr, v in zip(years, texas) if v is not None]
    return pd.DataFrame(pairs, columns=["year", "divorce_rate"])


def main() -> None:
    raw = {col: fetch(sid) for sid, col in SERIES.items()}
    table = pd.DataFrame(raw).rename_axis("year").reset_index()

    divorce = fetch_texas_divorce()
    table = table.merge(divorce, on="year", how="outer").sort_values("year")

    OUT.parent.mkdir(exist_ok=True)
    table.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(table)} years, "
          f"{int(table.year.min())}-{int(table.year.max())}")
    print(table[["year", "liquor_tax", "divorce_rate"]].dropna().tail(10).to_string())


if __name__ == "__main__":
    main()
