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

INTRO = ("Our sources don't agree, and we don't hide that. This page shows where they "
         "differ, the problems we found in the raw files, and what we did about each "
         "one. We document the gaps. We don't rescale, fill in or explain them away.")


# ============================================================
# Gap 1: the city's public feed vs. the FBI counts
# ============================================================

CITY_INTRO = ("Dallas OpenData's public incident feed lists far fewer murders than Dallas "
              "police reported to the FBI for the same years. Our download isn't broken, "
              "and we don't scale the city numbers up to match.")

# Possible explanations. We list them; we don't pick one.
CITY_EXPLANATIONS = [
    "Rows are filtered for privacy before the city publishes them.",
    "Some murders are first coded as another offense (for example aggravated assault "
    "or a death investigation) and reclassified after the public export.",
    "One incident row can cover more than one victim.",
    "The portal says its data is \"published for research\". The police department's "
    "own Crime Analytics Dashboard is the official count.",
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
        "problem": "Missing values",
        "fix": "Cases with no latitude or longitude are dropped and the number dropped is "
               "printed, because one missing coordinate makes the whole map render blank "
               "(the current file drops 0). Victim age \"Unknown\" is turned into a proper "
               "missing value with pd.to_numeric(errors=\"coerce\").",
        "where": "src/casemap.py, src/predict.py",
    },
    {
        "problem": "A column that is all missing",
        "fix": "Victim age, sex and race are \"Unknown\" for every Dallas case. Dropping the "
               "rows with no age would leave zero cases, so we drop those three columns "
               "instead and say so.",
        "where": "src/predict.py",
    },
    {
        "problem": "Placeholder numbers",
        "fix": "The Census marks hidden values with large negative numbers such as "
               "-666666666. We turn any negative value into a missing value before "
               "computing rates.",
        "where": "src/get_census.py",
    },
    {
        "problem": "Years that don't exist",
        "fix": "The Census has no 2020 release, so that year is skipped and reported, not "
               "filled in. The employment table starts in 2011, and asking for it together "
               "with poverty made the Census reject 2005–2010 without saying so, so we ask "
               "for the two tables separately.",
        "where": "src/get_census.py",
    },
    {
        "problem": "Duplicates",
        "fix": "We don't delete any rows as duplicates. Instead we stop them from appearing: "
               "the city download pages through results in a fixed order, so no page "
               "repeats rows. Victims killed on the same day at the same place stay together "
               "when the model splits its data, so a double homicide can't give away its "
               "own answer.",
        "where": "src/fetch_city.py, src/predict.py",
    },
    {
        "problem": "Rows that weren't Dallas police",
        "fix": "Filtering the FBI file on the name \"Dallas\" also picks up Dallas, GA, NC "
               "and OR (93 rows). We filter on Dallas PD's agency ID, TXDPD00. The Post file "
               "is filtered on city = \"Dallas\", not state = Texas.",
        "where": "src/series.py, src/get_data.py",
    },
    {
        "problem": "Mismatched categories",
        "fix": "Each source defines \"solved\" its own way, so every chart and table says "
               "which one it uses. In the city feed, murders are matched by offense label "
               "(contains \"MURDER\", or equals \"HOMICIDE\").",
        "where": "reports/SOURCES.md, src/fetch_city.py",
    },
    {
        "problem": "Date formats",
        "fix": "The Post stores dates as whole numbers like 20070103; we read them with "
               "pd.to_datetime(format=\"%Y%m%d\"). The city sends its year as text, which "
               "we convert to a number. A few city years are junk (1011, 1429), so the "
               "yearly counts keep only 2014–2026.",
        "where": "src/predict.py, src/fetch_city.py, src/queries.py",
    },
    {
        "problem": "Wrong number types",
        "fix": "The FBI's cleared column loads as decimals (86.0). These are counts of "
               "cases, so we turn them back into whole numbers.",
        "where": "src/series.py",
    },
    {
        "problem": "File encoding",
        "fix": "The Post's file is Latin-1, not UTF-8. Without encoding=\"latin-1\", pandas "
               "stops with an error.",
        "where": "src/get_data.py",
    },
    {
        "problem": "Partial years",
        "fix": "The newest FBI year (2025) and the Post's last year (2017) are still "
               "incomplete. They are drawn differently on charts and left out of trends and "
               "the What-If total.",
        "where": "src/series.py, src/dashboard.py",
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
