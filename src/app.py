# src/app.py - Week 14: Operation Localhost
# The dashboard. Every number comes from reports/ or is computed by src/;
# this file only lays things out.
#
# Run from the repo root:
#   streamlit run src/app.py        -> http://localhost:8501
#
# data/case.db (week 11) is gitignored, so a fresh clone won't have it, and
# fetching it needs DALLAS_APP_TOKEN. Our choice: the app does NOT fetch on
# startup. If case.db is there, the Map tab shows the top beats; if not, it
# says how to build it and everything else still works.

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))      # so "from src..." works under streamlit run

import altair as alt
import pandas as pd
import streamlit as st

from src.casemap import (EXPECTED_MARKERS, OPEN, OPEN_COLOR, POINTS_FILE, in_years,
                         make_map, year_label)
from src.charts import full_range
from src.dashboard import (association, complete_years, extra_cleared, fitted_clearance,
                           headline_stats, read_text_if_exists, year_span)
from src import findings
from src.get_extra import OUT as EXTRA_FILE
from src.factor import OLS_OUT
from src import cleaning
from src.queries import CITY_BY_YEAR_FILE, TOP_BEATS_FILE, murders_by_year, top_beats
from src.series import PARTIAL_YEAR, suspicious_years
from src.sources import DETAILS, INTRO, PRIVACY, SOURCES

REPORTS = ROOT / "reports"
SERIES_FILE = REPORTS / "dallas_series.csv"
MAP_FILE = REPORTS / "dallas_map.html"
IMPORTANCES_FILE = REPORTS / "feature_importances.csv"
MODEL_NOTES_FILE = REPORTS / "model_notes.md"
SOURCES_FILE = REPORTS / "SOURCES.md"
DB_FILE = ROOT / "data" / "case.db"

APP_NAME = "The Dallas Clearance Project"
FBI_LABEL = "Clearance (%) — FBI UCR definition"

st.set_page_config(page_title=APP_NAME, layout="wide")

st.markdown("""
<style>
html, body, [class*="css"], .stApp, .stMarkdown, button, input {
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text",
               "Helvetica Neue", Helvetica, Arial, sans-serif !important;
  -webkit-font-smoothing: antialiased;
}
.stApp { background: #ffffff; color: #1d1d1f; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1080px; padding-top: 0 !important; }

.hero { text-align: center; padding: 72px 16px 40px; background: #f5f5f7;
        box-shadow: 0 0 0 100vmax #f5f5f7; clip-path: inset(0 -100vmax);
        margin-bottom: 8px; }
.hero .eyebrow { font-size: 17px; font-weight: 600; color: #bf4800; margin-bottom: 6px; }
.hero h1 { font-size: 56px; line-height: 1.07; font-weight: 600;
           letter-spacing: -0.005em; color: #1d1d1f; margin: 0; padding: 0; }
.hero p { font-size: 21px; line-height: 1.38; color: #6e6e73;
          max-width: 680px; margin: 14px auto 0; }

h1, h2, h3 { color: #1d1d1f !important; font-weight: 600 !important;
             letter-spacing: -0.015em; }
h2 { font-size: 40px !important; }
h3 { font-size: 28px !important; }
p, li { font-size: 17px; line-height: 1.47; }
[data-testid="stCaptionContainer"] { color: #6e6e73 !important; }

.st-key-page {
  position: sticky; top: 0; z-index: 999;
  background: rgba(251,251,253,0.8); backdrop-filter: saturate(180%) blur(20px);
  -webkit-backdrop-filter: saturate(180%) blur(20px);
  border-bottom: 1px solid #d2d2d7; margin-bottom: 40px;
  box-shadow: 0 0 0 100vmax rgba(251,251,253,0.8); clip-path: inset(0 -100vmax);
}
.st-key-page [role="radiogroup"] { justify-content: center; gap: 8px; flex-wrap: wrap; }
.st-key-page label { padding: 12px 14px; margin: 0; cursor: pointer;
                     border-bottom: 2px solid transparent; }
.st-key-page label > div:first-child { display: none; }
.st-key-page label p { font-size: 13px !important; color: #1d1d1f; opacity: .8; }
.st-key-page label:hover p { opacity: 1; }
.st-key-page label:has(input:checked) { border-bottom-color: #1d1d1f; }
.st-key-page label:has(input:checked) p { opacity: 1; font-weight: 600; }

[data-testid="stMetric"], [data-testid="stExpander"], .stAlert,
[data-testid="stDataFrame"], [data-testid="stVegaLiteChart"] {
  background: #f5f5f7; border: none !important; border-radius: 18px; padding: 20px;
}
[data-testid="stMetricValue"] { font-size: 40px; font-weight: 600; color: #1d1d1f; }
[data-testid="stMetricLabel"] { color: #6e6e73; }

.stButton > button, .stDownloadButton > button {
  background: #0071e3; color: #fff; border: none; border-radius: 980px;
  padding: 8px 22px; font-size: 17px;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  background: #0077ed; color: #fff;
}
a { color: #0066cc !important; text-decoration: none; }
a:hover { text-decoration: underline; }
</style>
""", unsafe_allow_html=True)

st.markdown(f"""
<div class="hero">
  <div class="eyebrow">Forensic Four</div>
  <h1>{APP_NAME}</h1>
  <p>How often Dallas solves its murders — and why it matters.<br>
  <span style="font-size:14px">ITSS/OPRE 3312 · FBI UCR via Murder Accountability
  Project · Washington Post · Dallas OpenData</span></p>
</div>
""", unsafe_allow_html=True)


# ============================================================
# Loaders: every file read is cached
# ============================================================

@st.cache_data
def load_series() -> pd.DataFrame:
    s = pd.read_csv(SERIES_FILE)
    s["clearance_pct"] = s["clearance"] * 100
    return s


@st.cache_data
def load_top_beats() -> pd.DataFrame | None:
    if DB_FILE.exists():
        return top_beats(DB_FILE)
    path = ROOT / TOP_BEATS_FILE
    return pd.read_csv(path) if path.exists() else None


@st.cache_data
def load_city_by_year() -> pd.DataFrame | None:
    if DB_FILE.exists():
        city = murders_by_year(DB_FILE)
    elif (ROOT / CITY_BY_YEAR_FILE).exists():
        city = pd.read_csv(ROOT / CITY_BY_YEAR_FILE)
    else:
        return None
    city["year"] = city["year"].astype(int)     # servyr is stored as a float
    return city


@st.cache_data
def load_points() -> pd.DataFrame | None:
    path = ROOT / POINTS_FILE
    return pd.read_csv(path) if path.exists() else None


@st.cache_data
def map_for_years(points: pd.DataFrame, first: int, last: int) -> str:
    return make_map(in_years(points, first, last),
                    year_label(first, last)).get_root().render()


@st.cache_data
def load_importances() -> pd.Series | None:
    if not IMPORTANCES_FILE.exists():
        return None
    return pd.read_csv(IMPORTANCES_FILE, index_col=0).squeeze("columns")


@st.cache_data
def load_extra() -> pd.DataFrame | None:
    return pd.read_csv(EXTRA_FILE) if EXTRA_FILE.exists() else None


s = load_series()
PAGES = ["Overview", "Series", "Map", "What-If", "Model", "What We Can't Claim",
         "Recommendations", "Use & Next Steps", "Data Cleaning", "Data Sources",
         "Methodology"]
page = st.radio("Section", PAGES, horizontal=True, label_visibility="collapsed",
                key="page")


# ============================================================
# Overview: the hook - our strongest finding, stated first
# ============================================================

if page == "Overview":
    city = load_city_by_year()
    stats = headline_stats(s)
    if city is not None:
        gap = cleaning.fbi_vs_city(s, city)
        gap = gap[gap["year"] != PARTIAL_YEAR]
        fbi, feed = int(gap["fbi_reported"].sum()), int(gap["city_feed"].sum())
        span = year_span(gap)
        st.markdown(f"## Dallas's public crime feed lists only {feed / fbi:.0%} of the "
                    f"murders the city reported to the FBI, {span}.")
        st.write(f"{fbi:,} murders reported to the FBI; {feed:,} in the public incident "
                 f"feed. {fbi - feed:,} are missing, and no public document says why. "
                 "Anyone measuring Dallas homicide from the open data alone is working "
                 "with about half the picture.")
        a, b, c = st.columns(3)
        a.metric("Reported to the FBI", f"{fbi:,}", span, delta_color="off")
        b.metric("In the city's public feed", f"{feed:,}", span, delta_color="off")
        c.metric("Murders not cleared, net", f"{stats['unsolved']:,}",
                 year_span(complete_years(s)), delta_color="off")
    else:
        st.markdown(f"## {stats['unsolved']:,} Dallas murders went uncleared, net, "
                    f"{year_span(complete_years(s))}.")
        st.info(cleaning.CITY_MISSING)
    st.caption("Counts: FBI UCR via Murder Accountability Project and City of Dallas "
               f"OpenData. {PARTIAL_YEAR} is left out as a partial year. Aggregate counts "
               "only. See the Data Cleaning tab for the year-by-year table.")

    st.subheader("Today's briefing")
    for col, (step, where) in zip(st.columns(len(findings.BRIEFING)), findings.BRIEFING):
        col.markdown(f"**{step}**\n\n{where}")


# ============================================================
# What we can't claim: the honesty section
# ============================================================

if page == "What We Can't Claim":
    st.header("What we can't claim")
    st.markdown("\n".join(f"- {item}" for item in findings.CANT_CLAIM))
    st.header("Confounders")
    cols = st.columns(2)
    for i, (name, text) in enumerate(findings.CONFOUNDERS):
        with cols[i % 2].container(border=True):
            st.markdown(f"**{name}**\n\n{text}")
    if findings.CROSS_EXAM:
        st.header("Cross-examination: the hardest challenges, and our answers")
        for attack, response in findings.CROSS_EXAM:
            with st.container(border=True):
                st.markdown(f"**The challenge:** {attack}\n\n**Our response:** {response}")


# ============================================================
# Series: slider-filtered chart + the suspicious-year annotation
# ============================================================

def series_chart(view: pd.DataFrame, flagged: int) -> alt.LayerChart:
    """Week-10 honesty rules: y from 0 to 100, gaps broken, partial year marked."""
    complete = view[view["year"] != PARTIAL_YEAR]
    partial = view[view["year"] == PARTIAL_YEAR]
    x = alt.X("year:Q", title="Year", axis=alt.Axis(format="d"))
    y = alt.Y("clearance_pct:Q", title=FBI_LABEL, scale=alt.Scale(domain=[0, 100]))
    tip = [alt.Tooltip("year:Q", format="d"), "reported:Q", "cleared:Q",
           alt.Tooltip("clearance_pct:Q", title="clearance %", format=".1f")]

    layers = [alt.Chart(complete).mark_line(point=True).encode(x=x, y=y, tooltip=tip)]
    if len(partial):
        layers.append(alt.Chart(partial).mark_point(filled=False, size=90)
                      .encode(x=x, y=y, tooltip=tip))
    if view["year"].eq(flagged).any():
        layers.append(alt.Chart(pd.DataFrame({"year": [flagged]}))
                      .mark_rule(strokeDash=[4, 4], color="gray").encode(x=x))
    return alt.layer(*layers).properties(height=420)


if page == "Series":
    stats = headline_stats(s)
    c1, c2, c3 = st.columns(3)
    c1.metric("Cumulative unsolved (net)", f"{stats['unsolved']:,}",
              help="Sum of reported − cleared, complete years only. The FBI counts "
                   "prior-year cases in a year's cleared column, so this is net.")
    c2.metric("Worst year", f"{stats['worst_year']}", f"{stats['worst_pct']:.0f}% cleared",
              delta_color="off")
    c3.metric("Best year", f"{stats['best_year']}", f"{stats['best_pct']:.0f}% cleared",
              delta_color="off")

    lo, hi = int(s.year.min()), int(s.year.max())
    years = st.slider("Years", lo, hi, (lo, hi))
    full = full_range(s.drop(columns="clearance_pct"), lo, hi)   # missing year -> NaN, line breaks
    full["clearance_pct"] = full["clearance"] * 100
    view = full.reset_index().query("@years[0] <= year <= @years[1]")

    reasons = suspicious_years(s.set_index("year"))
    flagged, why = reasons[0]
    st.altair_chart(series_chart(view, flagged))
    st.caption(f"Hollow point: {PARTIAL_YEAR} is a partial year, still being reported. "
               f"Dashed line: {flagged}.")
    st.markdown(f"**Suspicious year — {flagged}:** {why}")
    with st.expander("The other suspicious years (week 9 audit)"):
        for year, reason in reasons[1:]:
            st.markdown(f"- **{year}:** {reason}")

    st.download_button("Download the series (CSV)", s.drop(columns="clearance_pct")
                       .to_csv(index=False), "dallas_series.csv", "text/csv")


# ============================================================
# Map: week 10's map, rebuilt for the years picked on the slider
# ============================================================

if page == "Map":
    points = load_points()
    if points is not None:
        first, last = int(points.year.min()), int(points.year.max())
        y0, y1 = st.slider("Years on the map", first, last, (first, last), key="map_years")
        shown = in_years(points, y0, y1)
        n_open = int((shown["disposition"] == OPEN).sum())
        m1, m2, m3 = st.columns(3)
        m1.metric("Homicides shown", f"{len(shown):,}")
        m2.metric("Open / no arrest", f"{n_open:,}")
        m3.metric("Closed", f"{len(shown) - n_open:,}")
        st.iframe(map_for_years(points, y0, y1), height=600)
        st.caption(f"Dallas homicides, {year_label(y0, y1)}. {OPEN_COLOR.title()} = open / "
                   f"no arrest. The data runs from {first} to April {last}, so {last} is a "
                   "partial year and later years can't be shown. Source: Washington Post "
                   "(its own disposition, not the FBI definition).")
    elif MAP_FILE.exists():
        # deck 14 uses components.html; Streamlit 1.68 deprecates it for st.iframe
        st.iframe(MAP_FILE, height=600)
        st.caption(f"{EXPECTED_MARKERS:,} Dallas homicides, 2007 to early 2017. "
                   f"{OPEN_COLOR.title()} = open / no arrest. Source: Washington Post "
                   "(its own disposition, not the FBI definition).")
    else:
        st.warning(f"{MAP_FILE.relative_to(ROOT)} is missing on this machine. "
                   "Run `python -m src.get_data` then `python -m src.casemap`.")

    st.subheader("Busiest beats, Dallas OpenData (week 11)")
    beats = load_top_beats()
    if beats is None:
        st.info("data/case.db not found (it's gitignored). Run "
                "`python -m src.fetch_city` with DALLAS_APP_TOKEN in .env to add this.")
    else:
        st.dataframe(beats, hide_index=True)


# ============================================================
# What-If: the counterfactual slider
# ============================================================

if page == "What-If":
    st.header("What if Dallas had held a different clearance rate?")
    rate = st.slider("Counterfactual clearance %", 30, 90, 62)
    cs = complete_years(s)
    extra = extra_cleared(cs, rate)
    st.metric(f"Additional cases that would have been cleared, {year_span(cs)}",
              f"{int(extra.sum()):,}")
    st.caption(
        f"A model, not a promise. It treats the clearance rate as a dial set to {rate}% "
        "and holds everything else fixed: the same murders, in the same years. It "
        "describes what the outcomes would have been if Dallas's rate had matched, "
        "not that anyone tried harder or less hard. Only years below the dial add "
        f"cases; years above it subtract nothing. {PARTIAL_YEAR} is left out as a "
        "partial year. \"Cleared\" is the FBI definition, which includes exceptional "
        "means and prior-year cases.")

    st.header("What if the city around the cases had been different?")
    st.write("Two outside yearly numbers from FRED (Federal Reserve Bank of St. Louis), "
             "set against Dallas clearance: home prices in the Dallas metro, and Dallas "
             "County unemployment.")
    extra = load_extra()
    if extra is None:
        st.info("reports/fred_dallas.csv not found. Run `python -m src.get_extra` "
                "(no API key needed), then reload.")
    else:
        factors = {"Home price index (Dallas-Plano-Irving, 1995 Q1 = 100)": "home_price_index",
                   "Dallas County unemployment rate (%)": "county_unemployment"}
        label = st.selectbox("Outside factor", list(factors))
        col = factors[label]
        fit = association(s, extra, col)
        rows = fit["rows"]

        points = alt.Chart(rows).mark_circle(size=80, color="#0071e3").encode(
            x=alt.X(f"{col}:Q", title=label, scale=alt.Scale(zero=False)),
            y=alt.Y("clearance_pct:Q", title=FBI_LABEL, scale=alt.Scale(domain=[0, 100])),
            tooltip=[alt.Tooltip("year:Q", format="d"),
                     alt.Tooltip(f"{col}:Q", format=".1f"),
                     alt.Tooltip("clearance_pct:Q", title="clearance %", format=".1f")])
        line = points.transform_regression(col, "clearance_pct").mark_line(color="#86868b")
        st.altair_chart(points + line)

        a, b, c = st.columns(3)
        a.metric("Years compared", f"{fit['n']}", year_span(rows), delta_color="off")
        b.metric("Correlation (r)", f"{fit['r']:+.2f}")
        c.metric("Line slope", f"{fit['slope']:+.2f} pts", f"clearance per unit", delta_color="off")

        lo, hi = float(rows[col].min()), float(rows[col].max())
        value = st.slider(f"What if {label.split(' (')[0].lower()} had been…", lo, hi,
                          float(rows[col].median()))
        pct = fitted_clearance(fit, value)
        st.metric("Clearance the line associates with that value",
                  f"{pct:.0f}%",
                  f"≈ {int(extra_cleared(rows, pct).sum()):,} more cleared over "
                  f"{year_span(rows)}", delta_color="off")
        st.caption(
            "An association across yearly city-wide numbers, not a cause. Few years, "
            "both series trend over time, and a third factor (staffing, reporting rules) "
            "could drive both. The slider stays inside the values Dallas actually saw. "
            f"Source: FRED series ATNHPIUS19124Q and TXDALL3URN, annual means, complete "
            f"years only; clearance is the FBI definition, {PARTIAL_YEAR} left out.")


# ============================================================
# Model: week 13's importances + our three careful sentences
# ============================================================

if page == "Model":
    imp = load_importances()
    notes = read_text_if_exists(MODEL_NOTES_FILE)
    if imp is None:
        st.warning(f"{IMPORTANCES_FILE.relative_to(ROOT)} is not in reports/ yet. "
                   "Run the week-13 model script, then reload.")
    else:
        st.bar_chart(imp.sort_values(ascending=False).head(10), horizontal=True,
                     sort=False, x_label="Importance")
    if notes is None:
        st.warning(f"{MODEL_NOTES_FILE.relative_to(ROOT)} is not in reports/ yet. "
                   "It holds the three sentences about what predicts a cold case.")
    else:
        st.markdown(notes)


if page == "Recommendations":
    st.header("What could help lower the homicide rate")
    st.markdown(f"#### {findings.PITCH}")
    st.info(findings.CAVEAT)
    for i, rec in enumerate(findings.RECOMMENDATIONS, 1):
        with st.container(border=True):
            st.subheader(f"{i}. {rec['title']}")
            found, do = st.columns(2)
            found.markdown(f"**What the data shows**\n\n{rec['found']}")
            do.markdown(f"**What we suggest**\n\n{rec['do']}")
            st.caption(f"Evidence: {rec['see']}")


if page == "Use & Next Steps":
    st.header("How this dashboard can be used")
    cols = st.columns(2)
    for i, (title, text) in enumerate(findings.USES):
        with cols[i % 2].container(border=True):
            st.markdown(f"**{title}**\n\n{text}")
    st.header("Room for further research")
    st.markdown("\n".join(f"- {item}" for item in findings.FURTHER_RESEARCH))


# ============================================================
# Methodology (stretch): definitions, sources, the week-12 factor result
# ============================================================

if page == "Methodology":
    st.markdown(read_text_if_exists(SOURCES_FILE) or "reports/SOURCES.md is missing.")
    ols = read_text_if_exists(ROOT / OLS_OUT)
    if ols:
        st.subheader("Week 12: clearance vs. poverty rate (OLS)")
        st.code(ols.split("=== PRIMARY ===")[0].strip(), language=None)


# ============================================================
# Data Sources: where every number comes from (text in src/sources.py)
# ============================================================

if page == "Data Sources":
    st.header("Where our data comes from")
    st.write(INTRO)
    for source in SOURCES:
        with st.container(border=True):
            st.subheader(source["name"])
            st.write(source["what"])
            st.markdown("\n".join(f"- **{label}:** {source[key]}"
                                  for label, key in DETAILS))
            st.link_button("Open the source", source["link"])
    st.caption(PRIVACY)


# ============================================================
# Data Cleaning: where the sources disagree, and what we fixed (src/cleaning.py)
# ============================================================

GAP_COLUMNS = {
    "year": st.column_config.NumberColumn("Year", format="%d"),
    "fbi_reported": "FBI reported", "city_feed": "City feed",
    "missing_from_feed": "Not in city feed",
    "feed_share": st.column_config.NumberColumn("City feed ÷ FBI", format="percent"),
    "post_cases": "Post cases", "case_gap": "Case gap",
    "fbi_cleared": "FBI cleared", "post_arrests": "Post: closed by arrest",
    "solved_gap": "Solved gap",
}

if page == "Data Cleaning":
    st.header("Data gaps and cleaning")
    st.write(cleaning.INTRO)

    st.subheader("Gap 1: the city's public feed vs. the FBI counts")
    st.write(cleaning.CITY_INTRO)
    city = load_city_by_year()
    if city is None:
        st.info(cleaning.CITY_MISSING)
    else:
        st.dataframe(cleaning.fbi_vs_city(s, city), hide_index=True,
                     column_config=GAP_COLUMNS)
        st.caption(f"{PARTIAL_YEAR} is a partial year in the FBI counts, and the city "
                   "feed's newest year is only as complete as the day it was downloaded.")
    st.markdown("**Possible explanations.** We list them and don't pick one:\n"
                + "\n".join(f"- {e}" for e in cleaning.CITY_EXPLANATIONS))

    st.subheader("Gap 2: the Washington Post vs. the FBI counts")
    points = load_points()
    if points is None:
        st.warning(f"{POINTS_FILE} is missing. Run `python -m src.casemap`.")
    else:
        st.dataframe(cleaning.fbi_vs_post(s, points), hide_index=True,
                     column_config=GAP_COLUMNS)
        st.caption(cleaning.POST_NOTE)
        st.markdown(f"Even inside one source, the rule matters. The same "
                    f"{len(points):,} Post cases:")
        st.dataframe(cleaning.solved_definitions(points), hide_index=True,
                     column_config={"rule": "Counted as solved when…",
                                    "solved": "Solved",
                                    "share": st.column_config.NumberColumn(
                                        "Share", format="percent")})

    st.subheader("Problems we found and how we fixed them")
    for fix in cleaning.FIXES:
        with st.expander(fix["problem"]):
            st.write(fix["fix"])
            st.caption(f"Code: {fix['where']}")

    st.subheader("Before and after")
    for example in cleaning.BEFORE_AFTER:
        with st.container(border=True):
            st.markdown(f"**{example['title']}**")
            before, after = st.columns(2)
            before.markdown(f"**Before:** {example['before']}")
            after.markdown(f"**After:** {example['after']}")
            st.caption(f"Code: {example['where']}")

    st.subheader("Libraries")
    st.dataframe(cleaning.library_table(), hide_index=True)
    st.caption(cleaning.LIBRARIES_NOTE)
