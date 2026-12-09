# tests/test_site_data.py - checks for src/get_dart.py and src/site_data.py
#
# Small hand-made tables, so the expected answers can be worked out on paper.
import pandas as pd
import pytest

from src.get_dart import by_year
from src.site_data import correlation, dial, gap_summary, gap_table, outside_table
from src.series import PARTIAL_YEAR


def test_dart_by_year_sums_modes_and_flags_partial_years():
    rows = [{"date": f"2024-{m:02d}-01", "mode": mode, "upt": "10"}
            for m in range(1, 13) for mode in ("MB", "LR")]
    rows += [{"date": "2025-01-01", "mode": "MB", "upt": "7"}]
    out = by_year(rows).set_index("year")
    assert out.loc[2024, "trips"] == 240          # 12 months x 2 modes x 10
    assert out.loc[2024, "months"] == 12 and not out.loc[2024, "partial"]
    assert out.loc[2025, "trips"] == 7 and out.loc[2025, "partial"]


def series(years_reported_cleared):
    s = pd.DataFrame(years_reported_cleared, columns=["year", "reported", "cleared"])
    s["clearance"] = s["cleared"] / s["reported"]
    return s


def test_gap_table_keeps_both_counts_and_notes_partial_years():
    s = series([(2014, 100, 50), (2015, 200, 100), (PARTIAL_YEAR, 50, 20)])
    city = pd.DataFrame({"year": [2014, 2015, PARTIAL_YEAR, PARTIAL_YEAR + 1],
                         "city_rows": [30, 100, 40, 10]})
    g = gap_table(s, city).set_index("year")
    assert g.loc[2015, "share"] == 0.5
    assert g.loc[2015, "fbi_murders"] == 200 and g.loc[2015, "city_rows"] == 100
    assert "June 1, 2014" in g.loc[2014, "note"]
    assert "partial" in g.loc[PARTIAL_YEAR, "note"]
    assert pd.isna(g.loc[PARTIAL_YEAR + 1, "share"])


def test_gap_summary_uses_only_full_years_in_both_sources():
    s = series([(2014, 100, 50), (2015, 200, 100), (2016, 100, 50), (PARTIAL_YEAR, 50, 20)])
    city = pd.DataFrame({"year": [2014, 2015, 2016, PARTIAL_YEAR],
                         "city_rows": [30, 100, 60, 40]})
    summ = gap_summary(gap_table(s, city))
    assert summ["fbi_murders"] == 300 and summ["city_rows"] == 160
    assert summ["missing"] == 140
    assert summ["share"] == pytest.approx(160 / 300, abs=0.001)


def test_dial_matches_the_hand_count():
    # at 60%: 2000 needs 60 cleared, had 50 -> +10; 2001 already at 70 -> +0
    s = series([(2000, 100, 50), (2001, 100, 70), (PARTIAL_YEAR, 100, 0)])
    d = dial(s)
    assert d["extra"]["60"] == 10
    assert d["extra"]["30"] == 0
    assert d["actual_overall_pct"] == 60.0       # partial year left out


def test_correlation_reports_r_n_and_dropped_years():
    df = pd.DataFrame({"year": [1, 2, 3, 4, 5], "x": [1, 2, 3, 4, 5],
                       "y": [2, 4, 6, 8, 100]})
    full = correlation(df, "x", "y")
    clean = correlation(df, "x", "y", drop_years=(5,))
    assert full["n"] == 5 and clean["n"] == 4
    assert clean["r"] == pytest.approx(1.0)
    assert clean["dropped"] == [5]


def test_outside_table_rate_per_100k_and_skips_partial_dart_years():
    s = series([(2019, 100, 50), (2020, 200, 100)])
    dart = pd.DataFrame({"year": [2019, 2020], "trips": [10, 5], "partial": [False, True]})
    census = pd.DataFrame({"year": [2019], "poverty_rate": [0.2], "unemployment_rate": [0.05],
                           "population": [1_000_000]})
    t = outside_table(s, dart, census).set_index("year")
    assert t.loc[2019, "rate_per_100k"] == 10.0
    assert pd.isna(t.loc[2020, "trips"])          # partial DART year not used
    assert pd.isna(t.loc[2020, "rate_per_100k"])  # no population estimate
