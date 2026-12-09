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

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@500&display=swap');
:root { --bg:#efe5d6; --surface:#fbf7f0; --line:#d9c8ae; --ink:#1f1a16;
        --muted:#7d6650; --amber:#e3a008; --amber-ink:#9a6400; --teal:#2b7a8c; --soft:#4e3d2e; --coffee:#8b6b4a; }
html, body, .stApp, .stMarkdown, p, li, label, input, button, textarea {
  font-family: "Inter", system-ui, sans-serif !important; }
.stApp { background:
  radial-gradient(1200px 500px at 85% -10%, rgba(139,107,74,.14), transparent 60%),
  radial-gradient(900px 500px at -10% 10%, rgba(43,122,140,.06), transparent 60%), var(--bg); }
header[data-testid="stHeader"] { background: transparent; height: 0; }
.block-container { max-width: 1160px; padding-top: 1.2rem !important; padding-bottom: 4rem; }
p, li { font-size: 16.5px; line-height: 1.6; color: var(--ink); }
h1, h2, h3, h4 { font-family: "Fraunces", Georgia, serif !important; letter-spacing: -.01em;
                 color: var(--ink) !important; font-weight: 600 !important; }
h2 { font-size: 34px !important; } h3 { font-size: 24px !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {
  color: var(--muted) !important; font-size: 13px !important; }
.mono { font-family: "JetBrains Mono", monospace; letter-spacing: .14em;
        text-transform: uppercase; font-size: 11.5px; }

/* brand bar */
.brand { display:flex; justify-content:space-between; align-items:center;
         padding: 4px 2px 10px; color: var(--muted); }
.brand b { color: var(--ink); font-family:"Fraunces",serif; font-size:18px;
           letter-spacing:0; text-transform:none; font-weight:700; }
.brand .dot { color: var(--amber); }

/* nav */
.st-key-page { position: sticky; top: 0; z-index: 999; margin-bottom: 8px;
  background: rgba(232,219,199,.92); backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px); border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
  box-shadow: 0 0 0 100vmax rgba(232,219,199,.92); clip-path: inset(0 -100vmax); }
.st-key-page [role="radiogroup"] { justify-content: center; gap: 2px; flex-wrap: wrap; }
.st-key-page [data-testid="stRadioOption"] { padding: 13px 8px 11px; margin: 0; cursor: pointer;
                     border-bottom: 2px solid transparent; transition: all .15s; }
.st-key-page [data-testid="stRadioOption"] > div > div:first-child { display: none; }
.st-key-page [data-testid="stRadioOption"] p { font-family: "JetBrains Mono", monospace !important;
  font-size: 10.5px !important; letter-spacing: .07em; text-transform: uppercase;
  color: var(--muted); }
.st-key-page [data-testid="stRadioOption"]:hover p { color: var(--ink); }
.st-key-page [data-selected="true"] { border-bottom-color: var(--amber); }
.st-key-page [data-selected="true"] p { color: var(--amber-ink); }

/* hero */
.hero { position: relative; padding: 64px 0 40px; margin-bottom: 18px; }
.tape { height: 10px; margin: 0 0 40px; opacity: .9; border-radius: 2px;
  background: repeating-linear-gradient(-45deg, var(--amber) 0 16px, #17191e 16px 32px); }
.hero .kicker { color: var(--amber-ink); }
.hero .big { font-family: "Fraunces", serif; font-weight: 700; color: var(--amber);
  font-size: clamp(110px, 17vw, 210px); line-height: .9; letter-spacing: -.04em;
  margin: 18px 0 8px; text-shadow: none;
  animation: rise .9s cubic-bezier(.2,.7,.2,1) both; }
.hero .claim { font-family: "Fraunces", serif !important; font-size: clamp(26px, 3.2vw, 40px);
  line-height: 1.18; max-width: 900px; color: var(--ink); margin: 0;
  animation: rise .9s .15s cubic-bezier(.2,.7,.2,1) both; }
.hero .sub { color: var(--muted); font-size: 18px; max-width: 760px; margin-top: 18px;
  animation: rise .9s .3s cubic-bezier(.2,.7,.2,1) both; }
@keyframes rise { from { opacity: 0; transform: translateY(18px); } to { opacity: 1; } }

/* chapter header */
.chapter { padding: 46px 0 22px; border-bottom: 1px solid var(--line); margin-bottom: 28px; }
.chapter .mono { color: var(--amber-ink); }
.chapter h1 { font-family: "Fraunces", serif; font-size: clamp(38px, 5vw, 58px);
  line-height: 1.04; margin: 10px 0 12px; padding: 0; color: var(--ink); }
.chapter .take { font-size: 20px; color: var(--soft); max-width: 820px; line-height: 1.45; }

/* cards, metrics */
[data-testid="stMetric"] { background: var(--surface); box-shadow: 0 1px 2px rgba(23,25,30,.05); border: 1px solid var(--line);
  border-top: 3px solid var(--coffee); border-radius: 10px; padding: 18px 20px; }
[data-testid="stMetricLabel"] p { font-family: "JetBrains Mono", monospace !important;
  text-transform: uppercase; letter-spacing: .1em; font-size: 11px !important;
  color: var(--muted) !important; }
[data-testid="stMetricValue"] { font-family: "Fraunces", serif; font-size: 44px;
  color: var(--ink); }
[data-testid="stVegaLiteChart"], [data-testid="stDataFrame"], iframe {
  border: 1px solid var(--line); border-radius: 10px; }
[data-testid="stVegaLiteChart"] { background: var(--surface); padding: 16px 8px 8px; box-sizing: border-box; overflow: hidden; }
[data-testid="stToolbar"], [data-testid="stDecoration"] { display: none !important; }
[data-testid="stExpander"] details { background: var(--surface); border-color: var(--line); }
.card { background: var(--surface); border: 1px solid var(--line); border-radius: 10px;
        padding: 22px 24px; height: 100%; }
.card .n { font-family: "Fraunces", serif; color: var(--amber-ink); font-size: 34px; line-height: 1; }
.card h4 { margin: 10px 0 6px; font-size: 19px !important; }
.card p { color: var(--soft); font-size: 15px; margin: 0; }
.quote { border-left: 3px solid var(--amber); padding: 6px 0 6px 20px; margin: 10px 0 26px;
  font-family: "Fraunces", serif; font-size: 24px; line-height: 1.35; color: var(--ink); }

/* buttons */
.stButton > button, .stDownloadButton > button, .stLinkButton > a {
  background: transparent; color: var(--amber-ink) !important; border: 1px solid var(--amber);
  border-radius: 999px; font-family: "JetBrains Mono", monospace; font-size: 12px;
  letter-spacing: .08em; text-transform: uppercase; padding: 8px 20px; }
.stButton > button:hover, .stDownloadButton > button:hover, .stLinkButton > a:hover {
  background: var(--amber); color: #17191e !important; border-color: var(--amber); }
a { color: var(--teal) !important; }

.footer { margin-top: 56px; padding-top: 22px; border-top: 1px solid var(--line);
  color: var(--muted); display: flex; justify-content: space-between; gap: 20px;
  flex-wrap: wrap; }
.footer i { font-family: "Fraunces", serif; color: var(--soft); font-size: 15px; }
</style>
"""


def html(markup: str) -> None:
    st.markdown(markup, unsafe_allow_html=True)


def chapter(name: str, title: str, takeaway: str) -> None:
    """The numbered header every page opens with: label, headline, one-line takeaway."""
    num, part = CHAPTERS[name]
    html(f'<div class="chapter"><div class="mono">{num} &nbsp;/&nbsp; {part}</div>'
         f'<h1>{title}</h1><div class="take">{takeaway}</div></div>')


def cards(items: list[tuple[str, str, str]], per_row: int = 2) -> None:
    """(number, title, text) cards in a grid."""
    for start in range(0, len(items), per_row):
        for col, (n, title, text) in zip(st.columns(per_row), items[start:start + per_row]):
            col.markdown(f'<div class="card"><div class="n">{n}</div><h4>{title}</h4>'
                         f'<p>{text}</p></div>', unsafe_allow_html=True)
        st.write("")


html(CSS)
html('<div class="brand"><span><b>The Dallas Clearance Project</b>'
     '<span class="dot"> ●</span></span>'
     '<span class="mono">Forensic Four &nbsp;·&nbsp; ITSS/OPRE 3312 &nbsp;·&nbsp; '
     'Closing the Case</span></div>')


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
# page -> (number, briefing part), in the order of the 10-minute briefing
CHAPTERS = {
    "Overview": ("01", "The hook"),
    "Series": ("02", "The evidence"),
    "Map": ("03", "The evidence"),
    "What-If": ("04", "The evidence"),
    "Model": ("05", "The evidence"),
    "What We Can't Claim": ("06", "The honesty"),
    "Recommendations": ("07", "The handoff"),
    "Use & Next Steps": ("08", "The handoff"),
    "Data Cleaning": ("A1", "Appendix"),
    "Data Sources": ("A2", "Appendix"),
    "Methodology": ("A3", "Appendix"),
}
PAGES = list(CHAPTERS)
SHORT = {"What We Can't Claim": "Limits", "Use & Next Steps": "Next Steps",
         "Recommendations": "Recommend", "Data Cleaning": "Cleaning",
         "Data Sources": "Sources"}
if "page" not in st.session_state:       # ?page=Map links straight to a chapter
    asked = st.query_params.get("page", PAGES[0])
    st.session_state["page"] = asked if asked in PAGES else PAGES[0]
page = st.radio("Section", PAGES, horizontal=True, label_visibility="collapsed",
                key="page", format_func=lambda p: f"{CHAPTERS[p][0]} {SHORT.get(p, p)}")
st.query_params["page"] = page


# ============================================================
# Overview: the hook - our strongest finding, stated first
# ============================================================

def gap_chart(gap: pd.DataFrame) -> alt.LayerChart:
    """FBI count as a wide dark bar, the city feed as an amber bar inside it."""
    x = alt.X("year:O", title=None, axis=alt.Axis(labelAngle=0))
    tip = [alt.Tooltip("year:O", title="Year"),
           alt.Tooltip("fbi_reported:Q", title="Reported to FBI"),
           alt.Tooltip("city_feed:Q", title="In city feed"),
           alt.Tooltip("missing_from_feed:Q", title="Missing from feed")]
    fbi = alt.Chart(gap).mark_bar(color="#cdb495", size=34, cornerRadiusTopLeft=3,
                                  cornerRadiusTopRight=3).encode(
        x=x, y=alt.Y("fbi_reported:Q", title="Murders"), tooltip=tip)
    feed = alt.Chart(gap).mark_bar(color="#e3a008", size=16, cornerRadiusTopLeft=2,
                                   cornerRadiusTopRight=2).encode(
        x=x, y="city_feed:Q", tooltip=tip)
    return (fbi + feed).properties(height=330)


if page == "Overview":
    city = load_city_by_year()
    stats = headline_stats(s)
    if city is not None:
        gap = cleaning.fbi_vs_city(s, city)
        gap = gap[gap["year"] != PARTIAL_YEAR]
        fbi, feed = int(gap["fbi_reported"].sum()), int(gap["city_feed"].sum())
        span = year_span(gap)
        html(f'<div class="hero"><div class="tape"></div>'
             f'<div class="mono kicker">Case file &nbsp;·&nbsp; Dallas homicide '
             f'&nbsp;·&nbsp; {span}</div>'
             f'<div class="big">{feed / fbi:.0%}</div>'
             f'<p class="claim">of the murders Dallas reported to the FBI appear in the '
             f'city\'s public crime feed.</p>'
             f'<p class="sub">{fbi:,} reported to the FBI. {feed:,} in the open data. '
             f'{fbi - feed:,} missing, and no public document says why. Anyone studying '
             f'Dallas homicide from the open data alone starts with about half the '
             f'picture.</p></div>')
        shown = feed / fbi
        html(f'<div style="display:flex;height:64px;border-radius:10px;overflow:hidden;'
             f'margin:8px 0 6px;font-family:Fraunces,serif;font-size:26px;font-weight:700">'
             f'<div style="width:{shown:.1%};background:#e3a008;color:#1f1a16;display:flex;'
             f'align-items:center;padding-left:20px">{shown:.0%} in city data</div>'
             f'<div style="width:{1 - shown:.1%};background:#4e3d2e;color:#fbf7f0;'
             f'display:flex;align-items:center;justify-content:flex-end;padding-right:20px">'
             f'{1 - shown:.0%} missing</div></div>'
             f'<div class="mono" style="color:#7d6650;margin-bottom:28px">Out of every '
             f'murder Dallas reported to the FBI, {span}</div>')
        a, b, c = st.columns(3)
        a.metric(f"Reported to the FBI, {span}", f"{fbi:,}")
        b.metric(f"In the city's public feed, {span}", f"{feed:,}")
        c.metric(f"Missing from the feed, {span}", f"{fbi - feed:,}")
        st.write("")
        st.altair_chart(gap_chart(gap))
        st.caption("Tall bar: murders reported to the FBI. Gold bar: murders in the "
                   "city's public data. Sources: FBI (via Murder Accountability Project), "
                   "Dallas OpenData.")
    else:
        chapter("Overview", f"{stats['unsolved']:,} Dallas murders went uncleared, net.",
                year_span(complete_years(s)))
        st.info(cleaning.CITY_MISSING)

    html('<h2 style="margin-top:48px">Today\'s briefing</h2>')
    cards([(f"{minutes}′", step, where) for minutes, (step, where)
           in zip(["0–1", "1–5", "5–8", "8–10"], findings.BRIEFING)], per_row=4)


# ============================================================
# What we can't claim: the honesty section
# ============================================================

if page == "What We Can't Claim":
    chapter(page, "What we can't claim",
            "Everything here is a link in the data, not proof of a cause.")
    st.markdown("\n".join(f"- {item}" for item in findings.CANT_CLAIM))
    html('<h2 style="margin-top:40px">Other things that could explain it</h2>')
    cards([(f"{i:02d}", name, text)
           for i, (name, text) in enumerate(findings.CONFOUNDERS, 1)])
    if findings.CROSS_EXAM:
        html('<h2 style="margin-top:24px">Tough questions, and our answers</h2>')
        for attack, response in findings.CROSS_EXAM:
            html(f'<div class="quote">{attack}</div>')
            st.markdown(f"**Our answer.** {response}")


# ============================================================
# Series: slider-filtered chart + the suspicious-year annotation
# ============================================================

def series_chart(view: pd.DataFrame, flagged: int,
                 arrests: pd.DataFrame | None = None) -> alt.LayerChart:
    """Gold: FBI clearance. Teal: Post's closed-by-arrest share. Partial year marked."""
    complete = view[view["year"] != PARTIAL_YEAR]
    partial = view[view["year"] == PARTIAL_YEAR]
    x = alt.X("year:Q", title="Year", axis=alt.Axis(format="d"))
    y = alt.Y("clearance_pct:Q", title="Solved (%)", scale=alt.Scale(domain=[0, 100]))
    tip = [alt.Tooltip("year:Q", format="d"), "reported:Q", "cleared:Q",
           alt.Tooltip("clearance_pct:Q", title="FBI solved %", format=".1f")]

    layers = [alt.Chart(complete).mark_line(point=True, color="#e3a008")
              .encode(x=x, y=y, tooltip=tip)]
    if len(partial):
        layers.append(alt.Chart(partial).mark_point(filled=False, size=90, color="#e3a008")
                      .encode(x=x, y=y, tooltip=tip))
    if arrests is not None and len(arrests):
        layers.append(alt.Chart(arrests).mark_line(point={"color": "#2b7a8c"}, color="#2b7a8c", strokeWidth=3)
                      .encode(x=x, y="arrest_pct:Q",
                              tooltip=[alt.Tooltip("year:Q", format="d"),
                                       alt.Tooltip("post_cases:Q", title="Post cases"),
                                       alt.Tooltip("post_arrests:Q", title="Arrests"),
                                       alt.Tooltip("arrest_pct:Q", title="Arrest %",
                                                   format=".1f")]))
    if view["year"].eq(flagged).any():
        layers.append(alt.Chart(pd.DataFrame({"year": [flagged]}))
                      .mark_rule(strokeDash=[4, 4], color="gray").encode(x=x))
    return alt.layer(*layers).properties(height=420)


if page == "Series":
    stats = headline_stats(s)
    cs = complete_years(s)
    early = cs[cs["year"] < cs["year"].min() + 10]
    recent = cs.tail(6)
    chapter(page, "Dallas used to solve nearly every murder.",
            f"{early['clearance'].mean():.0%} solved in {year_span(early)}. Under half in "
            f"{int((recent['clearance'] < 0.5).sum())} of the last {len(recent)} years.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Unsolved, all years", f"{stats['unsolved']:,}",
              help="Sum of reported − cleared, complete years only. The FBI counts "
                   "prior-year cases in a year's cleared column, so this is net.")
    c2.metric(f"Worst year · {stats['worst_pct']:.0f}% cleared", f"{stats['worst_year']}")
    c3.metric(f"Best year · {stats['best_pct']:.0f}% cleared", f"{stats['best_year']}")

    lo, hi = int(s.year.min()), int(s.year.max())
    years = st.slider("Years", lo, hi, (lo, hi))
    full = full_range(s.drop(columns="clearance_pct"), lo, hi)   # missing year -> NaN, line breaks
    full["clearance_pct"] = full["clearance"] * 100
    view = full.reset_index().query("@years[0] <= year <= @years[1]")

    reasons = suspicious_years(s.set_index("year"))
    flagged, why = reasons[0]
    arrests = None
    points = load_points()
    if points is not None:
        arrests = cleaning.fbi_vs_post(s, points)
        arrests = arrests[arrests["year"] < arrests["year"].max()]    # last year is partial
        arrests = arrests[arrests["year"].between(*years)]
        arrests["arrest_pct"] = arrests["post_arrests"] / arrests["post_cases"] * 100
    st.altair_chart(series_chart(view, flagged, arrests))
    html('<div class="mono" style="margin-top:-6px"><span style="color:#b07d00">━ FBI: '
         'reported solved</span> &nbsp;&nbsp; <span style="color:#2b7a8c">━ Washington '
         'Post: closed by arrest</span></div>')
    st.caption(f"The FBI counts a case solved in the year it closes, including old cases and "
               "ones closed without an arrest. The Post counts only arrests, 2007–2016. "
               f"Open circle: {PARTIAL_YEAR} isn't finished. Dashed line: {flagged}.")
    st.markdown(f"**Odd year: {flagged}.** {why}")
    with st.expander("Other odd years"):
        for year, reason in reasons[1:]:
            st.markdown(f"- **{year}:** {reason}")

    st.download_button("Download the series (CSV)", s.drop(columns="clearance_pct")
                       .to_csv(index=False), "dallas_series.csv", "text/csv")


# ============================================================
# Map: week 10's map, rebuilt for the years picked on the slider
# ============================================================

if page == "Map":
    chapter(page, "Where it happened.",
            "Dallas murders, 2007–2017, colored by solved or unsolved.")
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
                   f"no arrest. {last} only runs to April. Source: Washington Post.")
    elif MAP_FILE.exists():
        # deck 14 uses components.html; Streamlit 1.68 deprecates it for st.iframe
        st.iframe(MAP_FILE, height=600)
        st.caption(f"{EXPECTED_MARKERS:,} Dallas homicides, 2007 to early 2017. "
                   f"{OPEN_COLOR.title()} = open / no arrest. Source: Washington Post "
                   "(its own disposition, not the FBI definition).")
    else:
        st.warning(f"{MAP_FILE.relative_to(ROOT)} is missing on this machine. "
                   "Run `python -m src.get_data` then `python -m src.casemap`.")

    html('<h3 style="margin-top:36px">Police beats with the most murders</h3>')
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
    chapter(page, "Every percent is real cases.",
            "Move the sliders to see what a different solve rate would have meant.")
    html('<h3>What if Dallas solved a different share of murders?</h3>')
    rate = st.slider("Solve rate %", 30, 90, 62)
    cs = complete_years(s)
    extra = extra_cleared(cs, rate)
    st.metric(f"More cases solved at {rate}%, {year_span(cs)}", f"{int(extra.sum()):,}")
    st.caption("An estimate, not a promise: same murders, only the solve rate changes. "
               f"{PARTIAL_YEAR} left out because it isn't finished.")

    html('<h3 style="margin-top:40px">What about home prices and jobs?</h3>')
    st.write("Each dot is one year: Dallas's solve rate next to home prices or "
             "unemployment that year.")
    extra = load_extra()
    if extra is None:
        st.info("reports/fred_dallas.csv not found. Run `python -m src.get_extra` "
                "(no API key needed), then reload.")
    else:
        factors = {"Home price index (Dallas-Plano-Irving, 1995 Q1 = 100)": "home_price_index",
                   "Dallas County unemployment rate (%)": "county_unemployment"}
        label = st.selectbox("Compare with", list(factors))
        col = factors[label]
        fit = association(s, extra, col)
        rows = fit["rows"]

        points = alt.Chart(rows).mark_circle(size=90, color="#e3a008", opacity=.9).encode(
            x=alt.X(f"{col}:Q", title=label, scale=alt.Scale(zero=False)),
            y=alt.Y("clearance_pct:Q", title=FBI_LABEL, scale=alt.Scale(domain=[0, 100])),
            tooltip=[alt.Tooltip("year:Q", format="d"),
                     alt.Tooltip(f"{col}:Q", format=".1f"),
                     alt.Tooltip("clearance_pct:Q", title="clearance %", format=".1f")])
        line = points.transform_regression(col, "clearance_pct").mark_line(color="#2b7a8c", strokeWidth=2)
        st.altair_chart(points + line)

        a, b, c = st.columns(3)
        a.metric(f"Years compared, {year_span(rows)}", f"{fit['n']}")
        b.metric("How closely they move (−1 to +1)", f"{fit['r']:+.2f}")
        c.metric("Change in solve rate per step", f"{fit['slope']:+.2f}")

        lo, hi = float(rows[col].min()), float(rows[col].max())
        value = st.slider(f"What if {label.split(' (')[0].lower()} had been…", lo, hi,
                          float(rows[col].median()))
        pct = fitted_clearance(fit, value)
        st.metric("Solve rate the trend line gives",
                  f"{pct:.0f}%",
                  f"≈ {int(extra_cleared(rows, pct).sum()):,} more cleared over "
                  f"{year_span(rows)}", delta_color="off")
        st.caption("A link, not a cause. Both numbers change slowly over decades, so this "
                       "is weak proof. Source: FRED.")


# ============================================================
# Model: week 13's importances + our three careful sentences
# ============================================================

if page == "Model":
    chapter(page, "Time and place don't predict a cold case.",
            "Our models did no better than guessing. The details that matter most "
            "aren't in the public data.")
    imp = load_importances()
    notes = read_text_if_exists(MODEL_NOTES_FILE)
    if imp is None:
        st.warning(f"{IMPORTANCES_FILE.relative_to(ROOT)} is not in reports/ yet. "
                   "Run the week-13 model script, then reload.")
    else:
        st.bar_chart(imp.sort_values(ascending=False).head(10), horizontal=True,
                     sort=False, x_label="Importance (what the decision tree leaned on)")
    if notes is None:
        st.warning(f"{MODEL_NOTES_FILE.relative_to(ROOT)} is not in reports/ yet. "
                   "It holds the three sentences about what predicts a cold case.")
    else:
        body = notes.split("\n", 1)[1] if notes.startswith("# ") else notes
        st.markdown(body)


if page == "Recommendations":
    chapter(page, "What could help lower the homicide rate.", findings.PITCH)
    html(f'<div class="quote" style="font-size:19px">{findings.CAVEAT}</div>')
    for i, rec in enumerate(findings.RECOMMENDATIONS, 1):
        html(f'<div class="card" style="margin-bottom:18px"><div class="n">{i:02d}</div>'
             f'<h4>{rec["title"]}</h4>'
             f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:28px;'
             f'margin-top:12px"><div><div class="mono" style="color:#7d6650">What we found'
             f'</div><p style="margin-top:6px">{rec["found"]}</p></div>'
             f'<div><div class="mono" style="color:#9a6400">What we suggest</div>'
             f'<p style="margin-top:6px">{rec["do"]}</p></div></div>'
             f'<div class="mono" style="color:#7d6650;margin-top:16px">Evidence → '
             f'{rec["see"]}</div></div>')


if page == "Use & Next Steps":
    chapter(page, "The handoff.",
            "How to use this, and what to study next.")
    html('<h3>How to use it</h3>')
    cards([(f"{i:02d}", title, text) for i, (title, text) in enumerate(findings.USES, 1)])
    html('<h3 style="margin-top:20px">What to study next</h3>')
    st.markdown("\n".join(f"- {item}" for item in findings.FURTHER_RESEARCH))


# ============================================================
# Methodology (stretch): definitions, sources, the week-12 factor result
# ============================================================

if page == "Methodology":
    chapter(page, "Methodology.", "How we did it, so anyone can check.")
    st.markdown(read_text_if_exists(SOURCES_FILE) or "reports/SOURCES.md is missing.")
    ols = read_text_if_exists(ROOT / OLS_OUT)
    if ols:
        st.subheader("Week 12: clearance vs. poverty rate (OLS)")
        st.code(ols.split("=== PRIMARY ===")[0].strip(), language=None)


# ============================================================
# Data Sources: where every number comes from (text in src/sources.py)
# ============================================================

if page == "Data Sources":
    chapter(page, "Where every number comes from.", INTRO)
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
    chapter(page, "Two sources, two counts.",
            "Where the data doesn't match, what we fixed, and the tools we used.")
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


# ============================================================
# Briefing controls + footer, on every page
# ============================================================

def go_to(target: str) -> None:
    st.session_state["page"] = target


i = PAGES.index(page)
st.write("")
back, _, ahead = st.columns([1, 2, 1])
if i > 0:
    back.button(f"← {CHAPTERS[PAGES[i - 1]][0]} {PAGES[i - 1]}", on_click=go_to,
                args=(PAGES[i - 1],), width="stretch")
if i < len(PAGES) - 1:
    ahead.button(f"{CHAPTERS[PAGES[i + 1]][0]} {PAGES[i + 1]} →", on_click=go_to,
                 args=(PAGES[i + 1],), width="stretch")
html('<div class="footer"><i>Every claim stated as an association. Every number '
     'reproducible from the repo. No victim names, aggregate analysis only.</i>'
     '<span class="mono">Forensic Four · Peter · Utsab · David · Noel</span></div>')
