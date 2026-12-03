# tests/test_predict.py - checks for src/predict.py
# Tiny hand-built frames only: data/wapo_dallas.csv is gitignored.

import pandas as pd
import pytest

from src.predict import (baseline, build_features, grouped_split, load_cases,
                         make_models, score_table, split, tree_importances)


def make_cases(tmp_path, n=40, ages="Unknown"):
    """n fake cases, two per day and place, half of them solved."""
    half = [i // 2 for i in range(n)]
    path = tmp_path / "w.csv"
    pd.DataFrame({
        "reported_date": [20100101 + d for d in half],
        "victim_race": "Unknown", "victim_sex": "Unknown", "victim_age": ages,
        "lat": [32.7 + d * 0.001 for d in half],
        "lon": [-96.8 + d * 0.001 for d in half],
        "disposition": ["Closed by arrest", "Open/No arrest"] * (n // 2),
    }).to_csv(path, index=False)
    return load_cases(path)


def test_only_closed_by_arrest_counts_as_solved(tmp_path):
    path = tmp_path / "w.csv"
    pd.DataFrame({
        "reported_date": [20100101] * 3, "victim_age": ["30", "Unknown", "41"],
        "disposition": ["Closed by arrest", "Closed without arrest", "Open/No arrest"],
    }).to_csv(path, index=False)
    assert load_cases(path)["unsolved"].tolist() == [0, 1, 1]


def test_all_unknown_columns_are_dropped_but_no_cases_are(tmp_path):
    X, y, dropped = build_features(make_cases(tmp_path))
    # every fake case is in January 2010, so year and month go too
    assert set(dropped) == {"age", "year", "month", "victim_sex", "victim_race"}
    assert list(X.columns) == ["lat", "lon"]
    assert len(X) == len(y) == 40


def test_known_ages_are_kept_and_unknown_rows_dropped(tmp_path):
    X, y, _ = build_features(make_cases(tmp_path, ages=["30", "41", "Unknown", "55"] * 10))
    assert "age" in X.columns
    assert len(X) == len(y) == 30


def test_outcome_is_never_a_feature(tmp_path):
    X, _, _ = build_features(make_cases(tmp_path))
    assert not {"disposition", "unsolved"} & set(X.columns)


def test_baseline_is_the_bigger_share():
    assert baseline(pd.Series([0, 0, 0, 1])) == 0.75
    assert baseline(pd.Series([1, 1, 1, 0])) == 0.75


def test_split_and_scores_repeat_exactly(tmp_path):
    X, y, _ = build_features(make_cases(tmp_path))
    first, second = split(X, y), split(X, y)
    assert len(first[1]) == 10                        # 25% of 40
    pd.testing.assert_frame_equal(
        score_table({"tree": make_models()["tree"]}, *first),
        score_table({"tree": make_models()["tree"]}, *second))


def test_grouped_split_never_separates_same_day_and_place(tmp_path):
    w = make_cases(tmp_path)
    X, y, _ = build_features(w)
    X_tr, X_te, _, _ = grouped_split(w, X, y)
    keys = ["reported_date", "lat", "lon"]
    train = set(map(tuple, w.loc[X_tr.index, keys].values))
    test = set(map(tuple, w.loc[X_te.index, keys].values))
    assert train and test and not train & test


def test_importances_are_sorted_and_sum_to_one():
    X = pd.DataFrame({"lat": range(20), "lon": [0, 1] * 10})
    tree = make_models()["tree"].fit(X, [0] * 10 + [1] * 10)
    imp = tree_importances(tree, X.columns)
    assert imp.index[0] == "lat" and imp.index.name == "feature"
    assert imp.sum() == pytest.approx(1)
