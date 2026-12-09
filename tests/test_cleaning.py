# tests/test_cleaning.py - checks for src/cleaning.py (the Data Cleaning tab)
# Tiny hand-built frames, same as the other test files: no data/ needed.

from pathlib import Path

import pandas as pd
import pytest

from src.cleaning import (BEFORE_AFTER, FIXES, LIBRARIES, fbi_vs_city, fbi_vs_post,
                          library_table, solved_definitions)

ROOT = Path(__file__).resolve().parents[1]


def make_series(rows):
    """rows: [(year, reported, cleared), ...] -> shaped like dallas_series.csv"""
    s = pd.DataFrame(rows, columns=["year", "reported", "cleared"])
    s["clearance"] = s["cleared"] / s["reported"]
    return s


def make_points(rows):
    """rows: [(year, disposition), ...] -> shaped like map_points.csv"""
    p = pd.DataFrame(rows, columns=["year", "disposition"])
    p["lat"], p["lon"] = 32.78, -96.80
    return p


def test_fbi_vs_city_gap_and_share():
    s = make_series([(2014, 100, 60), (2015, 200, 100)])
    city = pd.DataFrame({"year": [2015, 2016], "murders": [50, 70]})
    out = fbi_vs_city(s, city)
    # only the year both sources have
    assert out["year"].tolist() == [2015]
    assert out["missing_from_feed"].tolist() == [150]
    assert out["feed_share"].tolist() == pytest.approx([0.25])


def test_fbi_vs_post_counts_arrests_only():
    s = make_series([(2010, 5, 4)])
    p = make_points([(2010, "Closed by arrest"), (2010, "Closed without arrest"),
                     (2010, "Open/No arrest"), (2011, "Closed by arrest")])
    out = fbi_vs_post(s, p)
    row = out.iloc[0]
    assert len(out) == 1
    assert (row.post_cases, row.post_arrests) == (3, 1)
    assert (row.case_gap, row.solved_gap) == (2, 3)


def test_solved_definitions_differ_on_closed_without_arrest():
    p = make_points([(2010, "Closed by arrest"), (2010, "Closed without arrest"),
                     (2010, "Open/No arrest"), (2010, "Open/No arrest")])
    out = solved_definitions(p)
    assert out["solved"].tolist() == [1, 2]
    assert out["share"].tolist() == pytest.approx([0.25, 0.5])


@pytest.mark.parametrize("item", FIXES + BEFORE_AFTER,
                         ids=lambda i: i.get("problem") or i["title"])
def test_every_cited_file_exists(item):
    for path in item["where"].split("·")[0].split(","):
        assert (ROOT / path.strip()).exists(), path


def test_library_table_has_every_library():
    table = library_table()
    assert table["library"].tolist() == [name for name, _, _ in LIBRARIES]
    assert table["version"].str.strip().ne("").all()
