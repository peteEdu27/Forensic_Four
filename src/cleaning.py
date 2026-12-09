"""The text and numbers behind the dashboard's Data Cleaning tab."""
# src/cleaning.py - where our sources disagree, what we cleaned, and with what.
#
# Plain data and pandas, with no streamlit import, so pytest can check it without
# a browser. src/app.py only lays it out. The gap tables are computed from files,
# never typed in. The fixes below describe code that is in src/ today; each one
# names the file, so anyone can check it.

from importlib.metadata import PackageNotFoundError, version

import pandas as pd

POST_SOLVED = "Closed by arrest"     # the Post's own "solved", used by the Model tab
POST_PARTIAL_YEAR = 2017             # the Post's file ends in April 2017

INTRO = ("Our sources don't agree. This page shows where they differ, what problems "
         "we found in the raw files, and what we did about each one. We don't rescale "
         "or fill in the gaps — we just show them.")


# ============================================================
# Gap 1: the city's public feed vs. the FBI counts
# ============================================================

CITY_INTRO = ("Dallas's public incident feed lists far fewer murders than Dallas police "
              "reported to the FBI for the same years. The download isn't broken — the "
              "counts just don't match.")

# Possible explanations. We list them; we don't pick one.
CITY_EXPLANATIONS = [
    "Some cases may be removed before the city publishes the data.",
    "A death can start as a suspicious death or assault, then get reclassified as "
    "homicide later — after the public data was already exported.",
    "One row in the data can cover multiple victims, so case counts understate murder counts.",
]

CITY_MISSING = ("The city download (data/case.db) isn't on this computer, so this table "
                "can't be shown here. Run `python -m src.fetch_city` with DALLAS_APP_TOKEN "
                "in .env, then reload.")


def fbi_vs_city(series: pd.DataFrame, city: pd.DataFrame) -> pd.DataFrame:
    """One row per year both sources have: FBI reported, city murders, the gap.

    series is shaped like reports/dallas_series.csv; city has year and murders.
    """
    out = (series[["year", "reported"]]
           .merge(city[["year", "murders"]], on="year", how="inner")
           .rename(columns={"reported": "fbi_reported", "murders": "city_feed"}))
    out["missing_from_feed"] = out["fbi_reported"] - out["city_feed"]
    out["feed_share"] = out["city_feed"] / out["fbi_reported"]
    return out


# ============================================================
# Gap 2: the Washington Post vs. the FBI counts
# ============================================================

POST_NOTE = ("Case counts agree within a few cases a year. Solved counts don't, because "
             "\"solved\" means different things. The FBI counts arrests plus cases closed "
             "for a special reason (such as the suspect dying), in the year the case was "
             "cleared, so a year can include older murders. The Post counts only \"Closed "
             f"by arrest\". {POST_PARTIAL_YEAR} is a partial year in the Post's file, so "
             "its gap is not a real difference.")


def fbi_vs_post(series: pd.DataFrame, points: pd.DataFrame) -> pd.DataFrame:
    """One row per year both sources have: cases and solved counts side by side.

    points is shaped like reports/map_points.csv (year, lat, lon, disposition).
    """
    post = points.groupby("year").agg(
        post_cases=("disposition", "size"),
        post_arrests=("disposition", lambda d: int((d == POST_SOLVED).sum())),
    ).reset_index()
    out = (series[["year", "reported", "cleared"]]
           .merge(post, on="year", how="inner")
           .rename(columns={"reported": "fbi_reported", "cleared": "fbi_cleared"}))
    out["case_gap"] = out["fbi_reported"] - out["post_cases"]
    out["solved_gap"] = out["fbi_cleared"] - out["post_arrests"]
    return out[["year", "fbi_reported", "post_cases", "case_gap",
                "fbi_cleared", "post_arrests", "solved_gap"]]


def solved_definitions(points: pd.DataFrame) -> pd.DataFrame:
    """The same Post cases, counted as solved under each rule we use on this site."""
    n = len(points)
    d = points["disposition"]
    rules = [
        ("Model tab: \"Closed by arrest\" only", int((d == POST_SOLVED).sum())),
        ("Map tab: any \"Closed\" outcome", int((d != "Open/No arrest").sum())),
    ]
    return pd.DataFrame([{"rule": r, "solved": k, "share": k / n} for r, k in rules])


# ============================================================
# Problems we solved
# ============================================================

FIXES = [
    {
        "problem": "The FBI file included other cities named Dallas",
        "fix": "Filtering by city name pulled in Dallas, Georgia; Dallas, North Carolina; "
               "and Dallas, Oregon — 93 extra rows. We filtered by agency ID (TXDPD00) "
               "instead.",
        "where": "src/series.py, src/get_data.py",
    },
    {
        "problem": "Every source defines 'solved' differently",
        "fix": "The FBI counts cases closed in any year, including old ones, plus "
               "exceptional means. The Post counts arrests only. The city feed uses offense "
               "labels. Every chart on this site labels which definition it uses.",
        "where": "reports/SOURCES.md, src/fetch_city.py",
    },
    {
        "problem": "Victim age, sex, and race are blank for every Dallas case",
        "fix": "All three fields show 'Unknown' across the board in the Post data. We "
               "can't drop those rows — that would delete every case — so we dropped the "
               "columns and noted it. This is part of why the model couldn't beat the baseline.",
        "where": "src/predict.py",
    },
    {
        "problem": "The two most recent years are incomplete",
        "fix": "The 2025 FBI data and the Post's 2017 data were still being updated when "
               "we downloaded them. They're marked differently on charts and left out of "
               "totals.",
        "where": "src/series.py, src/dashboard.py",
    },
    {
        "problem": "The city data had impossible dates",
        "fix": "Some cases had years like 1011 and 1429. We restricted the city data to "
               "2014–2026 only.",
        "where": "src/fetch_city.py, src/queries.py",
    },
]


# ============================================================
# Before and after
# ============================================================

BEFORE_AFTER = [
    {
        "title": "Victim age is \"Unknown\" for every Dallas case",
        "before": "1,567 cases. The handout's code drops rows with no age, which leaves "
                  "**0 cases** to train a model on.",
        "after": "We drop the three empty columns (age, sex, race) instead. All **1,567 "
                 "cases** are kept: 1,175 to train the models and 392 to test them.",
        "where": "src/predict.py · build_features()",
    },
    {
        "title": "Picking out Dallas police in the national FBI file",
        "before": "Filtering on the agency name \"Dallas\" also returns Dallas, GA, NC and "
                  "OR: **93 extra rows**.",
        "after": "Filtering on Dallas PD's agency ID, TXDPD00, returns **61 rows**, exactly "
                 "one for each year from 1965 to 2025.",
        "where": "src/series.py · load_dallas()",
    },
]


# ============================================================
# Libraries
# ============================================================

# (package name for its version, what we used it for, where)
LIBRARIES = [
    ("pandas", "Every cleaning step: reading files, filtering, fixing types and dates, "
               "grouping by year, joining sources", "almost every file in src/"),
    ("requests", "Downloading the FBI, Post, city and Census data", "get_data.py, "
                 "fetch_city.py, get_census.py"),
    ("python-dotenv", "Reading API keys from .env, so they never go in the code",
     "fetch_city.py, get_census.py"),
    ("sqlite3", "Storing the city download as a small database and querying it with SQL",
     "fetch_city.py, queries.py"),
    ("statsmodels", "The poverty regression (OLS)", "factor.py"),
    ("scikit-learn", "The three week-13 models and the train/test splits", "predict.py"),
    ("matplotlib", "The clearance trend chart image", "charts.py"),
    ("folium", "The homicide map", "casemap.py"),
    ("altair", "The chart on the Series tab", "app.py"),
    ("streamlit", "This website", "app.py"),
    ("csv, datetime, re", "Checking rows, dates and text in the weeks 5–6 practice data",
     "intake.py, patterns.py"),
]

BUILT_IN = {"sqlite3", "csv, datetime, re"}

LIBRARIES_NOTE = ("We don't use NumPy directly; pandas uses it underneath. Exact versions "
                  "are pinned in requirements.txt.")


def library_table() -> pd.DataFrame:
    """LIBRARIES with the version installed on this computer."""
    rows = []
    for name, used_for, where in LIBRARIES:
        if name in BUILT_IN:
            ver = "built into Python"
        else:
            try:
                ver = version(name)
            except PackageNotFoundError:
                ver = "not installed"
        rows.append({"library": name, "version": ver, "used for": used_for, "where": where})
    return pd.DataFrame(rows)
