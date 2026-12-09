# src/dashboard.py - Week 14: the numbers behind src/app.py
#
# Everything here is plain pandas, with no streamlit import, so pytest can check
# it without a browser. src/app.py only lays these results out on the page.
#
# "Cleared" is the FBI UCR definition throughout (arrest OR exceptional means,
# counted in the year the clearance happened). See src/series.py.

from pathlib import Path

import pandas as pd

from src.series import PARTIAL_YEAR


def complete_years(s: pd.DataFrame, partial=PARTIAL_YEAR) -> pd.DataFrame:
    """Drop the year that is still being reported. s has a 'year' column."""
    return s[s["year"] != partial]


# ============================================================
# The what-if machine (deck 14, slide 5)
# ============================================================

def extra_cleared(s: pd.DataFrame, rate_pct: float) -> pd.Series:
    """Per year: cases that would have been cleared at rate_pct, beyond those that were.

    Years already at or above rate_pct contribute 0. They are NOT netted
    against the shortfall years: the question is "how many more", not "net".
    """
    cf_cleared = s["reported"] * rate_pct / 100
    return (cf_cleared - s["cleared"]).clip(lower=0)


def association(s: pd.DataFrame, extra: pd.DataFrame, col: str) -> dict:
    """Clearance % vs one outside yearly factor: rows, Pearson r, and a straight-line fit.

    Complete years only, and only years both sources have. A fit is a description
    of the past years, not a cause.
    """
    both = (complete_years(s)[["year", "reported", "cleared", "clearance"]]
            .merge(extra[["year", col]], on="year").dropna())
    both["clearance_pct"] = both["clearance"] * 100
    x, y = both[col], both["clearance_pct"]
    slope = x.cov(y) / x.var()
    return {"rows": both, "n": len(both), "r": float(x.corr(y)),
            "slope": float(slope), "intercept": float(y.mean() - slope * x.mean())}


def fitted_clearance(fit: dict, value: float) -> float:
    """The line's clearance % at value, clipped to 0-100."""
    return min(100.0, max(0.0, fit["intercept"] + fit["slope"] * value))


def year_span(s: pd.DataFrame) -> str:
    return f"{int(s['year'].min())}–{int(s['year'].max())}"


# ============================================================
# Stretch: the st.metric row
# ============================================================

def headline_stats(s: pd.DataFrame) -> dict:
    """Cumulative unsolved, worst year, best year, over complete years only.

    Unsolved = reported - cleared, summed. Because the FBI counts prior-year
    cases in a year's cleared column, this is a net figure, not a case count.
    """
    full = complete_years(s).set_index("year")
    return {
        "unsolved": int((full["reported"] - full["cleared"]).sum()),
        "worst_year": int(full["clearance"].idxmin()),
        "worst_pct": float(full["clearance"].min() * 100),
        "best_year": int(full["clearance"].idxmax()),
        "best_pct": float(full["clearance"].max() * 100),
    }


def read_text_if_exists(path: Path) -> str | None:
    """File contents, or None if this laptop hasn't produced it yet."""
    return path.read_text(encoding="utf-8") if path.exists() else None
