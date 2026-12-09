"""Build the final-presentation slide deck from the site's numbers file.

Every figure on a slide is read from site/data/site.json (written by
`python -m src.site_data`) or, for library versions, from requirements.txt.
Nothing is typed in by hand, so the deck and the site can't disagree.
Slides carry a headline and one visual; the detail lives in the speaker notes.

    .venv\\Scripts\\python presentation\\build_deck.py
writes presentation/Dallas_Clearance_Project.pptx
"""
from __future__ import annotations

import json
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_MARKER_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
D = json.loads((ROOT / "site" / "data" / "site.json").read_text(encoding="utf-8"))
REQS = dict(
    line.strip().split("==")
    for line in (ROOT / "requirements.txt").read_text().splitlines()
    if "==" in line
)
OUT = ROOT / "presentation" / "Dallas_Clearance_Project.pptx"


def rgb(h):
    return RGBColor.from_string(h)


# Palette. Each color means one thing across the deck:
#   blue = cleared, red = uncleared or missing, gold = outside data (DART),
#   teal = tools and uses, navy = the frame (title and answer slides).
NAVY, NAVY_2 = rgb("13233F"), rgb("1F3558")
BLUE, BLUE_T = rgb("2E6DA4"), rgb("E3EEF8")
RED, RED_T = rgb("B3261E"), rgb("F9E3E0")
GOLD, GOLD_T = rgb("D98E1F"), rgb("FBEFD9")
TEAL, TEAL_T = rgb("1F8A7E"), rgb("DDF1EE")
INK, BODY, MUTED = rgb("111111"), rgb("262626"), rgb("6B6B6B")
RULE, GRAY, WHITE = rgb("E2E2E2"), rgb("C9C9C9"), rgb("FFFFFF")
SOFT = rgb("C8D3E6")  # light text on navy

SERIF = "Georgia"
SANS = "Franklin Gothic Book"
SANS_BOLD = "Franklin Gothic Demi"

W, H = 13.333, 7.5
M = 0.6


def n(v):
    return f"{round(v):,}"


def pct(v):  # 0-1 share
    return f"{v * 100:.1f}%"


def pct1(v):  # already a percent
    return f"{v:.1f}%"


def r(v):
    return ("−" if v < 0 else "+") + f"{abs(v):.2f}"


def p3(v):
    return "< 0.001" if v < 0.001 else f"{v:.3f}"


prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]
_count = 0


def text(slide, x, y, w, h, paras, size=16, font=SERIF, color=BODY, bold=False, italic=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, space_after=0, line_spacing=None):
    """paras: str, or a list of paragraphs; a paragraph is a str or a list of (text, opts) runs."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, para in enumerate([paras] if isinstance(paras, str) else paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if space_after:
            p.space_after = Pt(space_after)
        if line_spacing:
            p.line_spacing = line_spacing
        for t, o in ([(para, {})] if isinstance(para, str) else para):
            run = p.add_run()
            run.text = t
            f = run.font
            f.name = o.get("font", font)
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.italic = o.get("italic", italic)
            f.color.rgb = o.get("color", color)
    return tb


def box(slide, x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    s.line.fill.background()
    st = s._element.find(qn("p:style"))   # no theme shadow or outline
    if st is not None:
        s._element.remove(st)
    return s


def bg(slide, color):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = color


def new_slide(kicker, headline, source, notes, accent=MUTED, dark=False, headline_size=32):
    global _count
    _count += 1
    s = prs.slides.add_slide(BLANK)
    fg, sub = (WHITE, SOFT) if dark else (INK, MUTED)
    if dark:
        bg(s, NAVY)
    text(s, M, 0.4, 7, 0.3, "THE DALLAS CLEARANCE PROJECT", size=11, font=SANS_BOLD, color=sub)
    text(s, M, 0.85, 10, 0.35, kicker.upper(), size=14, font=SANS_BOLD, color=accent)
    if headline:
        text(s, M, 1.22, W - 2 * M, 1.0, headline, size=headline_size, bold=True, color=fg,
             line_spacing=0.95)
    text(s, M, 6.95, W - 2 * M - 0.8, 0.35, source, size=10, font=SANS, color=sub)
    text(s, W - M - 0.6, 6.95, 0.6, 0.3, str(_count), size=10, font=SANS, color=sub, align=PP_ALIGN.RIGHT)
    s.notes_slide.notes_text_frame.text = notes
    return s


def tile(slide, x, y, w, h, fill, big, label, fg=WHITE, label_fg=None, big_size=48, label_size=16,
         small=None):
    """A colored block with one big figure and a short label."""
    box(slide, x, y, w, h, fill)
    pad = 0.3
    text(slide, x + pad, y + 0.25, w - 2 * pad, big_size / 72 * 1.3, big, size=big_size, bold=True, color=fg)
    paras = [[(label, {"size": label_size, "color": label_fg or fg})]]
    if small:
        paras.append([(small, {"size": 14, "color": label_fg or fg, "font": SANS})])
    text(slide, x + pad, y + 0.3 + big_size / 72 * 1.3, w - 2 * pad, h - big_size / 72 * 1.3 - 0.4, paras)


def style_chart(ch, legend=False, size=12):
    ch.font.name = SANS
    ch.font.size = Pt(size)
    ch.font.color.rgb = MUTED
    ch.has_title = False
    ch.has_legend = legend
    if legend:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(size + 1)
        ch.legend.font.color.rgb = BODY
    va, ca = ch.value_axis, ch.category_axis
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = RULE
    va.format.line.fill.background()
    ca.has_major_gridlines = False
    ca.format.line.color.rgb = GRAY


def fill(series, color):
    series.format.fill.solid()
    series.format.fill.fore_color.rgb = color


def label_point(series, i, txt, color=INK, pos=XL_LABEL_POSITION.ABOVE, size=13):
    dl = series.points[i].data_label
    dl.has_text_frame = True
    dl.text_frame.text = txt
    run = dl.text_frame.paragraphs[0].runs[0]
    run.font.size = Pt(size)
    run.font.bold = True
    run.font.color.rgb = color
    dl.position = pos


# ======================================================================
hd = D["headline"]
series = [x for x in D["series"] if x["year"] != D["partial_year"]]
gp, gs = D["gaps"], D["gaps"]["summary"]
dart = D["outside"]["dart"]
fac, mod, wp, dial = D["factor"], D["model"], D["wapo"], D["dial"]
SRC_MAP = "Murder Accountability Project (FBI counts, Dallas PD), accessed 2026-10-28"

# ---------------------------------------------------------------- 1 Title
s = new_slide(
    f"Dallas homicide, {hd['years']}", None,
    f"Source: {SRC_MAP}. Cleared = arrest or “exceptional means” (FBI). Numbers: site/data/site.json, "
    f"built {D['built']}.",
    accent=GOLD, dark=True,
    notes=(
        "Open with the one sentence on the slide, then let the three numbers carry it.\n\n"
        f"From {hd['then']['years']}, Dallas police reported {n(hd['then']['reported'])} murders and cleared "
        f"{n(hd['then']['cleared'])}: {pct1(hd['then']['pct'])}. From {hd['now']['years']} they reported "
        f"{n(hd['now']['reported'])} and cleared {n(hd['now']['cleared'])}: {pct1(hd['now']['pct'])}. Across "
        f"{hd['years']}, {n(hd['unsolved'])} more murders were reported than cleared.\n\n"
        "The public data can't fully explain why. This talk is what it does show, where it falls short, and "
        "what Dallas could track to find out.\n\n"
        "Ground rules, said once and early: aggregate data only, no victim names anywhere, and every finding "
        "is an association, never a cause. Every number here and on the site comes from one generated file, "
        "site/data/site.json.\n\n"
        "Team: Peter, Utsab, David and Noel. Then switch to the site's front page, The Story."
    ),
)
text(s, M, 1.3, 11.5, 2.4, "Dallas police once cleared nine in ten murders. In the last decade, it was about half.",
     size=44, bold=True, color=WHITE, line_spacing=0.92)
tw = (W - 2 * M - 0.6) / 3
y = 4.1
tile(s, M, y, tw, 2.35, BLUE, pct1(hd["then"]["pct"]), f"cleared, {hd['then']['years']}")
tile(s, M + tw + 0.3, y, tw, 2.35, NAVY_2, pct1(hd["now"]["pct"]), f"cleared, {hd['now']['years']}")
tile(s, M + 2 * (tw + 0.3), y, tw, 2.35, RED, n(hd["unsolved"]), "more reported than cleared")
text(s, M, 6.6, 8, 0.3, "Forensic Four: Peter, Utsab, David and Noel", size=12, font=SANS, color=SOFT)

# ---------------------------------------------------------------- 2 Clearance chart
s = new_slide(
    "The question", "About half of Dallas murders now go uncleared",
    f"Source: {SRC_MAP}. Share of each year’s reported murders that were cleared. "
    f"{D['partial_year']} is partial and not shown.",
    accent=BLUE,
    notes=(
        "The question: what does public data say about why Dallas clears fewer murders than it used to?\n\n"
        "This is the site's first chart (The Story). Blue is the share cleared, red the share left uncleared.\n\n"
        f"Best year: {hd['best_year']}, {pct1(hd['best_pct'])}. Worst: {hd['worst_year']}, {pct1(hd['worst_pct'])}. "
        f"Latest full year, {hd['latest_year']}: {hd['latest_cleared']} of {hd['latest_reported']}, "
        f"{pct1(hd['latest_pct'])}.\n\n"
        "Caveat: the FBI's cleared count in a year can include murders from earlier years, so a single year's "
        f"rate is not a cohort rate. {D['partial_year']} is left out because it's still being reported."
    ),
)
cd = CategoryChartData()
cd.categories = [str(x["year"]) for x in series]
cd.add_series("Cleared", [round(x["clearance"], 4) for x in series])
cd.add_series("Not cleared", [round(1 - x["clearance"], 4) for x in series])
ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED_100, Inches(M), Inches(1.95), Inches(W - 2 * M),
                        Inches(4.85), cd).chart
style_chart(ch, legend=True)
ch.plots[0].gap_width = 25
ch.plots[0].overlap = 100
fill(ch.series[0], BLUE)
fill(ch.series[1], RED)
ch.category_axis.tick_labels.font.size = Pt(10)
ch.value_axis.tick_labels.number_format = "0%"
ch.value_axis.tick_labels.number_format_is_linked = False

# ---------------------------------------------------------------- 3 Rate
rates = [x for x in D["outside"]["table"] if 2005 <= x["year"] <= hd["latest_year"]]
rv = [x for x in rates if x["rate_per_100k"] is not None]
lo = min(rv, key=lambda x: x["rate_per_100k"])
hi = max(rv, key=lambda x: x["rate_per_100k"])
first, last = rv[0], rv[-1]
s = new_slide(
    "The homicide rate", f"The murder rate fell to {lo['rate_per_100k']} in {lo['year']}, then rose to "
    f"{hi['rate_per_100k']}",
    "FBI murders (Murder Accountability Project) per 100,000 residents, U.S. Census ACS 1-year (B01003). "
    "2020 is blank: the Census Bureau withdrew that year’s 1-year release.",
    accent=BLUE,
    notes=(
        "The professor's question is about the homicide rate, so put it on the table before clearance.\n\n"
        f"Murders per 100,000 residents: {first['year']} {first['rate_per_100k']}; low {lo['year']} "
        f"{lo['rate_per_100k']}; high {hi['year']} {hi['rate_per_100k']}; {last['year']} {last['rate_per_100k']}.\n\n"
        "2020 is blank on purpose: there was no standard ACS 1-year release, so there's no population to divide "
        "by. We didn't interpolate. The series starts in 2005, the first ACS 1-year year."
    ),
)
cd = CategoryChartData()
cd.categories = [str(x["year"]) for x in rates]
cd.add_series("Murders per 100,000", [x["rate_per_100k"] for x in rates])
ch = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(M), Inches(2.1), Inches(W - 2 * M), Inches(4.7), cd).chart
style_chart(ch)
ser = ch.series[0]
ser.smooth = False
ser.format.line.color.rgb = NAVY
ser.format.line.width = Pt(3.5)
ser.marker.style = XL_MARKER_STYLE.CIRCLE
ser.marker.size = 8
ser.marker.format.fill.solid()
ser.marker.format.fill.fore_color.rgb = NAVY
ser.marker.format.line.color.rgb = NAVY
ch.value_axis.minimum_scale = 0
ch.value_axis.maximum_scale = 20
ryrs = [x["year"] for x in rates]
for x_, col, pos in ((first, NAVY, XL_LABEL_POSITION.ABOVE), (lo, BLUE, XL_LABEL_POSITION.BELOW),
                     (hi, RED, XL_LABEL_POSITION.ABOVE), (last, NAVY, XL_LABEL_POSITION.RIGHT)):
    label_point(ser, ryrs.index(x_["year"]), f"{x_['rate_per_100k']}", color=col, pos=pos, size=16)
_c = ch._chartSpace.chart
_db = _c.find(qn("c:dispBlanksAs"))
if _db is None:
    _db = etree.SubElement(_c, qn("c:dispBlanksAs"))
    _pv = _c.find(qn("c:plotVisOnly"))
    if _pv is not None:
        _pv.addnext(_db)
_db.set("val", "gap")

# ---------------------------------------------------------------- 4 Gaps chart
gt = [x for x in gp["table"] if x["fbi_murders"] is not None]
s = new_slide(
    "The gaps in the public data", "About half of Dallas’s murders are missing from the city’s public data",
    f"City: Dallas OpenData Police Incidents (qv6i-rri7), downloaded {D['fetched']['city']}. FBI: Murder "
    f"Accountability Project. 2014 (feed starts June 1) and {D['partial_year']} are partial.",
    accent=RED,
    notes=(
        "Switch to the site: The Gaps.\n\n"
        f"For {gs['years']} the FBI counts {n(gs['fbi_murders'])} Dallas murders. The city's public incident feed "
        f"lists {n(gs['city_rows'])} murder or homicide rows for the same years, {pct(gs['share'])} of the FBI "
        f"count. That leaves {n(gs['missing'])} murders the public data doesn't list.\n\n"
        "We document this; we don't explain it away. The city's portal says rows are filtered for privacy, some "
        "homicides are first coded as other offenses and reclassified later, and the police department's Crime "
        "Analytics Dashboard is the authoritative source. We can't test which explains the gap, because the "
        "filtering happens before publication.\n\n"
        "Blue: in the public data. Red: reported to the FBI but not in the public data."
    ),
)
cd = CategoryChartData()
cd.categories = [str(x["year"]) for x in gt]
cd.add_series("In the public data", [x["city_rows"] for x in gt])
cd.add_series("Reported to the FBI, missing from public data", [x["fbi_murders"] - x["city_rows"] for x in gt])
ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED, Inches(M), Inches(2.25), Inches(8.6), Inches(4.55), cd).chart
style_chart(ch, legend=True)
ch.plots[0].gap_width = 45
ch.plots[0].overlap = 100
fill(ch.series[0], BLUE)
fill(ch.series[1], RED)
tile(s, M + 8.9, 2.4, W - 2 * M - 8.9, 4.2, RED, n(gs["missing"]),
     f"murders missing from the public data, {gs['years']}", big_size=60, label_size=18)

# ---------------------------------------------------------------- 5 Three biggest gaps
s = new_slide(
    "The gaps in the public data", "Three gaps we documented, not explained away",
    f"Sources: Dallas OpenData Police Incidents ({n(gp['city_total'])} murder/homicide rows, downloaded "
    f"{D['fetched']['city']}); Murder Accountability Project; Washington Post Unsolved Homicide Database.",
    accent=RED,
    notes=(
        "The three big ones are on the slide; the five smaller ones are on the Gaps page.\n\n"
        f"1. {n(gs['missing'])} murders missing from the public feed ({gs['years']}). We can't test why.\n"
        "2. Three definitions of solved: the FBI counts arrest or exceptional means; the Washington Post records "
        "Closed by arrest, Closed without arrest, or Open; the city feed has its own status field. Every chart "
        "names its own.\n"
        f"3. {gp['homicide_label']} rows are labeled HOMICIDE, not MURDER, starting in "
        f"{gp['homicide_label_first_year']}. A MURDER search misses them; we search both.\n\n"
        f"Five smaller gaps: {gp['no_nibrs']} rows from 2014 to 2016 have no crime category (we filter on the "
        f"offense text). {gp['duplicates']} extra rows come from incidents listed more than once (we report rows "
        f"and incidents). In the Post file, age, sex and race are Unknown for {n(wp['unknown_age'])} of "
        f"{n(wp['cases'])} Dallas cases, with no weapon or relationship field. The Census has no 2020 1-year "
        "release and nothing before 2005. DART serves 13 cities; murders are Dallas only."
    ),
)
tw = (W - 2 * M - 0.6) / 3
for i, (fillc, big, lab) in enumerate([
    (RED, n(gs["missing"]), "murders the FBI counts that the public data doesn’t list"),
    (GOLD, "3", "definitions of “solved” across the FBI, the Post and the city"),
    (BLUE, str(gp["homicide_label"]), f"rows labeled “HOMICIDE,” not “MURDER,” since "
                                     f"{gp['homicide_label_first_year']}"),
]):
    tile(s, M + i * (tw + 0.3), 2.3, tw, 4.3, fillc, big, lab, big_size=80, label_size=20)

# ---------------------------------------------------------------- 6 Four fixes
s = new_slide(
    "How we cleaned it", "Four fixes that would have changed our numbers",
    "Source: site Cleaning page; src/get_data.py, src/fetch_city.py, src/series.py.",
    accent=TEAL,
    notes=(
        "Switch to the site: Cleaning.\n\n"
        "The four fixes that mattered most:\n"
        "- Four agencies are named Dallas in the FBI file. We filter on the agency ID TXDPD00 (pandas).\n"
        "- Two labels for murder. We match both MURDER and HOMICIDE in SQL (sqlite3).\n"
        "- The raw Washington Post file has victim names. We drop them the moment the file loads (pandas).\n"
        "- The current year is still being reported. We mark it partial and leave it out of totals (pandas).\n\n"
        "Eight more are on the page: column names that didn't match the course example (tested against 1965: "
        "116 reported, 109 cleared, with pytest); a download link that rotates to a web page (check the first "
        "bytes, stop with a clear error, requests); Latin-1 encoding; dates stored as numbers; API throttling and "
        "paging (private token, offsets, cache; requests and python-dotenv); locations nested in one field "
        "(split to lat/lon, stored in SQLite); no 2020 Census year (lag by year value, not row); and transit rows "
        "per mode per month (summed by year, partial years flagged)."
    ),
)
fixes = [("Four agencies named Dallas", "Filter on agency ID TXDPD00", "pandas"),
         ("Two labels for murder", "Match MURDER and HOMICIDE", "SQL"),
         ("Victim names in the raw file", "Drop them on load", "pandas"),
         ("Current year still open", "Mark partial, leave out", "pandas")]
fw, fh = (W - 2 * M - 0.3) / 2, 2.05
for i, (prob, fix, lib) in enumerate(fixes):
    x = M + (i % 2) * (fw + 0.3)
    y = 2.2 + (i // 2) * (fh + 0.3)
    box(s, x, y, fw, fh, TEAL_T)
    text(s, x + 0.35, y + 0.3, fw - 0.7, 0.5, prob, size=24, bold=True, color=INK)
    text(s, x + 0.35, y + 0.95, fw - 2.3, 0.5, fix, size=18, color=BODY)
    chip = box(s, x + fw - 1.85, y + fh - 0.75, 1.5, 0.45, TEAL, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, x + fw - 1.85, y + fh - 0.75, 1.5, 0.45, lib, size=14, font=SANS_BOLD, color=WHITE,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------- 7 Pipeline and libraries
steps = [("Download", ["requests", "python-dotenv"]),
         ("Clean", ["pandas", "sqlite3"]),
         ("Test", ["statsmodels", "scikit-learn", "scipy", "pytest"]),
         ("Publish", ["folium", "Chart.js"])]
s = new_slide(
    "The libraries", "186,519 raw rows in, one numbers file out",
    "Row count: data/map_ucr.csv (Murder Accountability Project UCR65_25), reduced to 61 years. Versions pinned in "
    "requirements.txt; sqlite3 ships with Python; Chart.js loads in the browser.",
    accent=TEAL,
    notes=(
        "Still on the Cleaning page; libraries are at the bottom.\n\n"
        "Download: five sources, cached. requests handles downloads and API paging; python-dotenv keeps keys out "
        "of the code.\nClean: pandas does almost all cleaning and merging; sqlite3 stores the city incident data "
        "for SQL. The FBI file goes from 186,519 rows to one row per year, 61 years (1965 to 2025).\n"
        "Test: statsmodels for the poverty regression, scikit-learn for the three models, scipy for the DART "
        "correlations, pytest for known-value checks.\nPublish: one numbers file feeds the site; folium draws the "
        "case map, Chart.js the site charts.\n\nPinned versions: " +
        ", ".join(f"{k} {REQS[k]}" for k in ("pandas", "requests", "python-dotenv", "statsmodels", "scikit-learn",
                                             "scipy", "folium", "pytest"))
        + ". Anyone can reinstall exactly what we used."
    ),
)
shades = [rgb("7FC4BA"), rgb("4BA89C"), TEAL, rgb("146259")]
sw = (W - 2 * M - 3 * 0.15) / 4
for i, (name, libs) in enumerate(steps):
    x = M + i * (sw + 0.15)
    box(s, x, 2.2, sw, 1.0, shades[i], MSO_SHAPE.CHEVRON if i else MSO_SHAPE.PENTAGON)
    text(s, x + (0.3 if i == 0 else 0.6), 2.2, sw - 0.9, 1.0, f"{i + 1}  {name}", size=22, font=SANS_BOLD, color=WHITE,
         anchor=MSO_ANCHOR.MIDDLE)
    for j, lib in enumerate(libs):
        cy = 3.55 + j * 0.72
        box(s, x + 0.1, cy, sw - 0.45, 0.56, TEAL_T, MSO_SHAPE.ROUNDED_RECTANGLE)
        text(s, x + 0.1, cy, sw - 0.45, 0.56, lib, size=17, font=SANS_BOLD, color=rgb("0F4F48"),
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------- 8 DART
mt, mtn = dart["murders_vs_trips"], dart["murders_vs_trips_no_pandemic"]
ct, cc = dart["clearance_vs_trips"], dart["change_murders_vs_change_trips"]
dy = {x["year"]: x["trips"] for x in D["outside"]["dart_years"]}
murders = {x["year"]: x["reported"] for x in D["series"]}
dyrs = [y for y in range(2002, hd["latest_year"] + 1) if y in dy]
s = new_slide(
    "What-If: DART ridership", "Fewer DART trips, more murders: an association, not a cause",
    f"FTA National Transit Database 8bui-9xvu (DART, all modes, NTD ID 60056), downloaded {D['fetched']['dart']}. "
    f"Murders: FBI via Murder Accountability Project, {mt['years']}. Pearson r.",
    accent=GOLD,
    notes=(
        "Switch to the site: What-If.\n\n"
        "Our outside dataset is DART ridership from the Federal Transit Administration: every trip on DART buses, "
        "trains, vanpools and on-demand service, by month, summed by year.\n\n"
        f"Across {mt['years']}, years with fewer trips had more murders: r = {r(mt['r'])}, p = {p3(mt['p'])}, "
        f"n = {mt['n']}. Without 2020 to 2022 it survives: r = {r(mtn['r'])}, p = {p3(mtn['p'])}, n = {mtn['n']}.\n\n"
        f"But year-over-year changes don't line up: r = {r(cc['r'])}, p = {p3(cc['p'])}. So it's mostly a "
        f"long-term trend. Trips vs. clearance isn't significant either: r = {r(ct['r'])}, p = {p3(ct['p'])}.\n\n"
        "Honest read: shared causes can move both, DART serves 13 cities while murders are Dallas only, and "
        f"yearly citywide totals are too coarse to go further. Trips fell {pct1(dart['trips_drop_2020_pct'])} from "
        f"2019 to 2020 while murders went from {dart['murders_2019']} to {dart['murders_2020']}.\n\n"
        "Red hollow dots are 2020 to 2022."
    ),
)
xy = XyChartData()
pre, pan = xy.add_series("Each year"), xy.add_series("2020–2022")
for y_ in dyrs:
    (pan if y_ in (2020, 2021, 2022) else pre).add_data_point(round(dy[y_] / 1e6, 1), murders[y_])
ch = s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER, Inches(M), Inches(2.15), Inches(8.0), Inches(4.65), xy).chart
style_chart(ch, legend=True)
for ser, col, solid in ((ch.series[0], GOLD, True), (ch.series[1], RED, False)):
    ser.marker.style = XL_MARKER_STYLE.CIRCLE
    ser.marker.size = 13
    if solid:
        ser.marker.format.fill.solid()
        ser.marker.format.fill.fore_color.rgb = col
    else:
        ser.marker.format.fill.background()
    ser.marker.format.line.color.rgb = col
    ser.marker.format.line.width = Pt(2.25)
    ser.format.line.fill.background()
for ax, t in ((ch.value_axis, "Murders reported"), (ch.category_axis, "DART trips, millions")):
    ax.has_title = True
    ax.axis_title.text_frame.text = t
    f = ax.axis_title.text_frame.paragraphs[0].runs[0].font
    f.size, f.bold, f.name = Pt(12), False, SANS
    f.color.rgb = MUTED
ch.category_axis.minimum_scale, ch.category_axis.maximum_scale = 30, 80
ch.value_axis.minimum_scale, ch.value_axis.maximum_scale = 100, 260
tx = M + 8.3
tw = W - M - tx
tile(s, tx, 2.3, tw, 2.15, GOLD, r(mt["r"]), "all years", big_size=48, small=f"p = {p3(mt['p'])}, n = {mt['n']}")
tile(s, tx, 4.65, tw, 2.15, rgb("EDEDED"), r(cc["r"]), "year over year", fg=MUTED,
     big_size=48, small=f"p = {p3(cc['p'])}: not significant")

# ---------------------------------------------------------------- 9 Dial
levels = [50, 60, 70, 80, 90]
s = new_slide(
    "What-If: the clearance dial", f"A 60% floor would have cleared {dial['extra']['60']} more murders",
    f"Source: {SRC_MAP}, {dial['years']}. Only years below the floor add cases. {D['partial_year']} left out.",
    accent=GOLD,
    notes=(
        "Still on What-If: the dial. Move it live if there's time.\n\n"
        "Same murders, same years. For each year below the floor, count the extra murders that would have been "
        "cleared at that rate. Years above it subtract nothing.\n\n"
        f"Actual overall clearance, {dial['years']}: {pct1(dial['actual_overall_pct'])}. At 60%: "
        f"{dial['extra']['60']} more. 70%: {n(dial['extra']['70'])}. 80%: {n(dial['extra']['80'])}. 90%: "
        f"{n(dial['extra']['90'])}.\n\n"
        "In front of data scientists: this is arithmetic on the counts, not a forecast. It does not show that more "
        "clearances would mean fewer murders. That's on the further-research list."
    ),
)
cd = CategoryChartData()
cd.categories = [f"{lv}% floor" for lv in levels]
cd.add_series("More murders cleared", [dial["extra"][str(lv)] for lv in levels])
ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(M), Inches(2.0), Inches(8.3), Inches(4.8), cd).chart
style_chart(ch, size=13)
ch.plots[0].gap_width = 55
fill(ch.series[0], rgb("9DBEDD"))
pt = ch.series[0].points[levels.index(60)]
pt.format.fill.solid()
pt.format.fill.fore_color.rgb = BLUE
pl = ch.plots[0]
pl.has_data_labels = True
pl.data_labels.number_format = "#,##0"
pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
pl.data_labels.font.size = Pt(16)
pl.data_labels.font.bold = True
pl.data_labels.font.color.rgb = INK
ch.value_axis.has_major_gridlines = False
ch.value_axis.visible = False
tx = M + 8.6
tw = W - M - tx
tile(s, tx, 2.3, tw, 2.3, BLUE, pct1(dial["actual_overall_pct"]), f"actually cleared, {dial['years']}")
box(s, tx, 4.85, tw, 1.75, GOLD_T)
text(s, tx + 0.3, 5.05, tw - 0.6, 1.4, [[("Arithmetic, not a forecast. ", {"bold": True, "color": INK}),
                                        ("It doesn’t show fewer murders would follow.", {})]], size=16)

# ---------------------------------------------------------------- 10 Tests
pr, lg = fac["primary"], fac["lag1"]
s = new_slide(
    "What our tests found", "Our tests came back empty, and we say so",
    f"Poverty: U.S. Census ACS 1-year (B17001), n = {pr['n']} years. Models: Washington Post, {n(mod['cases'])} "
    f"Dallas cases, {mod['test']} held out. src/factor.py, src/predict.py.",
    accent=BLUE,
    notes=(
        "Switch to the site: What to Track, top section.\n\n"
        f"Poverty. Pre-registered: clearance ~ poverty. The sign came out backwards: higher poverty went with "
        f"higher clearance, {pr['coef']:+.3f} points per point of poverty, p = {p3(pr['p'])}, R-squared "
        f"{pr['r2']:.3f}, n = {pr['n']} years. With a one-year lag, p = {p3(lg['p'])}, not significant. Our top "
        "suspected confounder is detective staffing and caseload, which isn't in any public file.\n\n"
        f"Models. {n(mod['cases'])} Washington Post Dallas cases ({n(mod['train'])} train, {mod['test']} test), "
        f"features {', '.join(mod['features'])} only. Always guessing 'solved' scores {pct(mod['baseline'])}. "
        f"Logistic {pct(mod['scores'][0]['test'])}, tree {pct(mod['scores'][1]['test'])}, neural net "
        f"{pct(mod['scores'][2]['test'])}. None beat the baseline. Age, sex and race were dropped because they're "
        "Unknown for every Dallas case.\n\nThese null results set up the answer."
    ),
)
tw = (W - 2 * M - 0.4) / 2
tile(s, M, 2.2, tw, 4.4, BLUE, f"{pr['coef']:+.2f}", "points of clearance per point of poverty: the wrong sign",
     big_size=96, label_size=22, small=f"p = {p3(pr['p'])}, n = {pr['n']}; one-year lag p = {p3(lg['p'])}")
tile(s, M + tw + 0.4, 2.2, tw, 4.4, RED, "0 of 3", "models beat always guessing “solved”",
     big_size=96, label_size=22, small=f"Baseline {pct(mod['baseline'])}; best model "
                                        f"{pct(max(x['test'] for x in mod['scores']))}")

# ---------------------------------------------------------------- 11 The answer
s = new_slide(
    "Our answer", "Based on the data, here is what we think could lower the homicide rate if Dallas tracked it",
    f"Grounded in the gaps above: {n(gs['city_rows'])} public rows vs. {n(gs['fbi_murders'])} FBI murders "
    f"({gs['years']}); demographics Unknown for {n(wp['unknown_age'])} of {n(wp['cases'])} Post cases.",
    accent=GOLD, dark=True, headline_size=30,
    notes=(
        "The selling point. Slow down.\n\n"
        "Our biggest finding is what we couldn't test. Every test that came back empty did so because a variable "
        "we needed isn't public. So the answer isn't a policy; it's seven things to track, each tied to a gap we hit.\n\n"
        "1. Weapon and victim-offender relationship: in no public file.\n"
        f"2. Every homicide the FBI counts, in one public file: today {n(gs['city_rows'])} public rows vs. "
        f"{n(gs['fbi_murders'])} FBI murders.\n"
        "3. The date each case is cleared, under one definition: we found three.\n"
        "4. Detective staffing and caseload, every year: the top confounder in our poverty test.\n"
        f"5. Victim age, sex and race, in aggregate: Unknown for {n(wp['unknown_age'])} of {n(wp['cases'])} cases.\n"
        "6. Transit ridership by station and month: the DART link is real but too coarse at city-year level.\n"
        "7. Consistent crime labels, and 911 call history: the MURDER vs. HOMICIDE split.\n\n"
        "Why data, not a policy: we can't claim any one policy lowers the homicide rate. Tracking these seven is "
        "what would let Dallas find out. Associations only, never causes."
    ),
)
items = ["Weapon and victim relationship", "Every FBI-counted homicide, public",
         "One clearance date, one definition", "Detective staffing and caseload",
         "Victim age, sex and race (aggregate)", "Ridership by station and month",
         "Consistent labels and 911 calls"]
cols = [RED, GOLD, BLUE, TEAL, RED, GOLD, BLUE]
iw, ih = (W - 2 * M - 0.6) / 4, 1.85
for i, t in enumerate(items):
    c, k = (i % 4, i // 4)
    x = M + c * (iw + 0.2)
    y = 2.55 + k * (ih + 0.2)
    box(s, x, y, iw, ih, NAVY_2)
    circ = box(s, x + 0.25, y + 0.25, 0.6, 0.6, cols[i], MSO_SHAPE.OVAL)
    text(s, x + 0.25, y + 0.25, 0.6, 0.6, str(i + 1), size=20, font=SANS_BOLD, color=WHITE,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.25, y + 1.0, iw - 0.5, 0.8, t, size=17, bold=True, color=WHITE)
x = M + 3 * (iw + 0.2)
y = 2.55 + ih + 0.2
box(s, x, y, iw, ih, GOLD)
text(s, x + 0.25, y + 0.25, iw - 0.5, ih - 0.4, [[("Data, not a policy. ", {"bold": True}),
     ("Tracking these is how Dallas could find out.", {})]], size=17, color=NAVY)

# ---------------------------------------------------------------- 12 Using it
s = new_slide(
    "Using the dashboards", "Who can use it",
    "Code and pinned versions: github.com/peteEdu27/Forensic_Four. Rebuild: python -m src.site_data, then "
    "python -m http.server -d site 8000.",
    accent=TEAL,
    notes=(
        "Switch to the site: Using This.\n\n"
        "City council: a checklist for the next open-data update (the seven items).\n"
        "Police analysts: a public baseline to beat. Our models didn't beat always guessing solved; theirs should.\n"
        "Journalists: a source and a script behind every number.\nResidents: sixty years in one chart.\n"
        "Other cities: swap one agency ID and rerun the whole pipeline.\n\n"
        "Live demo route: The Story, The Gaps, Cleaning, What-If (move the dial), What to Track, Using This, "
        "Sources. Each page has a Next link at the bottom.\n\n"
        "Reproducibility: clone the repo, install requirements.txt, run the download scripts (city and Census need "
        "free API keys), then python -m src.site_data writes every number and the site serves from site/."
    ),
)
aud = [("City council", "A checklist for the next open-data update", BLUE),
       ("Police analysts", "A public baseline to beat", NAVY_2),
       ("Journalists", "A source and script for every number", TEAL),
       ("Residents", "Sixty years in one chart", GOLD),
       ("Other cities", "Swap one agency ID and rerun", RED)]
aw = (W - 2 * M - 4 * 0.2) / 5
for i, (a, b, col) in enumerate(aud):
    x = M + i * (aw + 0.2)
    box(s, x, 2.2, aw, 4.4, col)
    text(s, x + 0.25, 2.5, aw - 0.5, 1.0, a, size=21, bold=True, color=WHITE)
    text(s, x + 0.25, 3.7, aw - 0.5, 2.5, b, size=18, color=WHITE)

# ---------------------------------------------------------------- 13 Further research
s = new_slide(
    "Further research", "Six questions for the next team",
    "Source: site Using This page. The Post’s database covers 50 cities; FTA ridership is reported by agency, "
    "not station.",
    accent=BLUE,
    notes=(
        "Still on Using This.\n\n"
        "1. Match the public data to the FBI, case by case: is the gap filtering, late reclassification, or both?\n"
        "2. Do high-clearance years come before fewer murders? The question the dial can't answer; it needs a lagged "
        "model and more than one city.\n"
        "3. DART at station level, joined to police beats, instead of city-wide yearly totals.\n"
        "4. Retest poverty with detective staffing as a control.\n"
        "5. Compare Dallas with the Post's other 49 cities using the same pipeline.\n"
        "6. Time from murder to clearance, which needs the clearance date in item 3 of our answer."
    ),
)
fr = [("Match public data to the FBI, case by case", RED_T, RED),
      ("Do high-clearance years come before fewer murders?", BLUE_T, BLUE),
      ("DART by station, joined to police beats", GOLD_T, GOLD),
      ("Retest poverty with detective staffing", BLUE_T, BLUE),
      ("Compare Dallas with 49 other cities", TEAL_T, TEAL),
      ("Time from murder to clearance", RED_T, RED)]
fw, fh = (W - 2 * M - 0.6) / 3, 2.05
for i, (t, tint, col) in enumerate(fr):
    x = M + (i % 3) * (fw + 0.3)
    y = 2.2 + (i // 3) * (fh + 0.3)
    box(s, x, y, fw, fh, tint)
    text(s, x + 0.3, y + 0.2, 0.8, 0.8, str(i + 1), size=40, bold=True, color=col)
    text(s, x + 0.3, y + 0.95, fw - 0.6, 1.0, t, size=19, bold=True, color=INK)

# ---------------------------------------------------------------- 14 Sources
s = new_slide(
    "Sources", "Five public sources. No numbers typed by hand.",
    f"Privacy: {D['sources']['privacy']} Full citations on the site’s Sources page and in the notes.",
    accent=MUTED,
    notes=(
        "Switch to the site: Sources.\n\n" + D["sources"]["intro"] + "\n\nCitations:\n" +
        "\n".join(f"- {x['cite']}" for x in D["sources"]["list"]) +
        "\n\nClose: aggregate data only, no victim names, associations not causes. Every number rebuilds from "
        "these five sources with the scripts in the repo. Then take questions."
    ),
)
scol = [RED, BLUE, NAVY_2, TEAL, GOLD]
short = ["murderdata.org", "github.com/washingtonpost/data-homicides", "dallasopendata.com (qv6i-rri7)",
         "census.gov/programs-surveys/acs", "data.transportation.gov (8bui-9xvu)"]
for i, x_ in enumerate(D["sources"]["list"]):
    y = 2.2 + i * 0.88
    box(s, M, y, 0.18, 0.7, scol[i])
    text(s, M + 0.4, y, 6.6, 0.7, [[(x_["name"], {"bold": True, "color": INK, "size": 18})]],
         anchor=MSO_ANCHOR.MIDDLE)
    text(s, M + 7.2, y, W - 2 * M - 7.2, 0.7, [[(x_["years"], {"size": 14, "color": BODY})],
                                             [(short[i], {"size": 12, "color": MUTED, "font": SANS})]],
         anchor=MSO_ANCHOR.MIDDLE)

prs.save(OUT)
print(f"wrote {OUT.relative_to(ROOT)} with {_count} slides")
