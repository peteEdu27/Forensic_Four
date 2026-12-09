"""Write every number the website shows into site/data/site.json.
Run (after get_data, series, fetch_city, get_census, get_dart): python -m src.site_data"""
# src/site_data.py - the bridge between our pipeline and the static website
#
# The website (site/) is plain HTML, CSS and JavaScript. It computes nothing:
# every number on every page is read from site/data/site.json, and every value
# in that file is computed here, from the files the earlier scripts built.
# Rerun this after any input changes and the site updates with it.
#
# Three definitions, kept apart the whole way (see markdown/01_build_roadmap):
#   FBI "cleared"  = arrest OR exceptional means, counted in the year cleared
#   WaPo "solved"  = disposition "Closed by arrest" only
#   City "murder"  = offincident contains MURDER or equals HOMICIDE
#
# Aggregate analysis only. Nothing here reads, keeps or writes a victim name.
import json
import shutil
import sqlite3
import warnings
from datetime import datetime
from pathlib import Path

import pandas as pd
from scipy.stats import pearsonr
from sklearn.exceptions import ConvergenceWarning

from src import predict
from src.dashboard import complete_years, extra_cleared, headline_stats, year_span
from src.factor import LAGGED, PRIMARY, fit, lag_by_year, load_factor, merge_on_year
from src.series import PARTIAL_YEAR
from src.sources import DETAILS, INTRO, PRIVACY, SOURCES

SERIES_FILE = Path("reports/dallas_series.csv")
CITY_DB = Path("data/case.db")
CITY_RAW = Path("data/raw_incidents.json")
DART_FILE = Path("data/dart_ridership.csv")
DART_RAW = Path("data/dart_monthly.json")
CENSUS_FILE = Path("data/census_dallas.csv")
WAPO_FILE = Path("data/wapo_dallas.csv")
IMPORTANCES_FILE = Path("reports/feature_importances.csv")
MAP_FILE = Path("reports/dallas_map.html")
OUT = Path("site/data/site.json")

# the city feed starts June 1, 2014 (portal description), so 2014 is a part year
CITY_FIRST_FULL_YEAR = 2015
# 2020-2022: the pandemic moved ridership and murders at the same time
PANDEMIC_YEARS = (2020, 2021, 2022)
DIAL_RANGE = range(30, 91)



def load_series(path=SERIES_FILE) -> pd.DataFrame:
    s = pd.read_csv(path)
    s["year"] = s["year"].astype(int)
    return s


def decade(series: pd.DataFrame, first: int) -> dict:
    """Pooled clearance over ten complete years: sum cleared / sum reported."""
    d = complete_years(series)
    d = d[(d.year >= first) & (d.year < first + 10)]
    return {"years": year_span(d), "reported": int(d.reported.sum()),
            "cleared": int(d.cleared.sum()),
            "pct": round(float(d.cleared.sum() / d.reported.sum() * 100), 1)}


def fetched_on(path: Path) -> str:
    """The date a cached download was saved, YYYY-MM-DD (from the file's timestamp)."""
    return datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d")


# ============================================================
# The gap: city feed vs. FBI
# ============================================================

CITY_BY_YEAR = """
    SELECT servyr AS year,
           COUNT(*) AS city_rows,
           COUNT(DISTINCT incidentnum) AS city_incidents,
           SUM(status IN ('Clear by Arrest', 'Clear by Exceptional Arrest',
                          'Closed/Cleared')) AS city_cleared,
           SUM(nibrs_crime_category IS NULL) AS no_nibrs_category,
           -- rows labeled HOMICIDE, not MURDER: a filter on '%MURDER%' alone
           -- (the course handout's) misses them
           SUM(offincident = 'HOMICIDE') AS homicide_label
    FROM incidents GROUP BY servyr ORDER BY servyr"""


def city_by_year(db=CITY_DB) -> pd.DataFrame:
    con = sqlite3.connect(db)
    try:
        return pd.read_sql(CITY_BY_YEAR, con).astype(int)
    finally:
        con.close()


def city_offense_labels(db=CITY_DB) -> list[dict]:
    con = sqlite3.connect(db)
    try:
        df = pd.read_sql("SELECT offincident AS label, COUNT(*) AS n FROM incidents "
                         "GROUP BY offincident ORDER BY n DESC", con)
    finally:
        con.close()
    return df.to_dict("records")


def gap_table(series: pd.DataFrame, city: pd.DataFrame) -> pd.DataFrame:
    """One row per year the city feed covers, side by side with the FBI count.

    The two are NOT the same measure and we do not reconcile them. share =
    city rows / FBI murders, so 0.5 means the feed lists half the FBI count.
    """
    fbi = series[["year", "reported", "cleared"]].rename(
        columns={"reported": "fbi_murders", "cleared": "fbi_cleared"})
    g = city.merge(fbi, on="year", how="left")
    g["share"] = (g["city_rows"] / g["fbi_murders"]).round(3)
    g["note"] = ""
    g.loc[g["year"] < CITY_FIRST_FULL_YEAR, "note"] = "City feed starts June 1, 2014"
    g.loc[g["year"] == PARTIAL_YEAR, "note"] = f"FBI count for {PARTIAL_YEAR} is partial"
    g.loc[g["fbi_murders"].isna(), "note"] = "No FBI count yet; city year still open"
    return g


def gap_summary(g: pd.DataFrame) -> dict:
    """Totals over the years both sources cover in full."""
    full = g[(g["year"] >= CITY_FIRST_FULL_YEAR) & (g["year"] < PARTIAL_YEAR)]
    return {
        "years": f"{full.year.min()}–{full.year.max()}",
        "fbi_murders": int(full.fbi_murders.sum()),
        "city_rows": int(full.city_rows.sum()),
        "share": round(float(full.city_rows.sum() / full.fbi_murders.sum()), 3),
        "missing": int(full.fbi_murders.sum() - full.city_rows.sum()),
    }


# ============================================================
# What-if 1: the clearance dial (same math as the Streamlit app)
# ============================================================

def dial(series: pd.DataFrame) -> dict:
    cs = complete_years(series)
    return {
        "years": year_span(cs),
        "actual_overall_pct": round(cs.cleared.sum() / cs.reported.sum() * 100, 1),
        "extra": {str(r): int(extra_cleared(cs, r).sum()) for r in DIAL_RANGE},
    }


# ============================================================
# What-if 2: outside data (DART ridership, Census) next to the FBI series
# ============================================================

def outside_table(series, dart, census) -> pd.DataFrame:
    s = complete_years(series)[["year", "reported", "cleared", "clearance"]]
    # rows must be consecutive years for .diff() in dart_findings
    d = dart[~dart["partial"]][["year", "trips"]]
    c = census[["year", "poverty_rate", "unemployment_rate", "population"]]
    t = (s.merge(d, on="year", how="left")
          .merge(c, on="year", how="left")
          .sort_values("year"))
    # the homicide RATE: FBI murders per 100,000 residents (ACS city population;
    # no ACS before 2005 and no 2020 release, so those years have no rate)
    t["rate_per_100k"] = (t["reported"] / t["population"] * 100_000).round(1)
    return t


def correlation(df: pd.DataFrame, x: str, y: str, drop_years=()) -> dict:
    """Pearson r between two yearly columns, on the years that have both."""
    sub = df[~df["year"].isin(drop_years)].dropna(subset=[x, y])
    r, p = pearsonr(sub[x], sub[y])
    return {"r": round(float(r), 3), "p": round(float(p), 3), "n": int(len(sub)),
            "years": f"{sub.year.min()}–{sub.year.max()}",
            "dropped": [int(v) for v in drop_years]}


def dart_findings(t: pd.DataFrame) -> dict:
    both = t.dropna(subset=["trips"])
    row = both.set_index("year")
    return {
        "murders_vs_trips": correlation(t, "trips", "reported"),
        "murders_vs_trips_no_pandemic": correlation(t, "trips", "reported", PANDEMIC_YEARS),
        "clearance_vs_trips": correlation(t, "trips", "clearance"),
        "clearance_vs_trips_no_pandemic": correlation(t, "trips", "clearance",
                                                      PANDEMIC_YEARS),
        # year-over-year changes instead of levels: removes a shared long-run trend
        "change_murders_vs_change_trips": correlation(
            both.assign(d_trips=both.trips.diff(), d_murders=both.reported.diff()),
            "d_trips", "d_murders"),
        "trips_2019": int(row.loc[2019, "trips"]),
        "trips_2020": int(row.loc[2020, "trips"]),
        "trips_drop_2020_pct": round(float(
            (1 - row.loc[2020, "trips"] / row.loc[2019, "trips"]) * 100), 1),
        "murders_2019": int(row.loc[2019, "reported"]),
        "murders_2020": int(row.loc[2020, "reported"]),
    }


def factor_result() -> dict:
    """The week-12 pre-registered poverty test, refit from the same inputs."""
    merged = merge_on_year(load_series().assign(clearance_pct=lambda d: d.clearance * 100),
                           lag_by_year(load_factor(), "poverty_pct"))
    out = {}
    for key, formula in (("primary", PRIMARY), ("lag1", LAGGED)):
        m = fit(merged, formula)
        term = formula.split("~")[1].strip()
        out[key] = {"formula": formula, "coef": round(float(m.params[term]), 3),
                    "p": round(float(m.pvalues[term]), 3),
                    "r2": round(float(m.rsquared), 3), "n": int(m.nobs)}
    return out


# ============================================================
# The model (week 13), rerun with the same seed
# ============================================================

def model_result() -> dict:
    warnings.simplefilter("ignore", ConvergenceWarning)
    w = predict.load_cases()
    X, y, dropped = predict.build_features(w)
    X_tr, X_te, y_tr, y_te = predict.split(X, y)
    table = predict.score_table(predict.make_models(), X_tr, X_te, y_tr, y_te)
    imp = pd.read_csv(IMPORTANCES_FILE)
    return {
        "cases": int(len(X)), "train": int(len(X_tr)), "test": int(len(X_te)),
        "features": list(X.columns), "dropped": list(dropped),
        "unsolved_share": round(float(y.mean()), 3),
        "baseline": round(predict.baseline(y_te), 3),
        "scores": [{"model": r.model, "test": round(r.test, 3),
                    "pts_vs_baseline": round(r.pts_vs_baseline, 1)}
                   for r in table.itertuples()],
        "importances": imp.round(3).to_dict("records"),
    }


def wapo_facts(path=WAPO_FILE) -> dict:
    w = pd.read_csv(path)
    dates = pd.to_datetime(w["reported_date"].astype(str), format="%Y%m%d",
                           errors="coerce")
    return {
        "cases": int(len(w)),
        "first": dates.min().strftime("%Y-%m"), "last": dates.max().strftime("%Y-%m"),
        "unknown_age": int((w.victim_age == "Unknown").sum()),
        "unknown_sex": int((w.victim_sex == "Unknown").sum()),
        "unknown_race": int((w.victim_race == "Unknown").sum()),
        "dispositions": w["disposition"].value_counts().to_dict(),
    }


def records(df: pd.DataFrame) -> list[dict]:
    """DataFrame -> JSON-safe rows (NaN becomes null)."""
    return json.loads(df.to_json(orient="records"))


def build() -> dict:
    series = load_series()
    city = city_by_year()
    gaps = gap_table(series, city)
    dart = pd.read_csv(DART_FILE)
    census = pd.read_csv(CENSUS_FILE)
    outside = outside_table(series, dart, census)
    latest = complete_years(series).iloc[-1]
    return {
        "built": datetime.now().strftime("%Y-%m-%d"),
        "fetched": {"city": fetched_on(CITY_RAW), "dart": fetched_on(DART_RAW),
                    "map": "2026-10-28"},
        "partial_year": PARTIAL_YEAR,
        "series": records(series),
        "headline": {**headline_stats(series), "years": year_span(complete_years(series)),
                     "latest_year": int(latest.year), "latest_reported": int(latest.reported),
                     "latest_cleared": int(latest.cleared),
                     "latest_pct": round(float(latest.clearance) * 100, 1),
                     # first ten years of the archive vs. the last ten complete years
                     "then": decade(series, int(series.year.min())),
                     "now": decade(series, int(latest.year) - 9)},
        "gaps": {"table": records(gaps), "summary": gap_summary(gaps),
                 "labels": city_offense_labels(),
                 "duplicates": int(city.city_rows.sum() - city.city_incidents.sum()),
                 "no_nibrs": int(city.no_nibrs_category.sum()),
                 "homicide_label": int(city.homicide_label.sum()),
                 "homicide_label_first_year": int(
                     city.loc[city.homicide_label > 0, "year"].min()),
                 "city_total": int(city.city_rows.sum())},
        "wapo": wapo_facts(),
        "dial": dial(series),
        "outside": {"table": records(outside), "dart": dart_findings(outside),
                    "dart_years": records(dart)},
        "factor": factor_result(),
        "model": model_result(),
        "sources": {"intro": INTRO, "privacy": PRIVACY, "list": SOURCES,
                    "details": [{"label": l, "key": k} for l, k in DETAILS]},
    }


def main() -> None:
    data = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1), encoding="utf-8")
    # the week-10 folium map, shown as-is on the Overview page
    shutil.copy(MAP_FILE, OUT.parent / MAP_FILE.name)
    print(json.dumps({k: data[k] for k in ("headline", "fetched")}, indent=1))
    print("gap summary:", data["gaps"]["summary"])
    print("dart:", data["outside"]["dart"])
    print("factor:", data["factor"])
    print("model:", data["model"]["scores"], data["model"]["baseline"])
    print(f"saved: {OUT}")


if __name__ == "__main__":
    main()
