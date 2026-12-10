"""Build the presentation deck from the LIVE Streamlit dashboard (GitHub main).

One slide per dashboard tab, in the site's order (Overview, Cleaning, Series, Map,
What-If, Model, Limits, Recommend, Sources, Methodology), in the site's colors. Every number
is computed by the dashboard's own code in src/ from the files in reports/, the
same way src/app.py computes it, so the deck and the live site can't disagree.

    .venv\\Scripts\\python presentation\\build_live_deck.py --live PATH_TO_MAIN_CHECKOUT

--live defaults to this repo's root (correct when run on main). Writes
presentation/Dallas_Clearance_Project_live.pptx.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--live", type=Path, default=Path(__file__).resolve().parents[1])
ap.add_argument("--out", type=Path,
                default=Path(__file__).resolve().parent / "Dallas_Clearance_Project_live.pptx")
args = ap.parse_args()
LIVE = args.live.resolve()
sys.path.insert(0, str(LIVE))

import pandas as pd  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.chart.data import CategoryChartData, XyChartData  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.chart import (XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION,  # noqa: E402
                             XL_MARKER_STYLE, XL_TICK_LABEL_POSITION)
from pptx.enum.shapes import MSO_SHAPE  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402

from src import cleaning, findings  # noqa: E402
from src.casemap import OPEN  # noqa: E402
from src.dashboard import association, complete_years, extra_cleared, headline_stats, year_span  # noqa: E402
from src.series import PARTIAL_YEAR, suspicious_years  # noqa: E402
from src.sources import PRIVACY, SOURCES  # noqa: E402

REPORTS = LIVE / "reports"
LIVE_URL = "http://18.191.254.161:8501/"
LIVE_SHOW = LIVE_URL.split("//")[1].rstrip("/")

# ---------------------------------------------------------------- numbers, as app.py computes them
s = pd.read_csv(REPORTS / "dallas_series.csv")
cs = complete_years(s)
stats = headline_stats(s)

city = pd.read_csv(REPORTS / "city_by_year.csv")
city["year"] = city["year"].astype(int)
gap = cleaning.fbi_vs_city(s, city)
gap = gap[gap["year"] != PARTIAL_YEAR]
GAP_SPAN = year_span(gap)
FBI, FEED = int(gap["fbi_reported"].sum()), int(gap["city_feed"].sum())
SHARE = FEED / FBI

early = cs[cs["year"] < cs["year"].min() + 10]
recent = cs.tail(6)
EARLY_PCT = early["clearance"].mean()
RECENT_UNDER_HALF = int((recent["clearance"] < 0.5).sum())
reasons = suspicious_years(s.set_index("year"))

points = pd.read_csv(REPORTS / "map_points.csv")
N_PTS = len(points)
N_OPEN = int((points["disposition"] == OPEN).sum())
PT_FIRST, PT_LAST = int(points["year"].min()), int(points["year"].max())
post = cleaning.fbi_vs_post(s, points)
defs = cleaning.solved_definitions(points)

DIAL_DEFAULT = 62  # the What-If slider's starting value in app.py
LEVELS = [50, 60, DIAL_DEFAULT, 70, 80, 90]
dial = {lv: int(extra_cleared(cs, lv).sum()) for lv in LEVELS}
CS_SPAN = year_span(cs)

extra = pd.read_csv(REPORTS / "fred_dallas.csv")
FACTORS = [("Home prices (Dallas metro)", "home_price_index"),
           ("Unemployment (Dallas County)", "county_unemployment"),
           ("Median household income", "median_income"),
           ("Texas alcohol tax (liquor sales)", "liquor_tax"),
           ("Texas divorce rate", "divorce_rate")]
fits = [(lab, association(s, extra, col)) for lab, col in FACTORS]

imp = pd.read_csv(REPORTS / "feature_importances.csv", index_col=0).squeeze("columns") \
        .sort_values(ascending=False)
# The accuracy table lives in reports/model_notes.md (week 13's output); read it, don't retype it.
MODEL_ROWS, BASELINE = [], None
for line in (REPORTS / "model_notes.md").read_text(encoding="utf-8").splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) == 3 and cells[1].endswith("%") and cells[0] not in ("Model",):
        MODEL_ROWS.append((cells[0], float(cells[1].rstrip("%"))))
    if "always guessing" in line and BASELINE is None and "(" in line:
        BASELINE = float(line.split("(")[1].split("%")[0])
assert len(MODEL_ROWS) == 3 and BASELINE, "model_notes.md table not found"


def n(v):
    return f"{int(round(v)):,}"


# ---------------------------------------------------------------- the live site's palette
def rgb(h):
    return RGBColor.from_string(h)


BG, SURFACE, LINE = rgb("EFE5D6"), rgb("FBF7F0"), rgb("D9C8AE")
INK, MUTED, SOFT = rgb("1F1A16"), rgb("7D6650"), rgb("4E3D2E")
AMBER, AMBER_INK, TEAL = rgb("E3A008"), rgb("9A6400"), rgb("2B7A8C")
COFFEE, RUST, TAN, BLACK = rgb("8B6B4A"), rgb("C0573A"), rgb("CDB495"), rgb("17191E")
WHITE = rgb("FFFFFF")

DISPLAY, BODY_F, MONO = "Georgia", "Segoe UI", "Consolas"
W, H, M = 13.333, 7.5, 0.6

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
BLANK = prs.slide_layouts[6]
_count = 0


def text(slide, x, y, w, h, paras, size=16, font=BODY_F, color=INK, bold=False, italic=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, space_after=0, line_spacing=None):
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


def box(slide, x, y, w, h, fill, line=None, shape=MSO_SHAPE.RECTANGLE):
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(1)
    st = sh._element.find(qn("p:style"))
    if st is not None:
        sh._element.remove(st)
    return sh


def card(slide, x, y, w, h, top=COFFEE):
    """The site's metric card: surface fill, thin border, colored top edge."""
    box(slide, x, y, w, h, SURFACE, line=LINE)
    box(slide, x, y, w, 0.06, top)


def metric(slide, x, y, w, h, label, value, top=COFFEE, value_color=INK, size=40, small=None):
    card(slide, x, y, w, h, top)
    text(slide, x + 0.25, y + 0.25, w - 0.5, 0.35, label.upper(), size=11, font=MONO, color=MUTED)
    text(slide, x + 0.25, y + 0.62, w - 0.5, size / 72 * 1.25, value, size=size, font=DISPLAY,
         bold=True, color=value_color)
    if small:
        text(slide, x + 0.25, y + 0.7 + size / 72 * 1.25, w - 0.5, h - 0.9 - size / 72 * 1.25,
             small, size=13, color=SOFT)


def tape(slide, x, y, w, h=0.14):
    """The site's amber-and-black caution tape."""
    box(slide, x, y, w, h, AMBER)
    seg, k = 0.32, 0
    xx = x + 0.16
    while xx + 0.18 < x + w:
        par = slide.shapes.add_shape(MSO_SHAPE.PARALLELOGRAM, Inches(xx), Inches(y), Inches(0.3), Inches(h))
        par.fill.solid()
        par.fill.fore_color.rgb = BLACK
        par.line.fill.background()
        st = par._element.find(qn("p:style"))
        if st is not None:
            par._element.remove(st)
        xx += seg
        k += 1


def new_slide(num, part, headline, takeaway, source, notes, headline_size=32):
    global _count
    _count += 1
    sl = prs.slides.add_slide(BLANK)
    f = sl.background.fill
    f.solid()
    f.fore_color.rgb = BG
    text(sl, M, 0.32, 6, 0.3, [[("The Dallas Clearance Project", {"font": DISPLAY, "bold": True, "size": 14}),
                                (" ●", {"color": AMBER, "size": 14})]])
    if _count == 1:   # the live site's address goes on the first slide only
        hdr = text(sl, W - M - 7, 0.33, 7, 0.32, [[("FORENSIC FOUR  ·  ITSS/OPRE 3312  ·  LIVE SITE  ", {}),
                                                  (LIVE_SHOW, {"color": TEAL, "bold": True, "size": 12})]],
                   size=10, font=MONO, color=MUTED, align=PP_ALIGN.RIGHT)
        hdr.text_frame.paragraphs[0].runs[-1].hyperlink.address = LIVE_URL
    else:
        text(sl, W - M - 7, 0.36, 7, 0.3, "FORENSIC FOUR  ·  ITSS/OPRE 3312  ·  CLOSING THE CASE",
             size=10, font=MONO, color=MUTED, align=PP_ALIGN.RIGHT)
    box(sl, 0, 0.75, W, 0.012, LINE)
    if num:
        text(sl, M, 0.98, 8, 0.3, f"{num}  /  {part.upper()}", size=12, font=MONO, color=AMBER_INK)
    if headline:
        text(sl, M, 1.28, W - 2 * M, 0.8, headline, size=headline_size, font=DISPLAY, bold=True,
             color=INK, line_spacing=0.95)
    if takeaway:
        text(sl, M, 1.28 + headline_size / 72 * 1.2 + 0.05, W - 2 * M, 0.5, takeaway, size=16, color=SOFT)
    text(sl, M, 7.0, W - 2 * M - 0.8, 0.35, source, size=9.5, color=MUTED)
    text(sl, W - M - 0.6, 7.0, 0.6, 0.3, str(_count), size=10, font=MONO, color=MUTED, align=PP_ALIGN.RIGHT)
    sl.notes_slide.notes_text_frame.text = notes
    return sl


def style_chart(ch, legend=False, size=12):
    ch.font.name = BODY_F
    ch.font.size = Pt(size)
    ch.font.color.rgb = MUTED
    ch.has_title = False
    ch.has_legend = legend
    if legend:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(size + 1)
        ch.legend.font.color.rgb = SOFT
    va, ca = ch.value_axis, ch.category_axis
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = LINE
    va.format.line.fill.background()
    ca.has_major_gridlines = False
    ca.format.line.color.rgb = LINE


def chart_panel(sl, x, y, w, h):
    box(sl, x, y, w, h, SURFACE, line=LINE)


def fill(series, color):
    series.format.fill.solid()
    series.format.fill.fore_color.rgb = color


def axis_title(ax, t):
    ax.has_title = True
    ax.axis_title.text_frame.text = t
    f = ax.axis_title.text_frame.paragraphs[0].runs[0].font
    f.size, f.bold, f.name = Pt(11), False, BODY_F
    f.color.rgb = MUTED


def click_reveal(slide, groups):
    """Hide the shapes in `groups` until clicked: one click fades in one group.

    python-pptx has no animation API, so this writes the slide's <p:timing> XML
    (the same structure PowerPoint saves for an Entrance > Fade effect).
    """
    from lxml import etree
    P = "http://schemas.openxmlformats.org/presentationml/2006/main"
    ids = iter(range(1, 10_000))

    def el(tag, parent=None, **attrs):
        e = etree.SubElement(parent, f"{{{P}}}{tag}") if parent is not None else etree.Element(f"{{{P}}}{tag}")
        for k, v in attrs.items():
            e.set(k, str(v))
        return e

    def ctn(parent, **attrs):
        return el("cTn", parent, id=next(ids), **attrs)

    def cond(parent, **attrs):
        el("cond", el("stCondLst", parent), **attrs)

    timing = el("timing")
    root = ctn(el("par", el("tnLst", timing)), dur="indefinite", restart="never", nodeType="tmRoot")
    seq = el("seq", el("childTnLst", root), concurrent=1, nextAc="seek")
    main = ctn(seq, dur="indefinite", nodeType="mainSeq")
    clicks = el("childTnLst", main)
    for evt, tag in (("onPrev", "prevCondLst"), ("onNext", "nextCondLst")):
        c = el("cond", el(tag, seq), evt=evt, delay=0)
        el("sldTgt", el("tgtEl", c))
    bld = el("bldLst", timing)
    for group in groups:
        outer = ctn(el("par", clicks), fill="hold")
        cond(outer, delay="indefinite")
        inner = ctn(el("par", el("childTnLst", outer)), fill="hold")
        cond(inner, delay=0)
        effects = el("childTnLst", inner)
        for j, shp in enumerate(group):
            sid = shp.shape_id
            eff = ctn(el("par", effects), presetID=10, presetClass="entr", presetSubtype=0, fill="hold",
                      grpId=0, nodeType="clickEffect" if j == 0 else "withEffect")
            cond(eff, delay=0)
            beh = el("childTnLst", eff)
            st = el("set", beh)
            cb = el("cBhvr", st)
            t_ = ctn(cb, dur=1, fill="hold")
            cond(t_, delay=0)
            el("spTgt", el("tgtEl", cb), spid=sid)
            el("attrName", el("attrNameLst", cb)).text = "style.visibility"
            el("strVal", el("to", st), val="visible")
            ae = el("animEffect", beh, transition="in", filter="fade")
            cb2 = el("cBhvr", ae)
            ctn(cb2, dur=500)
            el("spTgt", el("tgtEl", cb2), spid=sid)
            if shp.shape_type is not None and shp.has_chart:
                el("bldAsOne", el("bldGraphic", bld, spid=sid, grpId=0))
            else:
                el("bldP", bld, spid=sid, grpId=0, animBg=1)
    sld = slide._element
    ext = sld.find(f"{{{P}}}extLst")
    if ext is not None:
        ext.addprevious(timing)
    else:
        sld.append(timing)


SRC_FBI = "FBI UCR via Murder Accountability Project (UCR65_25), accessed 2026-10-28"
SRC_CITY = "City of Dallas OpenData, Police Incidents (qv6i-rri7)"
SRC_POST = "The Washington Post, Unsolved Homicide Database"
LIVE_NOTE = f"Live site: {LIVE_URL}"

# ======================================================================
# 1  Overview (01 / The hook)
# ======================================================================
sl = new_slide(
    "01", "The hook", None, None,
    f"Dark bar: reported to the FBI. Amber bar: in the city's public incident feed. Sources: {SRC_FBI}; "
    f"{SRC_CITY}. {PARTIAL_YEAR} left out as a partial year. Aggregate counts only.",
    notes=(
        "SPEAKER: Utsab. Site tab: Overview.\n\n"
        f"Open on the number. Of the murders Dallas reported to the FBI from {GAP_SPAN}, only {SHARE:.0%} show up "
        f"in the city's public crime feed: {n(FBI)} reported to the FBI, {n(FEED)} in the open data, "
        f"{n(FBI - FEED)} missing. No public document says why. Anyone studying Dallas homicide from the open "
        "data alone starts with about half the picture.\n\n"
        "The chart: tan bar is the FBI count, amber bar inside it is what the city publishes. The gap is there "
        "every year:\n" +
        "\n".join(f"{int(r.year)}: FBI {int(r.fbi_reported)}, feed {int(r.city_feed)}, missing "
                  f"{int(r.missing_from_feed)}" for r in gap.itertuples()) +
        "\n(2014 is low partly because the feed starts in June 2014.)\n\n"
        "Ground rules, said once: aggregate data only, no victim names, every claim is an association, not a "
        "cause. Team: Peter, Utsab, David and Noel. Hand off to David for Data Cleaning.\n\n" + LIVE_NOTE
    ),
)
tape(sl, M, 1.32, W - 2 * M, h=0.1)
LW = 4.55
text(sl, M, 1.6, LW, 0.3, f"CASE FILE  ·  DALLAS HOMICIDE  ·  {GAP_SPAN}", size=11, font=MONO, color=AMBER_INK)
text(sl, M - 0.04, 1.85, LW, 1.6, f"{SHARE:.0%}", size=104, font=DISPLAY, bold=True, color=AMBER)
_k0 = len(sl.shapes)   # the slide opens on the 51% alone; the rest comes in on clicks
text(sl, M, 3.55, LW, 1.1, "of the murders Dallas reported to the FBI appear in the city's public crime feed.",
     size=20, font=DISPLAY, color=INK, line_spacing=1.0)
_k1 = len(sl.shapes)
for i, (lab, val, col) in enumerate([("Reported to the FBI", n(FBI), COFFEE),
                                     ("In the city's feed", n(FEED), AMBER),
                                     ("Missing from the feed", n(FBI - FEED), RUST)]):
    yy = 4.75 + i * 0.72
    card(sl, M, yy, LW, 0.62, top=col)
    text(sl, M + 0.2, yy + 0.06, 2.6, 0.56, lab.upper(), size=10, font=MONO, color=MUTED, anchor=MSO_ANCHOR.MIDDLE)
    text(sl, M + 2.7, yy + 0.06, LW - 2.9, 0.56, val, size=22, font=DISPLAY, bold=True,
         color=RUST if i == 2 else INK, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
_k2 = len(sl.shapes)
cx = M + LW + 0.35
chart_panel(sl, cx, 1.6, W - M - cx, 5.25)
cd = CategoryChartData()
cd.categories = [str(int(y)) for y in gap["year"]]
cd.add_series("Reported to the FBI", [int(v) for v in gap["fbi_reported"]])
cd.add_series("In the city's public feed", [int(v) for v in gap["city_feed"]])
ch = sl.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(cx + 0.1), Inches(1.7), Inches(W - M - cx - 0.2),
                         Inches(5.05), cd).chart
style_chart(ch, legend=True, size=11)
ch.plots[0].gap_width = 55
ch.plots[0].overlap = 100
fill(ch.series[0], TAN)
fill(ch.series[1], AMBER)
for i, v in enumerate(gap["missing_from_feed"]):
    dl = ch.series[0].points[i].data_label
    dl.has_text_frame = True
    dl.text_frame.text = f"−{int(v)}"
    run = dl.text_frame.paragraphs[0].runs[0]
    run.font.size, run.font.bold = Pt(11), True
    run.font.color.rgb = RUST
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
axis_title(ch.value_axis, "Murders")
_shapes = list(sl.shapes)
_footer = [sh for sh in _shapes if sh.has_text_frame and sh.text_frame.text.startswith("Dark bar")]
click_reveal(sl, [_shapes[_k0:_k1], _shapes[_k1:_k2], _shapes[_k2:] + _footer])

# ======================================================================
# 2  Data Cleaning (02 / The data)
# ======================================================================
arrest, closed = int(defs.loc[0, "solved"]), int(defs.loc[1, "solved"])
sl = new_slide(
    "02", "The data", "Data Cleaning",
    "Where the public data disagrees, what we fixed, and which libraries we used.",
    f"Sources: {SRC_FBI}; {SRC_CITY}; {SRC_POST} ({N_PTS:,} Dallas cases). Dashboard Data Cleaning tab "
    "(src/cleaning.py).",
    notes=(
        "SPEAKER: David. Site tab: Cleaning. Scroll top to bottom: Gap 1, Gap 2, the 5 problems, Libraries.\n\n"
        f"Gap 1, city feed vs. the FBI: {n(FBI - FEED)} murders the FBI counts aren't in the city's feed, "
        f"{GAP_SPAN}. Possible reasons, none verifiable: " + " ".join(cleaning.CITY_EXPLANATIONS) + "\n\n"
        f"Gap 2, the Post vs. the FBI: {cleaning.POST_NOTE}\n"
        f"Same {N_PTS:,} Post cases, two rules: Closed by arrest only = {arrest} solved "
        f"({defs.loc[0, 'share']:.1%}, Model tab); any Closed outcome = {closed} ({defs.loc[1, 'share']:.1%}, "
        "Map tab).\n\nThe 5 biggest problems:\n" +
        "\n".join(f"{i}. {f['problem']}. {f['fix']} (Code: {f['where']})" for i, f in enumerate(cleaning.FIXES, 1)) +
        "\n\nLibraries:\n" +
        "\n".join(f"- {name}: {used}" for name, used, _ in cleaning.LIBRARIES) + "\n" + cleaning.LIBRARIES_NOTE
    ),
)
LW = 4.6
metric(sl, M, 2.3, LW, 1.75, "Gap 1 · City feed vs. FBI", f"{n(FBI - FEED)} missing", top=RUST, size=30,
       value_color=RUST, small=f"Only {SHARE:.0%} of FBI-counted murders are in the feed, {GAP_SPAN}")
metric(sl, M, 4.2, LW, 1.75, "Gap 2 · What counts as solved", f"{defs.loc[0, 'share']:.0%} or {defs.loc[1, 'share']:.0%}",
       top=TEAL, size=30, small=f"The same {N_PTS:,} Post cases, by arrest only vs. any “Closed”")
rx = M + LW + 0.3
rw = W - M - rx
text(sl, rx, 2.3, rw, 0.3, "THE 5 BIGGEST PROBLEMS WE FOUND", size=11, font=MONO, color=AMBER_INK)
fixshort = ["Filtered on agency ID TXDPD00 (93 extra rows gone)",
            "Every chart labels which definition it uses",
            f"Dropped the empty columns, kept all {N_PTS:,} cases",
            "Marked partial, left out of every total",
            "Kept only 2014–2026 in the city data"]
for i, (fx, short) in enumerate(zip(cleaning.FIXES, fixshort)):
    yy = 2.65 + i * 0.67
    box(sl, rx, yy, rw, 0.6, SURFACE, line=LINE)
    text(sl, rx + 0.15, yy, 0.5, 0.6, f"{i + 1:02d}", size=16, font=DISPLAY, bold=True, color=AMBER_INK,
         anchor=MSO_ANCHOR.MIDDLE)
    text(sl, rx + 0.7, yy + 0.04, rw - 0.85, 0.55,
         [[(fx["problem"], {"bold": True, "color": INK, "size": 13})], [(short, {"size": 11.5, "color": SOFT})]],
         anchor=MSO_ANCHOR.MIDDLE)
box(sl, M, 6.13, W - 2 * M, 0.7, SURFACE, line=LINE)
box(sl, M, 6.13, 0.06, 0.7, TEAL)
libs = [name for name, _, _ in cleaning.LIBRARIES if name not in cleaning.BUILT_IN or name == "sqlite3"]
text(sl, M + 0.25, 6.13, W - 2 * M - 0.4, 0.7,
     [[("LIBRARIES   ", {"font": MONO, "size": 11, "color": AMBER_INK}),
       ("  ·  ".join(libs), {"size": 12.5, "color": INK, "bold": True})]], anchor=MSO_ANCHOR.MIDDLE)

# ======================================================================
# 3  Series (03 / The evidence)
# ======================================================================
(fy, fwhy) = reasons[0]
sl = new_slide(
    "03", "The evidence", "Dallas used to solve nearly every murder.",
    f"From {EARLY_PCT:.0%} cleared in {year_span(early)} to under half in {RECENT_UNDER_HALF} of the last "
    f"{len(recent)} complete years ({year_span(recent)}).",
    f"Source: {SRC_FBI}. Clearance = arrest or exceptional means, FBI UCR definition. {PARTIAL_YEAR} is a partial "
    "year, still being reported, and isn't plotted.",
    notes=(
        "SPEAKER: David. Site tab: Series. Drag the year slider live if there's time.\n\n"
        f"In {year_span(early)} Dallas cleared {EARLY_PCT:.0%} of murders on average. In {RECENT_UNDER_HALF} of the "
        f"last {len(recent)} complete years it cleared under half.\n\n"
        f"Cumulative unsolved (net), complete years: {stats['unsolved']:,}: reported minus cleared, summed. The FBI "
        "counts prior-year cases in a year's cleared column, so it's a net figure, not a case count.\n"
        f"Best year {stats['best_year']} ({stats['best_pct']:.0f}% cleared). Worst {stats['worst_year']} "
        f"({stats['worst_pct']:.0f}%).\n\nSuspicious years flagged on the tab:\n" +
        "\n".join(f"{y}: {why}" for y, why in reasons) +
        "\n\nHand off to Peter for the Map."
    ),
)
chart_panel(sl, M, 2.4, 8.9, 4.45)
yrs = list(range(int(s.year.min()), int(s.year.max()) + 1))
byy = s.set_index("year")
cd = CategoryChartData()
cd.categories = [str(y) for y in yrs]
cd.add_series("Clearance (%), FBI definition",
              [round(byy.loc[y, "clearance"] * 100, 1) if y in byy.index and y != PARTIAL_YEAR else None
               for y in yrs])
ch = sl.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(M + 0.1), Inches(2.5), Inches(8.7), Inches(4.25),
                         cd).chart
style_chart(ch)
ser = ch.series[0]
ser.smooth = False
ser.format.line.color.rgb = AMBER
ser.format.line.width = Pt(2.75)
ser.marker.style = XL_MARKER_STYLE.CIRCLE
ser.marker.size = 5
ser.marker.format.fill.solid()
ser.marker.format.fill.fore_color.rgb = AMBER
ser.marker.format.line.color.rgb = AMBER
ch.value_axis.minimum_scale, ch.value_axis.maximum_scale = 0, 100
ch.category_axis.tick_labels.font.size = Pt(10)
cat = ch.category_axis._element
nml = cat.find(qn("c:noMultiLvlLbl"))
for tag in ("c:tickLblSkip", "c:tickMarkSkip"):   # schema order: before noMultiLvlLbl
    el = cat.find(qn(tag))
    if el is None:
        el = cat.makeelement(qn(tag), {})
        if nml is not None:
            nml.addprevious(el)
        else:
            cat.append(el)
    el.set("val", "5")
for y_, col, pos in ((stats["best_year"], TEAL, XL_LABEL_POSITION.ABOVE),
                     (stats["worst_year"], RUST, XL_LABEL_POSITION.BELOW),
                     (fy, AMBER_INK, XL_LABEL_POSITION.ABOVE)):
    dl = ser.points[yrs.index(y_)].data_label
    dl.has_text_frame = True
    dl.text_frame.text = f"{y_}: {byy.loc[y_, 'clearance'] * 100:.0f}%"
    run = dl.text_frame.paragraphs[0].runs[0]
    run.font.size, run.font.bold = Pt(12), True
    run.font.color.rgb = col
    dl.position = pos
tx = M + 9.15
tw = W - M - tx
for i, (lab, val, col) in enumerate([("Cumulative unsolved (net)", f"{stats['unsolved']:,}", RUST),
                                     (f"Worst year · {stats['worst_pct']:.0f}% cleared", str(stats["worst_year"]), RUST),
                                     (f"Best year · {stats['best_pct']:.0f}% cleared", str(stats["best_year"]), TEAL)]):
    yy = 2.4 + i * 1.02
    card(sl, tx, yy, tw, 0.92, top=col)
    text(sl, tx + 0.2, yy + 0.12, tw - 0.4, 0.3, lab.upper(), size=10, font=MONO, color=MUTED)
    text(sl, tx + 0.2, yy + 0.38, tw - 0.4, 0.5, val, size=24, font=DISPLAY, bold=True,
         color=RUST if col == RUST else INK)
card(sl, tx, 5.5, tw, 1.35, top=AMBER)
text(sl, tx + 0.2, 5.6, tw - 0.4, 1.2,
     [[(f"SUSPICIOUS YEAR · {fy}", {"font": MONO, "size": 10, "color": AMBER_INK})],
      [(re.split(r"\.\s", fwhy)[1] + ".", {"size": 12, "color": SOFT})]])

# ======================================================================
# 4  Map
# ======================================================================
pts = points.assign(lat=points["lat"].round(2), lon=points["lon"].round(2))  # aggregate precision
sl = new_slide(
    "04", "The evidence", "Where it happened.",
    f"Every case in the Washington Post file, {PT_FIRST}–{PT_LAST}. Orange stayed open, green got closed.",
    f"Source: {SRC_POST} (its own disposition, not the FBI definition). Data runs to April {PT_LAST}. "
    "Locations rounded to about 1 km on this slide.",
    notes=(
        "SPEAKER: Peter. Site page: 04 Map. Move the year slider live; it redraws the map.\n\n"
        f"{N_PTS:,} Dallas homicides in the Post's file, {PT_FIRST} to April {PT_LAST}: {N_OPEN:,} open or no "
        f"arrest, {N_PTS - N_OPEN:,} closed (any Closed outcome).\n\n"
        "The live map is interactive; this slide is a simplified dot plot of the same cases with locations "
        "rounded to about a kilometer. Aggregate view only.\n\n"
        "The busiest-beats table under the map needs the city download, which isn't on the server, so the live "
        "page shows a note there. Don't click into it during the talk."
    ),
)
chart_panel(sl, M, 2.3, 8.2, 4.55)
xy = XyChartData()
s_closed, s_open = xy.add_series("Closed"), xy.add_series("Open / no arrest")
for r_ in pts.itertuples():
    (s_open if r_.disposition == OPEN else s_closed).add_data_point(r_.lon, r_.lat)
ch = sl.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER, Inches(M + 0.1), Inches(2.4), Inches(8.0), Inches(4.35),
                         xy).chart
style_chart(ch, legend=True, size=10)
for ser_, col in ((ch.series[0], rgb("3A9D5D")), (ch.series[1], rgb("E8772E"))):
    ser_.marker.style = XL_MARKER_STYLE.CIRCLE
    ser_.marker.size = 5
    ser_.marker.format.fill.solid()
    ser_.marker.format.fill.fore_color.rgb = col
    ser_.marker.format.line.fill.background()
    ser_.format.line.fill.background()
ch.value_axis.has_major_gridlines = False
for ax in (ch.value_axis, ch.category_axis):
    ax.visible = False
lat_lo, lat_hi = pts.lat.quantile(.005), pts.lat.quantile(.995)
lon_lo, lon_hi = pts.lon.quantile(.005), pts.lon.quantile(.995)
ch.value_axis.minimum_scale, ch.value_axis.maximum_scale = round(lat_lo - .02, 2), round(lat_hi + .02, 2)
ch.category_axis.minimum_scale, ch.category_axis.maximum_scale = round(lon_lo - .02, 2), round(lon_hi + .02, 2)
tx = M + 8.5
tw = W - M - tx
metric(sl, tx, 2.3, tw, 1.35, "Homicides shown", f"{N_PTS:,}", size=30)
metric(sl, tx, 3.9, tw, 1.35, "Open / no arrest", f"{N_OPEN:,}", top=rgb("E8772E"), size=30)
metric(sl, tx, 5.5, tw, 1.35, "Closed", f"{N_PTS - N_OPEN:,}", top=rgb("3A9D5D"), size=30)


# ======================================================================
# 5  What-If (05 / The evidence)
# ======================================================================
SHORTF = {"home_price_index": "Home prices", "county_unemployment": "Unemployment",
          "median_income": "Median income", "liquor_tax": "Liquor tax", "divorce_rate": "Divorce rate"}
fsorted = sorted(zip(FACTORS, [f for _, f in fits]), key=lambda t: t[1]["r"])
sl = new_slide(
    "05", "The evidence", "What if the numbers were different?",
    "Part 1: how many more cases a higher clearance rate means. Part 2: did outside conditions track it?",
    f"Part 1: {SRC_FBI}, {CS_SPAN}; years already at the target add nothing. Part 2: FRED and Texas series in "
    f"reports/fred_dallas.csv, annual means, Pearson r. {PARTIAL_YEAR} excluded from both.",
    notes=(
        "SPEAKER: Peter. Site tab: What-If. Move the slider live, then switch the factor dropdown.\n\n"
        "Part 1. For each complete year below the target, multiply that year's murders by the target and "
        "subtract what was actually cleared. Years already above it add zero.\n" +
        "\n".join(f"{lv}%: {dial[lv]:,} more cases" for lv in LEVELS) +
        f"\nThe site's slider starts at {DIAL_DEFAULT}%. Say it plainly: arithmetic on the real counts, not a "
        "prediction.\n\nPart 2. Each factor vs. the FBI clearance rate, complete years only:\n" +
        "\n".join(f"{lab}: r = {f['r']:+.2f}, n = {f['n']} ({year_span(f['rows'])})" for lab, f in fits) +
        "\n\nA correlation, not a cause: both numbers trend over decades, and that alone produces a strong r. "
        "A third factor like detective staffing could drive both."
    ),
)
PW = (W - 2 * M - 0.3) / 2
for k in range(2):
    chart_panel(sl, M + k * (PW + 0.3), 2.3, PW, 4.55)
text(sl, M + 0.25, 2.42, PW - 0.5, 0.3, "PART 1 · A HIGHER CLEARANCE RATE", size=11, font=MONO, color=AMBER_INK)
text(sl, M + 0.25, 2.72, PW - 0.5, 0.5,
     [[(f"{dial[DIAL_DEFAULT]:,} more", {"font": DISPLAY, "bold": True, "size": 24, "color": INK}),
       (f"  solved at {DIAL_DEFAULT}% every year, {CS_SPAN}", {"size": 13, "color": SOFT})]])
cd = CategoryChartData()
cd.categories = [f"{lv}%" for lv in LEVELS]
cd.add_series("More cases solved", [dial[lv] for lv in LEVELS])
ch = sl.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(M + 0.1), Inches(3.3), Inches(PW - 0.2),
                         Inches(3.45), cd).chart
style_chart(ch, size=12)
ch.plots[0].gap_width = 50
fill(ch.series[0], TAN)
pt = ch.series[0].points[LEVELS.index(DIAL_DEFAULT)]
pt.format.fill.solid()
pt.format.fill.fore_color.rgb = AMBER
pl = ch.plots[0]
pl.has_data_labels = True
pl.data_labels.number_format = "#,##0"
pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
pl.data_labels.font.size = Pt(13)
pl.data_labels.font.bold = True
pl.data_labels.font.color.rgb = INK
ch.value_axis.visible = False
ch.value_axis.has_major_gridlines = False
x2 = M + PW + 0.3
text(sl, x2 + 0.25, 2.42, PW - 0.5, 0.3, "PART 2 · OUTSIDE CONDITIONS", size=11, font=MONO, color=AMBER_INK)
text(sl, x2 + 0.25, 2.72, PW - 0.5, 0.5,
     [[("A correlation, not a cause.", {"font": DISPLAY, "bold": True, "size": 20, "color": INK})]])
cd = CategoryChartData()
cd.categories = [f"{SHORTF[col]}  r = {f['r']:+.2f}  (n={f['n']})".replace("-", "−") for (lab, col), f in fsorted]
cd.add_series("Correlation with clearance (r)", [round(f["r"], 2) for _, f in fsorted])
ch = sl.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(x2 + 0.1), Inches(3.3), Inches(PW - 0.2),
                         Inches(3.45), cd).chart
style_chart(ch, size=11)
ch.plots[0].gap_width = 40
fill(ch.series[0], TEAL)
ch.series[0].invert_if_negative = False
for i, (_, f) in enumerate(fsorted):
    p_ = ch.series[0].points[i]
    p_.format.fill.solid()
    p_.format.fill.fore_color.rgb = RUST if f["r"] < 0 else TEAL
for dpt in ch.series[0]._element.findall(qn("c:dPt")):   # keep negative bars filled
    inv = dpt.find(qn("c:invertIfNegative"))
    if inv is None:
        inv = dpt.makeelement(qn("c:invertIfNegative"), {})
        dpt.find(qn("c:idx")).addnext(inv)
    inv.set("val", "0")
ch.value_axis.minimum_scale, ch.value_axis.maximum_scale = -1, 1
ch.value_axis.major_unit = 0.5
ch.value_axis.tick_labels.number_format = "+0.0;−0.0;0"
ch.value_axis.tick_labels.number_format_is_linked = False
ch.category_axis.tick_labels.font.color.rgb = INK
ch.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW

# ======================================================================
# 6  Model
# ======================================================================
best = max(acc for _, acc in MODEL_ROWS)
sl = new_slide(
    "06", "The evidence", "Could we predict a cold case? No.",
    f"Three models, same inputs (year, month, location). None beat always guessing “solved” ({BASELINE:.1f}%).",
    f"Source: {SRC_POST}, {N_PTS:,} Dallas cases; reports/model_notes.md and reports/feature_importances.csv "
    "(week 13).",
    notes=(
        "SPEAKER: Peter. Site page: 06 Model.\n\n"
        "A cold case is a murder that was never solved: no arrest, no closure. We built three models to predict "
        "which cases would go cold from public data: logistic regression, a decision tree and a neural net, all "
        "given year, month and GPS location.\n\n" +
        "\n".join(f"{m}: {a:.1f}% ({a - BASELINE:+.1f} pts vs. always guessing solved)" for m, a in MODEL_ROWS) +
        f"\n\nAlways guessing solved is right {BASELINE:.1f}% of the time, because most cases do get closed. All "
        "three did worse.\n\nWhy: the two things that predict cold cases nationally, weapon and the victim-suspect "
        "relationship, aren't in the public data. The decision tree leaned mostly on longitude and latitude ("
        + ", ".join(f"{k} {v:.2f}" for k, v in imp.items()) +
        "). This isn't a modeling failure. It's a data gap. Hand off to Noel."
    ),
)
chart_panel(sl, M, 2.3, 7.3, 4.55)
cd = CategoryChartData()
cd.categories = [m for m, _ in MODEL_ROWS] + ["Always guess “solved”"]
cd.add_series("Test accuracy (%)", [a for _, a in MODEL_ROWS] + [BASELINE])
ch = sl.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(M + 0.15), Inches(2.4), Inches(7.0), Inches(4.35),
                         cd).chart
style_chart(ch, size=12)
ch.plots[0].gap_width = 50
fill(ch.series[0], TAN)
bp = ch.series[0].points[3]
bp.format.fill.solid()
bp.format.fill.fore_color.rgb = AMBER
ch.value_axis.minimum_scale, ch.value_axis.maximum_scale = 0, 70
pl = ch.plots[0]
pl.has_data_labels = True
pl.data_labels.number_format = '0.0"%"'
pl.data_labels.number_format_is_linked = False
pl.data_labels.font.size = Pt(15)
pl.data_labels.font.bold = True
pl.data_labels.font.color.rgb = INK
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
tx = M + 7.6
tw = W - M - tx
metric(sl, tx, 2.3, tw, 1.85, "Models that beat the baseline", "0 of 3", top=RUST, size=40,
       value_color=RUST)
card(sl, tx, 4.35, tw, 2.5, top=TEAL)
text(sl, tx + 0.25, 4.55, tw - 0.5, 0.35, "WHAT THE TREE LEANED ON", size=11, font=MONO, color=MUTED)
for i, (k, v) in enumerate(imp.items()):
    yy = 4.95 + i * 0.45
    text(sl, tx + 0.25, yy, 1.1, 0.35, k, size=13, color=INK)
    bw = (tw - 2.2) * v / imp.max()
    box(sl, tx + 1.35, yy + 0.06, max(bw, 0.03), 0.24, TEAL)
    text(sl, tx + 1.45 + bw, yy, 0.8, 0.35, f"{v:.2f}", size=12, font=MONO, color=MUTED)

# ======================================================================
# 7  Limits
# ======================================================================
def strip_md(t):
    return t.replace("**", "")


sl = new_slide(
    "07", "The honesty", "What we can't claim",
    "Everything here is an association, not a cause. These are the lines we don't cross.",
    "Source: dashboard What We Can't Claim page (src/findings.py).",
    notes=(
        "SPEAKER: Noel. Site page: 07 Limits.\n\n" +
        "\n\n".join(strip_md(x) for x in findings.CANT_CLAIM) +
        "\n\nThings that could explain our results but that we can't test:\n" +
        "\n".join(f"- {a}: {b}" for a, b in findings.CONFOUNDERS)
    ),
)
cw = (W - 2 * M - 0.3) / 2
for i, item in enumerate(findings.CANT_CLAIM):
    head = item.split("**")[1] if "**" in item else item
    x = M + (i % 2) * (cw + 0.3)
    y = 2.3 + (i // 2) * 1.35
    card(sl, x, y, cw, 1.2, top=RUST)
    text(sl, x + 0.25, y + 0.25, cw - 0.5, 0.8, head, size=19, font=DISPLAY, bold=True, color=INK,
         anchor=MSO_ANCHOR.MIDDLE)
text(sl, M, 5.1, W - 2 * M, 0.35, "WHAT COULD EXPLAIN OUR RESULTS, BUT WE CAN'T TEST", size=12, font=MONO,
     color=AMBER_INK)
qw = (W - 2 * M - 0.45) / 4
for i, (a, _) in enumerate(findings.CONFOUNDERS):
    x = M + i * (qw + 0.15)
    box(sl, x, 5.5, qw, 1.3, SURFACE, line=LINE)
    box(sl, x, 5.5, 0.06, 1.3, AMBER)
    text(sl, x + 0.25, 5.55, qw - 0.4, 1.2, a, size=15, bold=True, color=INK, anchor=MSO_ANCHOR.MIDDLE)

# ======================================================================
# 8  Recommendations
# ======================================================================
sl = new_slide(
    "08", "The handoff", "What Dallas could do differently.",
    findings.CAVEAT.split(". ", 1)[-1],
    "Source: dashboard Recommendations page (src/findings.py). Evidence for each is on the page named.",
    notes=(
        "SPEAKER: Noel. Site page: 08 Recommend. Slow down here; this is the selling point.\n\n" +
        findings.PITCH + "\n\n" +
        "\n\n".join(f"{i}. {r['title']}\nWhat the data shows: {r['found']}\nWhat we suggest: {r['do']}\n"
                    f"Evidence: {r['see']}" for i, r in enumerate(findings.RECOMMENDATIONS, 1)) +
        "\n\nRoom for further research:\n" + "\n".join(f"- {x}" for x in findings.FURTHER_RESEARCH)
    ),
)
rw = (W - 2 * M - 0.6) / 3
for i, rec in enumerate(findings.RECOMMENDATIONS):
    x = M + i * (rw + 0.3)
    card(sl, x, 2.3, rw, 3.35, top=AMBER)
    text(sl, x + 0.25, 2.45, 1, 0.55, f"{i + 1:02d}", size=28, font=DISPLAY, bold=True, color=AMBER_INK)
    text(sl, x + 0.25, 3.05, rw - 0.5, 1.2, rec["title"], size=17, font=DISPLAY, bold=True, color=INK)
    text(sl, x + 0.25, 4.42, rw - 0.5, 0.3, "WHAT WE SUGGEST", size=10, font=MONO, color=AMBER_INK)
    text(sl, x + 0.25, 4.7, rw - 0.5, 0.6, rec["do"], size=13, color=SOFT)
    text(sl, x + 0.25, 5.3, rw - 0.5, 0.3, f"EVIDENCE → {rec['see'].upper()}", size=9.5, font=MONO, color=MUTED)
text(sl, M, 5.88, W - 2 * M, 0.3, "ROOM FOR FURTHER RESEARCH", size=11, font=MONO, color=AMBER_INK)
text(sl, M, 6.2, W - 2 * M, 0.7, [[("•  " + x, {})] for x in findings.FURTHER_RESEARCH], size=13, color=SOFT)

# ======================================================================
# 8b  How Dallas could lower the homicide rate (its own slide, right after Recommendations)
# ======================================================================
sl = new_slide(
    "09", "The selling point", "How Dallas could lower the homicide rate.",
    "What Dallas could track or do differently, based on the data.",
    "Source: dashboard Recommendations page, 'How Dallas could lower the homicide rate' (src/findings.py).",
    notes=(
        "SPEAKER: Noel. Site page: 08 Recommend, scroll to the bottom section.\n\n" +
        findings.LOWER_RATE_PITCH + "\n\n" + findings.LOWER_RATE_CAVEAT + "\n\n" +
        "\n\n".join(f"{i}. {r['title']}\nWhat the data shows: {r['found']}\nWhat we suggest: {r['do']}\n"
                    f"Evidence: {r['see']}" for i, r in enumerate(findings.LOWER_RATE, 1))
    ),
)
rw = (W - 2 * M - 0.6) / 3
rh, gap = 1.74, 0.1   # six recommendations: a 3 x 2 grid
for i, rec in enumerate(findings.LOWER_RATE):
    x = M + (i % 3) * (rw + 0.3)
    y = 2.3 + (i // 3) * (rh + gap)
    card(sl, x, y, rw, rh, top=AMBER)
    text(sl, x + 0.2, y + 0.12, 0.55, 0.45, f"{i + 1:02d}", size=18, font=DISPLAY, bold=True, color=AMBER_INK)
    text(sl, x + 0.72, y + 0.12, rw - 0.9, 0.6, rec["title"], size=13, font=DISPLAY, bold=True, color=INK)
    text(sl, x + 0.2, y + 0.86, rw - 0.4, 0.62, rec["do"], size=10.5, color=SOFT)
    text(sl, x + 0.2, y + 1.46, rw - 0.4, 0.24, f"EVIDENCE → {rec['see'].upper()}", size=8, font=MONO, color=MUTED)
text(sl, M, 6.05, W - 2 * M, 0.5, findings.LOWER_RATE_CAVEAT, size=11.5, color=MUTED)

# ======================================================================
# 9  Sources
# ======================================================================
sl = new_slide(
    "A1", "Appendix", "Where every number comes from.",
    "Five public sources. Every number on the site and in this deck is computed from them.",
    "Privacy: " + PRIVACY,
    notes=(
        "SPEAKER: Noel. Site page: A1 Sources (and A2 Methodology for the poverty test).\n\n" +
        "\n".join(f"- {x['cite']}" for x in SOURCES) +
        "\n\nClose: aggregate data only, no victim names, associations not causes. Code: "
        "github.com/peteEdu27/Forensic_Four. " + LIVE_NOTE + "\n\nThen take questions."
    ),
)
scol = [COFFEE, TEAL, AMBER, RUST, SOFT]


def _host(url):
    parts = url.split("//")[1].split("/")
    host = parts[0].removeprefix("www.")
    return f"{host}/{parts[1]}" if host == "github.com" else host



for i, x_ in enumerate(SOURCES):
    y = 2.35 + i * 0.88
    box(sl, M, y, 0.12, 0.7, scol[i % len(scol)])
    text(sl, M + 0.35, y, 7.0, 0.7, [[(x_["name"].split(" (")[0] if len(x_["name"]) > 48 else x_["name"], {"bold": True, "color": INK, "size": 17, "font": DISPLAY})],
                                     [(x_["used_for"], {"size": 12, "color": MUTED})]], anchor=MSO_ANCHOR.MIDDLE)
    text(sl, M + 7.6, y, W - 2 * M - 7.6, 0.7, [[(x_["years"], {"size": 13, "color": SOFT})],
                                               [(_host(x_["link"]),
                                                 {"size": 11, "color": TEAL, "font": MONO})]],
         anchor=MSO_ANCHOR.MIDDLE)


# ======================================================================
# 10  Methodology (A2 / Appendix)
# ======================================================================
OLS = (LIVE / "reports" / "factor_ols.txt").read_text(encoding="utf-8")


def _ols(block, term):
    part = OLS.split(f"=== {block} ===")[1].split("\n=== ")[0]
    row = re.search(rf"^{term}\s+(\S+)\s+\S+\s+\S+\s+(\S+)", part, re.M)
    r2 = re.search(r"R-squared:\s+(\S+)", part).group(1)
    nobs = re.search(r"No\. Observations:\s+(\S+)", part).group(1)
    return float(row.group(1)), float(row.group(2)), float(r2), int(nobs)


pc, pp, pr2, pn = _ols("PRIMARY", "poverty_pct")
lc, lp, lr2, ln = _ols("LAG-1", "poverty_pct_lag1")
sl = new_slide(
    "A2", "Appendix", "Methodology.",
    "Definitions, sources and the week-12 poverty test, so every number can be reproduced.",
    "Sources: reports/SOURCES.md; reports/factor_ols.txt (src/factor.py, statsmodels OLS); U.S. Census ACS 1-year "
    "poverty (B17001), 2005–2024 without 2020. Code: github.com/peteEdu27/Forensic_Four.",
    notes=(
        "SPEAKER: Noel. Site tab: Methodology (the View source code on GitHub button is at the top).\n\n"
        "Every file in reports/ is generated by a script in src/, except SOURCES.md, model_notes.md and "
        "factor_writeup.md, which are written by hand. Rebuild with python -m src.get_data, then each script.\n\n"
        "What cleared means, by source:\n"
        "- FBI (Series, What-If): cleared by arrest or exceptional means, counted in the year the clearance "
        "happened, so a year can include prior-year cases.\n"
        "- Washington Post on the Map: green = Closed by arrest or Closed without arrest.\n"
        "- Washington Post in the Model: solved = Closed by arrest only.\n\n"
        "The poverty test, pre-registered: we hypothesized poverty goes with LOWER clearance. "
        f"Result: {pc:+.2f} clearance points per point of poverty, p = {pp:.3f}, R-squared {pr2:.3f}, "
        f"n = {pn} years. It came out in the opposite direction, and we reported it as-is. With last year's "
        f"poverty: {lc:+.2f}, p = {lp:.3f}, not significant (n = {ln}). Top suspected confounder: detective "
        "staffing, which isn't in any public file.\n\nClose and take questions."
    ),
)
text(sl, M, 2.3, 7.2, 0.3, "WHAT “CLEARED” MEANS, BY SOURCE", size=11, font=MONO, color=AMBER_INK)
defs3 = [("FBI · Series, What-If", "Arrest or exceptional means, counted in the year it was cleared. "
          "A year can include older cases.", COFFEE),
         ("Washington Post · Map", "Green = Closed by arrest or Closed without arrest.", rgb("3A9D5D")),
         ("Washington Post · Model", "Solved = Closed by arrest only.", TEAL)]
for i, (t_, d_, col) in enumerate(defs3):
    yy = 2.65 + i * 1.08
    box(sl, M, yy, 7.2, 0.95, SURFACE, line=LINE)
    box(sl, M, yy, 0.06, 0.95, col)
    text(sl, M + 0.3, yy + 0.05, 6.75, 0.85, [[(t_, {"bold": True, "size": 15, "color": INK})],
                                             [(d_, {"size": 13, "color": SOFT})]], anchor=MSO_ANCHOR.MIDDLE)
box(sl, M, 5.95, 7.2, 0.9, SURFACE, line=LINE)
box(sl, M, 5.95, 0.06, 0.9, AMBER)
text(sl, M + 0.3, 5.95, 6.75, 0.9,
     [[("Reproducible. ", {"bold": True, "color": INK}),
       ("Every file in reports/ is built by a script in src/. Code: github.com/peteEdu27/Forensic_Four", {})]],
     size=13, color=SOFT, anchor=MSO_ANCHOR.MIDDLE)
tx = M + 7.5
tw = W - M - tx
card(sl, tx, 2.3, tw, 4.55, top=AMBER)
text(sl, tx + 0.3, 2.5, tw - 0.6, 0.3, "WEEK-12 POVERTY TEST (PRE-REGISTERED)", size=11, font=MONO, color=MUTED)
text(sl, tx + 0.3, 2.9, tw - 0.6, 0.9, f"{pc:+.2f}", size=54, font=DISPLAY, bold=True, color=AMBER_INK)
text(sl, tx + 0.3, 3.95, tw - 0.6, 2.8, [
    [("clearance points per point of poverty", {"size": 15, "color": INK, "bold": True})],
    [(f"p = {pp:.3f}, R² = {pr2:.2f}, n = {pn} years", {"size": 13, "font": MONO, "color": MUTED})],
    [("We predicted the opposite sign and reported it as-is.", {"size": 14})],
    [(f"Last year's poverty: p = {lp:.3f}, not significant.", {"size": 14})],
], color=SOFT, space_after=8)

prs.save(args.out)
print(f"wrote {args.out} with {_count} slides")
