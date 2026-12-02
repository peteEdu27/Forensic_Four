# tests/test_dashboard.py - checks for src/dashboard.py (the numbers behind src/app.py)
# Tiny hand-built frames, same as the other test files: no data/ needed.


import pandas as pd
import pytest

from src.dashboard import (complete_years, extra_cleared, headline_stats,
                           read_text_if_exists, year_span)
from src.series import PARTIAL_YEAR


def make_series(rows):
    """rows: [(year, reported, cleared), ...] -> shaped like dallas_series.csv"""
    s = pd.DataFrame(rows, columns=["year", "reported", "cleared"])
    s["clearance"] = s["cleared"] / s["reported"]
    return s


def test_extra_cleared_counts_only_shortfall_years():
    s = make_series([(2000, 100, 50), (2001, 100, 90)])
    extra = extra_cleared(s, 60)
    # 2000: 60 - 50 = 10 more; 2001 is already above 60%, adds 0 and subtracts 0
    assert extra.tolist() == pytest.approx([10, 0])
    assert extra.sum() == pytest.approx(10)


def test_extra_cleared_at_zero_rate_is_zero():
    s = make_series([(2000, 100, 50), (2001, 80, 20)])
    assert extra_cleared(s, 0).sum() == 0


def test_complete_years_drops_partial_year():
    s = make_series([(PARTIAL_YEAR - 1, 100, 50), (PARTIAL_YEAR, 10, 5)])
    assert complete_years(s)["year"].tolist() == [PARTIAL_YEAR - 1]


def test_headline_stats_ignores_partial_year():
    s = make_series([(2000, 100, 40), (2001, 100, 80), (PARTIAL_YEAR, 10, 10)])
    st = headline_stats(s)
    assert st["unsolved"] == 60 + 20
    assert st["worst_year"] == 2000 and st["worst_pct"] == pytest.approx(40)
    assert st["best_year"] == 2001       # not the partial year's 100%


def test_year_span():
    assert year_span(make_series([(1965, 1, 1), (2024, 1, 1)])) == "1965–2024"


def test_read_text_if_exists(tmp_path):
    f = tmp_path / "notes.md"
    assert read_text_if_exists(f) is None
    f.write_text("three careful sentences", encoding="utf-8")
    assert read_text_if_exists(f) == "three careful sentences"


def test_top_beats_reads_case_db(tmp_path):
    import sqlite3
    from src.queries import top_beats
    db = tmp_path / "case.db"
    con = sqlite3.connect(db)
    pd.DataFrame({"beat": ["111", "111", "222", None]}).to_sql("incidents", con)
    con.close()
    beats = top_beats(db)
    assert beats.to_dict("records") == [{"beat": "111", "n": 2}, {"beat": "222", "n": 1}]
