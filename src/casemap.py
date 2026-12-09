# src/casemap.py - Week 10: Operation The Picture (part 2, the map)
# Goal: put every Washington Post Dallas homicide (2007 to early 2017) on a
# map of Dallas, colored by whether anyone was arrested, and save it to
# reports/dallas_map.html. It also writes reports/map_points.csv (year, place and
# outcome only), which the dashboard filters by year. data/ is gitignored, so the
# dashboard can't count on having the raw file.
#
# Run from the repo root (after python -m src.get_data):
#   python -m src.casemap
#
# Definition: this map uses the Post's disposition column. "Open/No arrest" is
# orange; "Closed by arrest" and "Closed without arrest" are green. That is
# NOT the FBI clearance definition used in src/charts.py.
#
# Aggregate analysis only. get_data.py already dropped victim names, and no
# marker carries a popup or tooltip with case details.

from pathlib import Path

import folium
import pandas as pd

WAPO_FILE = Path("data/wapo_dallas.csv")
OUT_FILE = Path("reports/dallas_map.html")
POINTS_FILE = Path("reports/map_points.csv")

EXPECTED_MARKERS = 1567
OPEN = "Open/No arrest"
OPEN_COLOR, CLOSED_COLOR = "orange", "green"

DALLAS_CENTER = [32.78, -96.80]


# ============================================================
# STEP 1: load the cases, drop any that can't be placed
# ============================================================

def load_cases(path=WAPO_FILE):
    """Return (cases with coordinates, number of rows dropped for NaN lat/lon).

    A single NaN lat or lon makes the folium map render blank.
    """
    w = pd.read_csv(path)
    placed = w.dropna(subset=["lat", "lon"])
    return placed, len(w) - len(placed)


def to_points(w):
    """The only columns the dashboard's map needs: no case ids, no victim details."""
    points = w[["lat", "lon", "disposition"]].copy()
    points.insert(0, "year", w["reported_date"] // 10000)      # 20070103 -> 2007
    return points.sort_values(["year", "lat", "lon", "disposition"])


def in_years(points, first, last):
    """Cases reported from first through last, both included."""
    return points[points["year"].between(first, last)]


def marker_color(disposition):
    return OPEN_COLOR if disposition == OPEN else CLOSED_COLOR


# ============================================================
# STEP 2: build the map
# ============================================================

def year_label(first, last):
    return f"{first}" if first == last else f"{first}–{last}"


def legend_html(n_open, n_closed, years="2007–2017"):
    """Fixed legend box; the counts come from the data, not typed in."""
    return f"""
<div style="position:fixed;bottom:30px;left:30px;background:white;padding:8px 12px;
border:1px solid #999;font-family:sans-serif;font-size:13px;z-index:9999">
<b>Dallas homicides {years}</b><br>
<span style="color:{OPEN_COLOR}">●</span> Open / no arrest ({n_open:,})<br>
<span style="color:{CLOSED_COLOR}">●</span> Closed ({n_closed:,})<br>
Source: Washington Post Unsolved Homicide Database
</div>"""


ESRI_TILES = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}"
ESRI_ATTR = "Tiles &copy; Esri"


def make_map(w, years="2007–2017"):
    """One CircleMarker per case, colored by disposition, plus a legend."""
    # default OpenStreetMap tiles (deck 10, slide 6) get blocked in some
    # environments, and the supplement's "cartodbpositron" now needs a CARTO
    # API key and can render blank. Esri's basemap needs neither.
    m = folium.Map(location=DALLAS_CENTER, zoom_start=11,
                    tiles=ESRI_TILES, attr=ESRI_ATTR)

    for _, row in w.iterrows():
        color = marker_color(row["disposition"])
        folium.CircleMarker(
            location=[row["lat"], row["lon"]],
            radius=4, color=color, fill=True, fill_color=color, fill_opacity=0.85, weight=1,
        ).add_to(m)

    n_open = int((w["disposition"] == OPEN).sum())
    m.get_root().html.add_child(
        folium.Element(legend_html(n_open, len(w) - n_open, years)))
    # browser auto-dark / contrast modes otherwise repaint the SVG dots grey
    m.get_root().header.add_child(folium.Element(
        '<meta name="color-scheme" content="only light">'
        '<style>:root, svg, .leaflet-interactive { color-scheme: only light; '
        'forced-color-adjust: none; }</style>'))
    return m


def main():
    w, dropped = load_cases()
    print(f"{WAPO_FILE}: {len(w)} cases with coordinates, "
          f"{dropped} dropped for missing lat/lon (expect {EXPECTED_MARKERS} markers)")
    print(w["disposition"].value_counts().to_string())

    m = make_map(w)
    OUT_FILE.parent.mkdir(exist_ok=True)
    m.save(OUT_FILE)
    print(f"wrote {OUT_FILE}: {len(w)} markers")

    points = to_points(w)
    points.to_csv(POINTS_FILE, index=False)
    print(f"wrote {POINTS_FILE}: {len(points)} rows")


if __name__ == "__main__":
    main()
