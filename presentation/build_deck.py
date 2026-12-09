"""Build the final-presentation slide deck from the site's numbers file.

Every figure on a slide is read from site/data/site.json (written by
`python -m src.site_data`) or, for library versions, from requirements.txt.
Nothing is typed in by hand, so the deck and the site can't disagree.

    python presentation/build_deck.py
writes presentation/Dallas_Clearance_Project.pptx
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION, XL_MARKER_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt
from pptx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
D = json.loads((ROOT / "site" / "data" / "site.json").read_text(encoding="utf-8"))
REQS = dict(
    line.strip().split("==")
    for line in (ROOT / "requirements.txt").read_text().splitlines()
    if "==" in line
)
OUT = ROOT / "presentation" / "Dallas_Clearance_Project.pptx"

# The site's palette (site/assets/site.js): black ink, red only for uncleared or missing.
INK = RGBColor(0x11, 0x11, 0x11)
BODY = RGBColor(0x26, 0x26, 0x26)
MUTED = RGBColor(0x6B, 0x6B, 0x6B)
RULE = RGBColor(0xE2, 0xE2, 0xE2)
RED = RGBColor(0xB3, 0x26, 0x1E)
RED_WASH = RGBColor(0xF7, 0xE3, 0xE1)
GRAY = RGBColor(0xC9, 0xC9, 0xC9)
MID = RGBColor(0x8A, 0x8A, 0x8A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

SERIF = "Georgia"                  # body and headlines, ships with Windows and Mac Office
SANS = "Franklin Gothic Book"      # labels, like the site's Libre Franklin
SANS_BOLD = "Franklin Gothic Demi"

W, H = 13.333, 7.5
M = 0.6

# ---------- number formats (same rules as site.js) ----------

def n(v):
    return f"{round(v):,}"

def pct(v):           # 0-1 share
    return f"{v * 100:.1f}%"

def pct1(v):          # already a percent
    return f"{v:.1f}%"

def r(v):
    return ("−" if v < 0 else "+") + f"{abs(v):.2f}"

def p3(v):
    return "< 0.001" if v < 0.001 else f"{v:.3f}"


# ---------- drawing helpers ----------

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]
_count = 0


def text(slide, x, y, w, h, paras, size=16, font=SERIF, color=BODY, bold=False,
         italic=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, space_after=0,
         line_spacing=None, name=None):
    """paras: str, or list of paragraphs; a paragraph is str or list of (text, opts) runs."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    if isinstance(paras, str):
        paras = [paras]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if space_after:
            p.space_after = Pt(space_after)
        if line_spacing:
            p.line_spacing = line_spacing
        runs = [(para, {})] if isinstance(para, str) else para
        for t, o in runs:
            run = p.add_run()
            run.text = t
            f = run.font
            f.name = o.get("font", font)
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.italic = o.get("italic", italic)
            f.color.rgb = o.get("color", color)
    return tb


def hline(slide, x, y, w, color=INK, weight=0.75):
    ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x), Inches(y), Inches(x + w), Inches(y))
    ln.line.color.rgb = color
    ln.line.width = Pt(weight)
    st = ln._element.find(qn("p:style"))
    if st is not None:
        ln._element.remove(st)
    return ln


def rect(slide, x, y, w, h, fill, line=None):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(0.75)
    s.shadow.inherit = False
    return s


def new_slide(kicker, headline, source, notes, kicker_red=False, dek=None):
    """Newspaper page: masthead, kicker, headline, optional dek, source line, notes."""
    global _count
    _count += 1
    s = prs.slides.add_slide(BLANK)
    text(s, M, 0.32, 6, 0.3, "The Dallas Clearance Project", size=13, font=SANS_BOLD, color=INK)
    text(s, W - M - 6, 0.34, 6, 0.3, "Forensic Four · ITSS/OPRE 3312 · December 9, 2026",
         size=11, font=SANS, color=MUTED, align=PP_ALIGN.RIGHT)
    hline(s, M, 0.72, W - 2 * M, INK, 1.5)
    text(s, M, 0.95, 9, 0.3, kicker.upper(), size=12, font=SANS_BOLD,
         color=RED if kicker_red else MUTED)
    if headline:
        text(s, M, 1.28, W - 2 * M, 0.9, headline, size=30, font=SERIF, color=INK, bold=True,
             line_spacing=0.95)
    if dek:
        text(s, M, 2.22, W - 2 * M, 0.45, dek, size=17, italic=True, color=MUTED)
    hline(s, M, 6.78, W - 2 * M, RULE, 0.75)
    text(s, M, 6.88, W - 2 * M - 0.8, 0.45, source, size=10, font=SANS, color=MUTED)
    text(s, W - M - 0.6, 6.88, 0.6, 0.3, str(_count), size=10, font=SANS, color=MUTED,
         align=PP_ALIGN.RIGHT)
    s.notes_slide.notes_text_frame.text = notes
    return s


def stat(slide, x, y, w, big, label, red=False, big_size=54, label_size=15):
    text(slide, x, y, w, 0.9, big, size=big_size, font=SERIF, bold=True, color=RED if red else INK)
    text(slide, x, y + big_size / 72 * 1.15, w, 0.9, label, size=label_size, color=BODY)


def row(slide, x, y, w, big, title, small=None, red=False, big_w=1.35, big_size=30):
    """A scannable row like the site's .rows: big figure on the left, label on the right."""
    text(slide, x, y - 0.06, big_w, 0.55, big, size=big_size, bold=True,
         color=RED if red else INK, anchor=MSO_ANCHOR.TOP)
    paras = [[(title, {"bold": True, "color": INK, "size": 16})]]
    if small:
        paras.append([(small, {"size": 13, "color": MUTED})])
    text(slide, x + big_w + 0.15, y, w - big_w - 0.15, 0.6, paras, font=SERIF)


def rail(slide, x, y, w, big, label, small=None, red=False, big_size=28):
    """Right-hand figure rail: big number, label under it."""
    text(slide, x, y, w, 0.5, big, size=big_size, bold=True, color=RED if red else INK)
    paras = [[(label, {"color": INK, "size": 14, "bold": True})]]
    if small:
        paras.append([(small, {"color": MUTED, "size": 13})])
    text(slide, x, y + big_size / 72 * 1.2, w, 0.6, paras)


def style_chart(chart, legend=False, size=11):
    chart.font.name = SANS
    chart.font.size = Pt(size)
    chart.font.color.rgb = MUTED
    chart.has_title = False
    chart.has_legend = legend
    if legend:
        chart.legend.position = XL_LEGEND_POSITION.TOP
        chart.legend.include_in_layout = False
        chart.legend.font.size = Pt(size)
        chart.legend.font.color.rgb = BODY
    try:
        va = chart.value_axis
        va.has_major_gridlines = True
        va.major_gridlines.format.line.color.rgb = RULE
        va.format.line.fill.background()
        va.tick_labels.font.color.rgb = MUTED
        ca = chart.category_axis
        ca.has_major_gridlines = False
        ca.format.line.color.rgb = GRAY
        ca.tick_labels.font.color.rgb = MUTED
    except (ValueError, AttributeError):
        pass


# ======================================================================
# Data pulled from site.json
# ======================================================================
hd = D["headline"]
series = [x for x in D["series"] if x["year"] != D["partial_year"]]
gp = D["gaps"]
gs = gp["summary"]
dart = D["outside"]["dart"]
fac = D["factor"]
mod = D["model"]
wp = D["wapo"]
dial = D["dial"]
src = {x["name"].split(" (")[0]: x for x in D["sources"]["list"]}
SRC_MAP = "Murder Accountability Project (FBI counts, Dallas PD), accessed 2026-10-28"
built = f"Numbers from site/data/site.json, built {D['built']} by src/site_data.py"

# ======================================================================
# 1. Title
# ======================================================================
s = new_slide(
    f"Dallas homicide, {hd['years']}",
    None,
    f"Source: {SRC_MAP}. FBI definition of cleared: an arrest, or closed by “exceptional means.” {built}.",
    notes=(
        "Open with the one sentence on the slide, then let the numbers carry it.\n\n"
        f"From {hd['then']['years']}, Dallas police reported {n(hd['then']['reported'])} murders and cleared "
        f"{n(hd['then']['cleared'])}: {pct1(hd['then']['pct'])}. From {hd['now']['years']} they reported "
        f"{n(hd['now']['reported'])} and cleared {n(hd['now']['cleared'])}: {pct1(hd['now']['pct'])}. Across all "
        f"{hd['years']}, {n(hd['unsolved'])} more murders were reported than cleared.\n\n"
        "Say the ground rules once, early, because a data-science audience will hold us to them: "
        "aggregate data only, no victim names anywhere, and every finding is an association, never a cause. "
        "Every number in this deck and on the site comes from one generated file, site/data/site.json.\n\n"
        "Team: Peter, Utsab, David and Noel.\n\n"
        "Then switch to the site's front page (The Story) for the first chart."
    ),
)
text(s, M, 1.3, 11.2, 2.2,
     "Dallas police once cleared nine in ten murders. In the last decade, it was about half.",
     size=44, bold=True, color=INK, line_spacing=0.92)
text(s, M, 3.5, 11, 0.5, "The public data can’t fully explain why. Here is what it does show, "
     "where it falls short, and what Dallas could track to find out.", size=18, italic=True, color=MUTED)
y = 4.5
cw = (W - 2 * M - 0.8) / 3
stat(s, M, y, cw, pct1(hd["then"]["pct"]),
     f"cleared in {hd['then']['years']}\n({n(hd['then']['cleared'])} of {n(hd['then']['reported'])})")
stat(s, M + cw + 0.4, y, cw, pct1(hd["now"]["pct"]),
     f"cleared in {hd['now']['years']}\n({n(hd['now']['cleared'])} of {n(hd['now']['reported'])})")
stat(s, M + 2 * (cw + 0.4), y, cw, n(hd["unsolved"]),
     f"more murders reported than cleared, {hd['years']}", red=True)
text(s, M, 6.35, W - 2 * M, 0.3, "Forensic Four: Peter, Utsab, David and Noel", size=12, font=SANS, color=BODY)

# ======================================================================
# 2. The question and the headline chart
# ======================================================================
s = new_slide(
    "The question",
    "What does public data say about why Dallas clears fewer murders than it used to?",
    f"Source: {SRC_MAP}. Share of murders reported each year that were cleared (FBI definition). "
    f"{D['partial_year']} is a partial year and not shown.",
    notes=(
        "This is the site's first chart (The Story page). Gray is the share cleared, red is the share left "
        "uncleared, one bar per year.\n\n"
        f"Best year: {hd['best_year']}, {pct1(hd['best_pct'])} cleared. Worst year: {hd['worst_year']}, "
        f"{pct1(hd['worst_pct'])}. The latest full year, {hd['latest_year']}, cleared {hd['latest_cleared']} of "
        f"{hd['latest_reported']}: {pct1(hd['latest_pct'])}.\n\n"
        "Caveat for the room: the FBI's cleared count in a year can include murders from earlier years, so a "
        "single year's rate is not a cohort rate. We say that on the Sources page too.\n\n"
        f"{D['partial_year']} is left out because the year is still being reported."
    ),
)
cd = CategoryChartData()
cd.categories = [str(x["year"]) for x in series]
cd.add_series("Cleared", [round(x["clearance"] * 100, 1) for x in series])
cd.add_series("Not cleared", [round((1 - x["clearance"]) * 100, 1) for x in series])
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED_100, Inches(M), Inches(2.3), Inches(8.9),
                        Inches(4.35), cd)
ch = gf.chart
style_chart(ch, legend=True)
ch.plots[0].gap_width = 25
ch.plots[0].overlap = 100
for ser, col in zip(ch.series, (GRAY, RED)):
    ser.format.fill.solid()
    ser.format.fill.fore_color.rgb = col
ch.category_axis.tick_label_position  # keep default
ch.category_axis.tick_labels.font.size = Pt(10)
ch.value_axis.tick_labels.number_format = '0%'
ch.value_axis.tick_labels.number_format_is_linked = False
cx = M + 9.25
cwid = W - M - cx
rail(s, cx, 2.4, cwid, pct1(hd["best_pct"]), f"Best year, {hd['best_year']}")
rail(s, cx, 3.45, cwid, pct1(hd["worst_pct"]), f"Worst year, {hd['worst_year']}", red=True)
rail(s, cx, 4.5, cwid, pct1(hd["latest_pct"]), f"Latest full year, {hd['latest_year']}",
     f"{hd['latest_cleared']} of {hd['latest_reported']} cleared")
text(s, cx, 5.95, cwid, 0.5, "Red: the share left uncleared.", size=13, italic=True, color=MUTED)

# ======================================================================
# 3. The homicide rate
# ======================================================================
rates = [x for x in D["outside"]["table"] if x["year"] >= 2005 and x["year"] <= hd["latest_year"]]
rv = [x for x in rates if x["rate_per_100k"] is not None]
lo = min(rv, key=lambda x: x["rate_per_100k"])
hi = max(rv, key=lambda x: x["rate_per_100k"])
first, last = rv[0], rv[-1]
s = new_slide(
    "The homicide rate",
    f"Murders per 100,000 residents fell to {lo['rate_per_100k']} in {lo['year']}, "
    f"then rose to {hi['rate_per_100k']} in {hi['year']}",
    "Sources: FBI murders via Murder Accountability Project ÷ City of Dallas population, U.S. Census "
    "Bureau ACS 1-year (B01003). 2020 is blank: the Census Bureau withdrew that year’s 1-year release.",
    notes=(
        "The professor's question is about the homicide rate, so put it on the table before talking about "
        "clearance.\n\n"
        f"Rate = FBI murder count divided by the Census city population. {first['year']}: "
        f"{first['rate_per_100k']}. Low: {lo['year']}, {lo['rate_per_100k']}. High: {hi['year']}, "
        f"{hi['rate_per_100k']}. {last['year']}: {last['rate_per_100k']}.\n\n"
        "2020 is blank on purpose. The Census Bureau did not release standard 1-year ACS estimates for 2020, "
        "so there is no population to divide by. We did not interpolate.\n\n"
        "The rate starts in 2005 because that is the first ACS 1-year year."
    ),
)
cd = CategoryChartData()
cd.categories = [str(x["year"]) for x in rates]
cd.add_series("Murders per 100,000", [x["rate_per_100k"] for x in rates])
gf = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(M), Inches(2.3), Inches(8.9), Inches(4.35), cd)
ch = gf.chart
style_chart(ch)
ser = ch.series[0]
ser.format.line.color.rgb = INK
ser.format.line.width = Pt(2.5)
ser.smooth = False
ser.marker.style = XL_MARKER_STYLE.CIRCLE
ser.marker.size = 6
ser.marker.format.fill.solid()
ser.marker.format.fill.fore_color.rgb = INK
ser.marker.format.line.color.rgb = INK
ch.value_axis.minimum_scale = 0
ch.value_axis.maximum_scale = 20
# show "no data" gap rather than zero
from pptx.oxml.ns import qn
_c = ch._chartSpace.chart
_db = _c.find(qn("c:dispBlanksAs"))
if _db is None:
    from lxml import etree
    _db = etree.SubElement(_c, qn("c:dispBlanksAs"))
    _pv = _c.find(qn("c:plotVisOnly"))
    if _pv is not None:
        _pv.addnext(_db)
_db.set("val", "gap")
rail(s, cx, 2.4, cwid, str(first["rate_per_100k"]), f"In {first['year']}")
rail(s, cx, 3.45, cwid, str(lo["rate_per_100k"]), f"Low, {lo['year']}")
rail(s, cx, 4.5, cwid, str(hi["rate_per_100k"]), f"High, {hi['year']}")
rail(s, cx, 5.55, cwid, str(last["rate_per_100k"]), f"In {last['year']}, the latest full year")

# ======================================================================
# 4. The gaps: chart
# ======================================================================
gt = [x for x in gp["table"] if x["fbi_murders"] is not None]
s = new_slide(
    "The gaps in the public data",
    f"About half of Dallas’s murders don’t appear in the city’s own public data",
    f"City: Dallas OpenData Police Incidents (qv6i-rri7), downloaded {D['fetched']['city']}; rows labeled murder "
    f"or homicide. FBI: Murder Accountability Project. 2014 (feed starts June 1) and {D['partial_year']} are partial.",
    kicker_red=True,
    notes=(
        "Switch to the site: The Gaps page.\n\n"
        f"For {gs['years']} the FBI counts {n(gs['fbi_murders'])} Dallas murders. The city's public incident feed "
        f"lists {n(gs['city_rows'])} murder or homicide rows for the same years: {pct(gs['share'])}. That leaves "
        f"{n(gs['missing'])} murders the FBI counts that the public data doesn't list.\n\n"
        "We document this gap; we don't explain it away. The city's portal itself says rows are filtered for "
        "privacy, some homicides are first coded as other offenses and reclassified later, and that the police "
        "department's Crime Analytics Dashboard is the authoritative source. We can't test which of those "
        "explains the gap because the filtering happens before publication.\n\n"
        "Gray is what's in the public data; red is what's reported to the FBI but missing from it."
    ),
)
cd = CategoryChartData()
cd.categories = [str(x["year"]) for x in gt]
cd.add_series("In the public data", [x["city_rows"] for x in gt])
cd.add_series("Reported to the FBI, not in the public data", [x["fbi_murders"] - x["city_rows"] for x in gt])
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED, Inches(M), Inches(2.3), Inches(8.9), Inches(4.35), cd)
ch = gf.chart
style_chart(ch, legend=True)
ch.plots[0].gap_width = 45
ch.plots[0].overlap = 100
ch.series[0].format.fill.solid()
ch.series[0].format.fill.fore_color.rgb = GRAY
ch.series[1].format.fill.solid()
ch.series[1].format.fill.fore_color.rgb = RED_WASH
ch.series[1].format.line.color.rgb = RED
ch.series[1].format.line.width = Pt(1)
stat(s, cx, 2.4, cwid, n(gs["missing"]),
     f"murders the FBI counts that the public data doesn’t list, {gs['years']}", red=True, big_size=50)
text(s, cx, 4.55, cwid, 1.6, [
    [(f"{n(gs['city_rows'])}", {"bold": True, "color": INK}), (f" public rows vs. {n(gs['fbi_murders'])} FBI "
     f"murders: {pct(gs['share'])} of the FBI count.", {})],
], size=15)

# ======================================================================
# 5. The gaps: list
# ======================================================================
s = new_slide(
    "The gaps in the public data",
    "Eight gaps we documented instead of explaining away",
    f"Sources: Dallas OpenData Police Incidents ({n(gp['city_total'])} murder/homicide rows, downloaded "
    f"{D['fetched']['city']}); Washington Post Unsolved Homicide Database; U.S. Census ACS; FTA National Transit Database.",
    notes=(
        "Walk the three big ones, then point at the five smaller ones and say they're all on the Gaps page "
        "with the full year-by-year table.\n\n"
        f"1. {n(gs['missing'])} murders missing from the public feed ({gs['years']}).\n"
        "2. Three definitions of solved: the FBI counts a clearance by arrest or exceptional means, the "
        "Washington Post records Closed by arrest / Closed without arrest / Open, and the city feed has its own "
        "status field. Every chart names which one it uses.\n"
        f"3. {gp['homicide_label']} rows are labeled HOMICIDE rather than MURDER, starting in "
        f"{gp['homicide_label_first_year']}. A search for MURDER alone misses them. We search both.\n\n"
        f"Smaller: {gp['no_nibrs']} rows from 2014 to 2016 have no crime category, so we filter on the offense "
        f"text. {gp['duplicates']} extra rows come from incidents listed more than once; we report rows and "
        f"incidents. In the Washington Post file, age, sex and race are 'Unknown' for {n(wp['unknown_age'])} of "
        f"{n(wp['cases'])} Dallas cases, and there's no weapon or victim-offender relationship. The Census has no "
        "2020 1-year release and nothing before 2005. DART serves 13 cities, but murders are Dallas only."
    ),
)
col_w = (W - 2 * M - 0.6) / 2
lx, rx = M, M + col_w + 0.6
text(s, lx, 2.3, col_w, 0.3, "THE THREE BIGGEST", size=12, font=SANS_BOLD, color=INK)
hline(s, lx, 2.65, col_w, INK, 0.75)
row(s, lx, 2.85, col_w, n(gs["missing"]), "murders the FBI counts that the public data doesn’t list",
    "We can’t test why: filtering happens before publication.", red=True)
row(s, lx, 4.0, col_w, "3", "definitions of “solved”",
    "FBI, Washington Post and city differ. Every chart names its own.")
row(s, lx, 5.15, col_w, str(gp["homicide_label"]),
    f"rows labeled “HOMICIDE,” not “MURDER,” since {gp['homicide_label_first_year']}",
    "A “MURDER” search misses them. We search both.")
text(s, rx, 2.3, col_w, 0.3, "FIVE SMALLER ONES", size=12, font=SANS_BOLD, color=INK)
hline(s, rx, 2.65, col_w, INK, 0.75)
small = [
    (str(gp["no_nibrs"]), "rows from 2014–2016 with no crime category", "We filter on the offense text instead."),
    (str(gp["duplicates"]), "extra rows from incidents listed twice", "We report rows and incidents."),
    (n(wp["unknown_age"]), "Post cases: age, sex, race “Unknown”",
     f"All {n(wp['cases'])} Dallas cases. No weapon field either."),
    ("2020", "missing from the Census", "No 1-year release; none before 2005. Left blank."),
    ("13", "cities served by DART", "Ridership is regional; murders are Dallas only."),
]
for i, (b, t, sm) in enumerate(small):
    row(s, rx, 2.85 + i * 0.76, col_w, b, t, sm, big_size=22, big_w=1.2)

# ======================================================================
# 6. Cleaning
# ======================================================================
s = new_slide(
    "How we cleaned it",
    "Twelve problems in five public datasets, each fixed by a script anyone can rerun",
    "Source: site Cleaning page; src/get_data.py, src/fetch_city.py, src/get_census.py, src/get_dart.py, "
    "src/series.py, src/site_data.py. Row count: data/map_ucr.csv (Murder Accountability Project UCR65_25).",
    notes=(
        "Switch to the site: the Cleaning page.\n\n"
        "The pipeline: download five sources and cache them; clean (filter, fix types, drop names); reduce the "
        "Murder Accountability Project file from 186,519 rows to one row per year, 61 years from 1965 to 2025; "
        "test (a regression and three models); and publish one numbers file that feeds the site and this deck.\n\n"
        "The four fixes that mattered most:\n"
        "- Four agencies are named Dallas in the FBI file. We filter on the agency ID TXDPD00 (pandas).\n"
        "- Two labels for murder: we match both MURDER and HOMICIDE in SQL.\n"
        "- The raw Washington Post file has victim names. We drop them the moment the file loads (pandas).\n"
        "- The current year is still being reported, so we mark it partial and leave it out of totals.\n\n"
        "Eight more are on the page: mismatched column names (checked against a known value, 1965: 116 "
        "reported, 109 cleared, with pytest), a download link that rotates to a web page (we check the first "
        "bytes and stop with a clear error), Latin-1 encoding, dates stored as numbers, API throttling and paging, "
        "locations nested in one field (split to lat/lon, stored in SQLite), the missing 2020 Census year (lag "
        "by year value, not by row), and transit rows per mode per month (summed by year, partial years flagged)."
    ),
)
steps = [("Download", "Five sources, cached"), ("Clean", "Filter, fix types, drop names"),
         ("Reduce", "186,519 rows → 61 years"), ("Test", "Regression and three models"),
         ("Publish", "One numbers file feeds the site")]
sw = (W - 2 * M - 4 * 0.25) / 5
for i, (a, b) in enumerate(steps):
    x = M + i * (sw + 0.25)
    rect(s, x, 2.45, sw, 0.95, RGBColor(0xF4, 0xF4, 0xF4))
    text(s, x + 0.15, 2.53, sw - 0.3, 0.35, f"{i + 1}. {a}", size=15, font=SANS_BOLD, color=INK)
    text(s, x + 0.15, 2.9, sw - 0.3, 0.45, b, size=13, color=BODY)
rows_ = [("Problem", "Fix", "Library"),
         ("Four agencies named Dallas", "Filter on the FBI agency ID, TXDPD00", "pandas"),
         ("Two labels for murder", "Match MURDER and HOMICIDE", "SQL (sqlite3)"),
         ("Victim names in the raw file", "Drop them the moment the file loads", "pandas"),
         ("Current year still being reported", "Mark partial; leave out of totals", "pandas")]
ty0, rh = 3.75, 0.6
cols = [(M, 4.3), (M + 4.4, 5.0), (M + 9.5, W - 2 * M - 9.5)]
for ri, rw in enumerate(rows_):
    y = ty0 + (0 if ri == 0 else 0.45 + (ri - 1) * rh)
    for ci, val in enumerate(rw):
        x, w = cols[ci]
        if ri == 0:
            text(s, x, y, w, 0.35, val.upper(), size=12, font=SANS_BOLD, color=MUTED)
        else:
            text(s, x, y + 0.13, w, 0.4, val, size=16, bold=(ci == 0), color=INK if ci == 0 else BODY)
    if ri > 0:
        hline(s, M, y, W - 2 * M, INK if ri == 1 else RULE, 0.75)
hline(s, M, ty0 + 0.45 + 4 * rh, W - 2 * M, INK, 0.75)

# ======================================================================
# 7. Libraries
# ======================================================================
libs = [
    ("pandas", "Cleaning and merging"), ("requests", "Downloads, API paging"),
    ("python-dotenv", "Keys out of the code"), ("sqlite3", "City data in SQL"),
    ("statsmodels", "Poverty regression"), ("scikit-learn", "Three models"),
    ("scipy", "Correlation tests"), ("folium", "Case map"),
    ("pytest", "Known-value checks"), ("Chart.js", "Charts on the site"),
]


def ver(lib):
    if lib == "sqlite3":
        return "Python standard library"
    if lib == "Chart.js":
        return "loaded from a CDN"
    return REQS.get(lib, "")


s = new_slide(
    "The libraries",
    "Ten libraries, pinned to exact versions so every number rebuilds the same way",
    "Versions: requirements.txt in the repo. sqlite3 ships with Python. Chart.js is loaded in the browser.",
    notes=(
        "Still on the Cleaning page; the library list is at the bottom.\n\n"
        "pandas does almost all the cleaning and merging. requests handles downloads and API paging for the "
        "city and Census APIs, with python-dotenv keeping the API keys out of the code. sqlite3 stores the city "
        "incident data so we can query it in SQL. statsmodels runs the poverty regression, scikit-learn the three "
        "prediction models, scipy the correlation tests for the DART What-If. folium draws the case map. pytest "
        "checks known values, like 1965 having 116 reported and 109 cleared. Chart.js draws the site's charts.\n\n"
        "Every version is pinned in requirements.txt, so anyone can reinstall exactly what we used."
    ),
)
gw = (W - 2 * M - 4 * 0.3) / 5
for i, (lib, use) in enumerate(libs):
    x = M + (i % 5) * (gw + 0.3)
    y = 2.45 + (i // 5) * 2.0
    hline(s, x, y, gw, INK, 1.25)
    text(s, x, y + 0.15, gw, 0.45, lib, size=20, bold=True, color=INK)
    text(s, x, y + 0.7, gw, 0.4, use, size=15, color=BODY)
    text(s, x, y + 1.1, gw, 0.4, ver(lib), size=12, font=SANS, color=MUTED)

# ======================================================================
# 8. What-If: DART
# ======================================================================
mt = dart["murders_vs_trips"]
mtn = dart["murders_vs_trips_no_pandemic"]
ct = dart["clearance_vs_trips"]
cc = dart["change_murders_vs_change_trips"]
dy = {x["year"]: x["trips"] for x in D["outside"]["dart_years"]}
murders = {x["year"]: x["reported"] for x in D["series"]}
yrs = [y for y in range(2002, hd["latest_year"] + 1) if y in dy]
s = new_slide(
    "What-If: outside data",
    "In years when DART ridership was lower, Dallas tended to have more murders",
    f"Sources: Federal Transit Administration, National Transit Database, dataset 8bui-9xvu (DART, all modes, NTD ID "
    f"60056), downloaded {D['fetched']['dart']}. Murders: FBI via Murder Accountability Project. Pearson r.",
    dek="An association, not a cause, and mostly a long-term trend.",
    notes=(
        "Switch to the site: the What-If page.\n\n"
        "Our unique outside dataset is DART ridership from the Federal Transit Administration's National Transit "
        "Database: every trip on DART buses, trains, vanpools and on-demand service, by month, summed by year.\n\n"
        f"Across {mt['years']}, years with fewer DART trips had more murders: r = {r(mt['r'])}, p = {p3(mt['p'])}, "
        f"n = {mt['n']} years. Dropping the pandemic years 2020 to 2022, it survives: r = {r(mtn['r'])}, "
        f"p = {p3(mtn['p'])}, n = {mtn['n']}.\n\n"
        f"But when we remove the long-term trend and compare year-over-year changes, it fades: r = {r(cc['r'])}, "
        f"p = {p3(cc['p'])}. Trips vs. clearance is not significant either: r = {r(ct['r'])}, p = {p3(ct['p'])}.\n\n"
        "The honest read: shared causes can move both lines, DART serves 13 cities while murders are Dallas only, "
        f"and yearly citywide totals are too coarse to go further. Trips fell {pct1(dart['trips_drop_2020_pct'])} "
        f"from 2019 to 2020 while murders went from {dart['murders_2019']} to {dart['murders_2020']}, which is "
        "exactly the kind of year that drives a correlation without telling you why.\n\n"
        "Hollow dots on the site are 2020 to 2022. Here they are the red points."
    ),
)
xy = XyChartData()
pre = xy.add_series("Other years")
pan = xy.add_series("2020–2022")
for y in yrs:
    (pan if y in (2020, 2021, 2022) else pre).add_data_point(round(dy[y] / 1e6, 1), murders[y])
gf = s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER, Inches(M), Inches(2.8), Inches(7.6), Inches(3.85), xy)
ch = gf.chart
style_chart(ch, legend=True)
for ser, col, filled in ((ch.series[0], INK, True), (ch.series[1], RED, False)):
    ser.marker.style = XL_MARKER_STYLE.CIRCLE
    ser.marker.size = 9
    if filled:
        ser.marker.format.fill.solid()
        ser.marker.format.fill.fore_color.rgb = col
    else:
        ser.marker.format.fill.background()
    ser.marker.format.line.color.rgb = col
    ser.marker.format.line.width = Pt(1.5)
    ser.format.line.fill.background()
ch.value_axis.has_title = True
ch.value_axis.axis_title.text_frame.text = "Murders reported"
ch.category_axis.has_title = True
ch.category_axis.axis_title.text_frame.text = "DART trips, millions"
for ax in (ch.value_axis, ch.category_axis):
    f = ax.axis_title.text_frame.paragraphs[0].runs[0].font
    f.size = Pt(11)
    f.bold = False
    f.color.rgb = MUTED
    f.name = SANS
ch.category_axis.minimum_scale = 30
ch.category_axis.maximum_scale = 80
ch.value_axis.minimum_scale = 100
ch.value_axis.maximum_scale = 260
rx = M + 8.0
rw_ = W - M - rx
tests = [
    (r(mt["r"]), "Murders vs. trips", f"All years: p = {p3(mt['p'])}, n = {mt['n']}"),
    (r(mtn["r"]), "Without 2020–2022", f"p = {p3(mtn['p'])}, n = {mtn['n']}"),
    (r(cc["r"]), "Year-over-year change", f"p = {p3(cc['p'])}: not significant"),
    (r(ct["r"]), "Trips vs. clearance", f"p = {p3(ct['p'])}: not significant"),
]
for i, (b, t, sm) in enumerate(tests):
    row(s, rx, 2.95 + i * 0.92, rw_, b, t, sm, big_w=1.35, big_size=26)

# ======================================================================
# 9. What-If: the clearance dial
# ======================================================================
levels = [50, 60, 70, 80, 90]
s = new_slide(
    "What-If: the clearance dial",
    f"If Dallas had cleared at least 60% of murders every year, {dial['extra']['60']} more would have been cleared",
    f"Source: {SRC_MAP}, {dial['years']}. Same murders, same years; only years below the dial add cases. "
    f"{D['partial_year']} is left out.",
    notes=(
        "Still on the What-If page: the dial. Move it live if there's time.\n\n"
        "How it works: same murders, same years. For each year below the dial, we count the extra murders that "
        "would have been cleared at the dial's rate. Years above the dial subtract nothing.\n\n"
        f"Actual overall clearance, {dial['years']}: {pct1(dial['actual_overall_pct'])}. At a 60% floor, "
        f"{dial['extra']['60']} more murders cleared. At 70%: {n(dial['extra']['70'])}. At 80%: "
        f"{n(dial['extra']['80'])}. At 90%: {n(dial['extra']['90'])}.\n\n"
        "Be careful with this one in front of data scientists: it's arithmetic on the counts, not a forecast. "
        "It doesn't show that more clearances would mean fewer murders. That's on our further-research list."
    ),
)
cd = CategoryChartData()
cd.categories = [f"{lv}% floor" for lv in levels]
cd.add_series("More murders cleared", [dial["extra"][str(lv)] for lv in levels])
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(M), Inches(2.3), Inches(8.2), Inches(4.35), cd)
ch = gf.chart
style_chart(ch, size=12)
ch.plots[0].gap_width = 60
ch.series[0].format.fill.solid()
ch.series[0].format.fill.fore_color.rgb = INK
pl = ch.plots[0]
pl.has_data_labels = True
pl.data_labels.number_format = "#,##0"
pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
pl.data_labels.font.size = Pt(13)
pl.data_labels.font.color.rgb = INK
ch.value_axis.has_major_gridlines = False
ch.value_axis.visible = False
rx = M + 8.6
rw_ = W - M - rx
stat(s, rx, 2.4, rw_, pct1(dial["actual_overall_pct"]), f"actual share cleared, {dial['years']}", big_size=48)
text(s, rx, 4.3, rw_, 2.2, [
    [("What it shows: ", {"bold": True, "color": INK}),
     ("how many more cases a minimum clearance rate would have closed.", {})],
    [("What it doesn’t: ", {"bold": True, "color": INK}),
     ("that more clearances would mean fewer murders.", {})],
], size=15, space_after=10)

# ======================================================================
# 10. What our tests found
# ======================================================================
pr = fac["primary"]
lg = fac["lag1"]
s = new_slide(
    "What our tests found",
    "Poverty went the wrong way, and time and place couldn’t predict which cases go cold",
    f"Sources: poverty, U.S. Census ACS 1-year (B17001), {pr['n']} years; models, Washington Post Unsolved Homicide "
    f"Database, {n(mod['cases'])} Dallas cases {wp['first']} to {wp['last']}; src/factor.py, src/predict.py.",
    notes=(
        "Switch to the site: What to Track, top section.\n\n"
        f"Poverty. We pre-registered clearance ~ poverty. The sign came out backwards: higher poverty went with "
        f"higher clearance, coefficient {pr['coef']:+.3f} points per point of poverty, p = {p3(pr['p'])}, "
        f"R-squared {pr['r2']:.3f}, n = {pr['n']} years. With a one-year lag, p = {p3(lg['p'])}, not significant. "
        "We report it as found. Our top suspected confounder is detective staffing and caseload, which isn't "
        "in any public file.\n\n"
        f"Models. On {n(mod['cases'])} Washington Post Dallas cases ({n(mod['train'])} train, {mod['test']} test), "
        f"using only {', '.join(mod['features'])}, none of three models beat always guessing 'solved' "
        f"({pct(mod['baseline'])} accuracy on the test set). Logistic {pct(mod['scores'][0]['test'])}, tree "
        f"{pct(mod['scores'][1]['test'])}, neural net {pct(mod['scores'][2]['test'])}. Age, sex and race were "
        "dropped because they're 'Unknown' for every Dallas case.\n\n"
        "These are the honest null results that set up the next slide."
    ),
)
stat(s, M, 2.35, 5.5, f"{pr['coef']:+.2f} pts",
     "clearance points per point of poverty: the opposite sign from what we expected", big_size=46)
text(s, M, 3.95, 5.4, 2.6, [
    f"p = {p3(pr['p'])}, R² = {pr['r2']:.3f}, n = {pr['n']} years",
    f"One-year lag: p = {p3(lg['p'])}, not significant",
    "Pre-registered, and reported as found",
], size=15, space_after=8)
cd = CategoryChartData()
cd.categories = ["Logistic", "Tree", "Neural net (MLP)"]
cd.add_series("Test accuracy", [round(x["test"] * 100, 1) for x in mod["scores"]])
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(6.6), Inches(2.85), Inches(W - M - 6.6), Inches(2.9), cd)
ch = gf.chart
style_chart(ch, size=12)
ch.series[0].format.fill.solid()
ch.series[0].format.fill.fore_color.rgb = GRAY
ch.plots[0].gap_width = 50
pl = ch.plots[0]
pl.has_data_labels = True
pl.data_labels.number_format = '0.0"%"'
pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
pl.data_labels.font.size = Pt(13)
pl.data_labels.font.color.rgb = INK
ch.value_axis.minimum_scale = 0
ch.value_axis.maximum_scale = 60
ch.value_axis.tick_labels.number_format = '0"%"'
ch.value_axis.tick_labels.number_format_is_linked = False
ch.category_axis.reverse_order = True
text(s, 6.6, 2.3, W - M - 6.6, 0.5, [[("0 of 3", {"bold": True, "color": RED, "size": 24}),
     (f"  models beat always guessing “solved” ({pct(mod['baseline'])})", {"size": 15})]])
text(s, 6.6, 5.85, W - M - 6.6, 0.7,
     f"Test accuracy on {mod['test']} cases. Features: {', '.join(mod['features'])}.", size=12, font=SANS, color=MUTED)

# ======================================================================
# 11. The selling point
# ======================================================================
s = new_slide(
    "Our answer",
    "Based on the data, here is what we think could lower the homicide rate if Dallas tracked it",
    f"Sources: gaps documented on slides 4–5 and 10. {n(gs['city_rows'])} public rows vs. {n(gs['fbi_murders'])} "
    f"FBI murders, {gs['years']}; Washington Post demographics “Unknown” for {n(wp['unknown_age'])} of "
    f"{n(wp['cases'])} cases.",
    kicker_red=True,
    notes=(
        "This is the selling point. Slow down.\n\n"
        "Our biggest finding is what we couldn't test. Every test that came back empty came back empty because "
        "a variable we needed isn't public. So our answer isn't a policy; it's seven things to track, each one "
        "tied to a gap we hit.\n\n"
        "1. Weapon and victim-offender relationship: in no public file we found.\n"
        f"2. Every homicide the FBI counts, in one public file: today it's {n(gs['city_rows'])} public rows vs. "
        f"{n(gs['fbi_murders'])} FBI murders.\n"
        "3. The date each case is cleared, under one definition: we found three definitions.\n"
        "4. Detective staffing and caseload, every year: the top confounder in our poverty test.\n"
        f"5. Victim age, sex and race, in aggregate: 'Unknown' for {n(wp['unknown_age'])} of {n(wp['cases'])} cases.\n"
        "6. Transit ridership by station and month: our DART association is real but too coarse at the city-year level.\n"
        "7. Consistent crime labels, and 911 call history: the MURDER vs. HOMICIDE split.\n\n"
        "Why data, not a policy: we can't claim any one policy lowers the homicide rate. Tracking these seven "
        "things is what would let Dallas find out. Associations only, never causes."
    ),
)
items = [
    ("Weapon and victim–offender relationship", "In no public file."),
    ("Every homicide the FBI counts, in one public file",
     f"Today: {n(gs['city_rows'])} public rows vs. {n(gs['fbi_murders'])} FBI murders."),
    ("The date each case is cleared, under one definition", "We found three definitions."),
    ("Detective staffing and caseload, every year", "The top confounder in our poverty test."),
    ("Victim age, sex and race, in aggregate", f"“Unknown” for {n(wp['unknown_age'])} of {n(wp['cases'])} cases."),
    ("Transit ridership by station and month", "City-year totals are too coarse to test further."),
    ("Consistent crime labels, and 911 call history", "“MURDER” and “HOMICIDE” split one crime."),
]
col_w = (W - 2 * M - 0.6) / 2
for i, (t, sm) in enumerate(items):
    c = 0 if i < 4 else 1
    k = i if i < 4 else i - 4
    x = M + c * (col_w + 0.6)
    row(s, x, 2.45 + k * 0.98, col_w, str(i + 1), t, sm, red=True, big_w=0.5, big_size=30)
x = M + col_w + 0.6
rect(s, x, 2.45 + 3 * 0.98 - 0.05, col_w, 1.0, RGBColor(0xF4, 0xF4, 0xF4))
text(s, x + 0.2, 2.45 + 3 * 0.98 + 0.05, col_w - 0.4, 0.85, [
    [("Why data, not a policy. ", {"bold": True, "color": INK}),
     ("We can’t claim any one policy lowers the homicide rate. Tracking these seven is what would let "
      "Dallas find out.", {})]], size=14)

# ======================================================================
# 12. Using the dashboards
# ======================================================================
s = new_slide(
    "Using the dashboards",
    "Anyone can use it, check it and extend it",
    "Code and pinned library versions: github.com/peteEdu27/Forensic_Four. Rebuild: python -m src.site_data, "
    "then python -m http.server -d site 8000.",
    notes=(
        "Switch to the site: Using This.\n\n"
        "Who it's for:\n"
        "- City council: a checklist for the next open-data update (the seven items).\n"
        "- Police analysts: a public baseline to beat. Our models didn't beat always guessing 'solved'; theirs should.\n"
        "- Journalists: a source and a script behind every number.\n"
        "- Residents: sixty years in one chart.\n"
        "- Other cities: swap one agency ID and rerun the whole pipeline.\n\n"
        "Route through the site for the live demo: The Story, The Gaps, Cleaning, What-If (move the dial), "
        "What to Track, Using This, Sources. Each page has a Next link at the bottom.\n\n"
        "Reproducibility: clone the repo, install requirements.txt, run the download scripts (city and Census "
        "need free API keys), then python -m src.site_data writes every number, and the site serves from site/."
    ),
)
aud = [("City council", "A checklist for the next open-data update"),
       ("Police analysts", "A public baseline to beat"),
       ("Journalists", "A source and script for every number"),
       ("Residents", "Sixty years in one chart"),
       ("Other cities", "Swap one agency ID and rerun")]
text(s, M, 2.3, 5.6, 0.3, "WHO CAN USE IT", size=12, font=SANS_BOLD, color=INK)
hline(s, M, 2.65, 5.6, INK, 0.75)
for i, (a, b) in enumerate(aud):
    y = 2.82 + i * 0.75
    text(s, M, y, 5.6, 0.6, [[(a, {"bold": True, "color": INK, "size": 17})], [(b, {"size": 14, "color": MUTED})]])
x = M + 6.2
text(s, x, 2.3, W - M - x, 0.3, "THE WALKTHROUGH", size=12, font=SANS_BOLD, color=INK)
hline(s, x, 2.65, W - M - x, INK, 0.75)
pages = [("The Story", "Clearance, the rate, the case map"),
         ("The Gaps", "City feed vs. FBI counts, year by year"),
         ("Cleaning", "Twelve fixes and the libraries"),
         ("What-If", "DART ridership and the clearance dial"),
         ("What to Track", "Our answer: seven things"),
         ("Using This", "Audiences and further research"),
         ("Sources", "Five public sources, each cited")]
for i, (a, b) in enumerate(pages):
    y = 2.82 + i * 0.54
    text(s, x, y, 0.4, 0.4, str(i + 1), size=16, bold=True, color=INK)
    text(s, x + 0.45, y, 2.2, 0.4, a, size=16, bold=True, color=INK)
    text(s, x + 2.6, y + 0.02, W - M - x - 2.6, 0.4, b, size=14, color=BODY)

# ======================================================================
# 13. Further research
# ======================================================================
s = new_slide(
    "Further research",
    "Six questions the next team could answer with better data",
    "Sources: site Using This page. Station-level ridership: FTA NTD reports by agency, not station; "
    "the 49 other cities are in the same Washington Post database.",
    notes=(
        "Still on Using This, the Further research list.\n\n"
        "1. Match the public data to the FBI, case by case: is the gap filtering, late reclassification, or both?\n"
        "2. Do high-clearance years come before fewer murders? That's the question the dial can't answer; it "
        "needs a lagged model with more than one city.\n"
        "3. DART at station level, joined to police beats, instead of city-wide yearly totals.\n"
        "4. Retest poverty with detective staffing as a control.\n"
        "5. Compare Dallas with the Post's other 49 cities, using the same pipeline.\n"
        "6. Time from murder to clearance, which needs the clearance date we asked for in item 3 of our answer."
    ),
)
fr = ["Match the public data to the FBI, case by case",
      "Do high-clearance years come before fewer murders?",
      "DART at station level, joined to police beats",
      "Retest poverty with detective staffing as a control",
      "Compare Dallas with the Post’s other 49 cities",
      "Time from murder to clearance"]
col_w = (W - 2 * M - 0.6) / 2
for i, t in enumerate(fr):
    c, k = divmod(i, 3)
    x = M + c * (col_w + 0.6)
    y = 2.5 + k * 1.3
    hline(s, x, y, col_w, RULE, 0.75)
    text(s, x, y + 0.2, 0.6, 0.7, str(i + 1), size=34, bold=True, color=INK)
    text(s, x + 0.7, y + 0.3, col_w - 0.7, 0.8, t, size=19, color=INK)

# ======================================================================
# 14. Sources
# ======================================================================
s = new_slide(
    "Sources",
    "Five public sources. No numbers typed by hand.",
    f"Privacy: {D['sources']['privacy']} Code: github.com/peteEdu27/Forensic_Four.",
    notes=(
        "Switch to the site: Sources.\n\n"
        f"{D['sources']['intro']}\n\n"
        "Each source has its own definition of solved, its years, its limits, and the script that downloads it, "
        "all on the Sources page.\n\n"
        "Close: aggregate data only, no victim names, associations not causes. Every number rebuilds from these "
        "five sources with the scripts in the repo. Then take questions."
    ),
)
y = 2.3
for x_ in D["sources"]["list"]:
    text(s, M, y, 3.6, 0.8, [[(x_["name"], {"bold": True, "color": INK, "size": 14})],
                              [(x_["years"], {"size": 12, "color": MUTED, "font": SANS})]])
    text(s, M + 3.8, y, W - 2 * M - 3.8, 0.8, x_["cite"], size=13, color=BODY)
    hline(s, M, y + 0.82, W - 2 * M, RULE, 0.75)
    y += 0.9

prs.save(OUT)
print(f"wrote {OUT.relative_to(ROOT)} with {_count} slides")
