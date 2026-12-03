"""Week 13: Operation The Model. Run: python -m src.predict
(after python -m src.get_data)"""
# src/predict.py - Week 13: The Models
# Goal: see which case details predict "unsolved", using three models, one
# honest 75/25 split, and the majority baseline printed next to them.
#
# Definition: "unsolved" = the Post's disposition is anything other than
# "Closed by arrest". So "Closed without arrest" counts as unsolved here. That
# is NOT the FBI clearance definition used in src/series.py.
#
# The week 13 handout also uses age, sex and race. In the Post's file all three
# are "Unknown" for every Dallas case, so the handout's dropna on age would
# leave 0 rows. build_features() drops a column that holds no information and
# says so, instead of dropping the cases.
#
# Aggregate analysis only. get_data.py already dropped victim names.

import warnings
from pathlib import Path

import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

WAPO_FILE = Path("data/wapo_dallas.csv")
IMPORTANCES_OUT = Path("reports/feature_importances.csv")

SOLVED = "Closed by arrest"
SEED = 42
TEST_SIZE = 0.25
N_REPEATS = 50

NUMERIC = ["age", "year", "month", "lat", "lon"]
CATEGORICAL = ["victim_sex", "victim_race"]


# ============================================================
# STEP 1: the feature table
# ============================================================

def load_cases(path=WAPO_FILE) -> pd.DataFrame:
    w = pd.read_csv(path)
    date = pd.to_datetime(w["reported_date"], format="%Y%m%d")
    w["year"] = date.dt.year
    w["month"] = date.dt.month
    w["age"] = pd.to_numeric(w["victim_age"], errors="coerce")  # "Unknown" -> NaN
    w["unsolved"] = (w["disposition"] != SOLVED).astype(int)
    return w


def build_features(w: pd.DataFrame):
    """Return (X, y, columns dropped because they hold fewer than two values)."""
    wanted = NUMERIC + CATEGORICAL
    dropped = [c for c in wanted if w[c].nunique() < 2]   # NaN is not a value
    kept = [c for c in wanted if c not in dropped]
    cases = w.dropna(subset=[c for c in NUMERIC if c in kept])
    X = pd.get_dummies(cases[kept], drop_first=True,
                       columns=[c for c in CATEGORICAL if c in kept])
    return X, cases["unsolved"], dropped


# ============================================================
# STEP 2: three models, one table
# ============================================================

def make_models() -> dict:
    return {
        "logistic": make_pipeline(StandardScaler(),
                                  LogisticRegression(max_iter=1000)),
        "tree": DecisionTreeClassifier(max_depth=4, random_state=SEED),
        "mlp": make_pipeline(
            StandardScaler(),
            MLPClassifier(hidden_layer_sizes=(32, 16), max_iter=500,
                          random_state=SEED)),
    }


def split(X, y, seed=SEED):
    return train_test_split(X, y, test_size=TEST_SIZE, random_state=seed)


def baseline(y_test) -> float:
    """Score from always guessing the more common answer."""
    share = float(y_test.mean())
    return max(share, 1 - share)


def score_table(models: dict, X_tr, X_te, y_tr, y_te) -> pd.DataFrame:
    """Fit every model. One row each: train score, test score, and how far the
    test score is above the baseline, in percentage points."""
    base = baseline(y_te)
    rows = []
    for name, m in models.items():
        m.fit(X_tr, y_tr)
        test = m.score(X_te, y_te)
        rows.append({"model": name, "train": m.score(X_tr, y_tr), "test": test,
                     "pts_vs_baseline": (test - base) * 100})
    return pd.DataFrame(rows)


# ============================================================
# STEP 3: what the models leaned on
# ============================================================

def logistic_coefs(model, columns) -> pd.Series:
    """Standardized, so sizes compare. Positive = associated with unsolved."""
    coef = model.named_steps["logisticregression"].coef_[0]
    return pd.Series(coef, index=columns, name="coef").sort_values()


def tree_importances(model, columns) -> pd.Series:
    imp = pd.Series(model.feature_importances_, index=columns, name="importance")
    imp.index.name = "feature"
    return imp.sort_values(ascending=False)


# ============================================================
# STEP 4: two checks on whether the seed-42 result is luck
# ============================================================

def grouped_split(w: pd.DataFrame, X, y):
    """Same 75/25 idea, but victims reported on the same day at the same place
    stay on one side, so a double homicide can't leak its own answer."""
    key = w.loc[X.index].groupby(["reported_date", "lat", "lon"]).ngroup()
    gss = GroupShuffleSplit(n_splits=1, test_size=TEST_SIZE, random_state=SEED)
    tr, te = next(gss.split(X, y, key))
    return X.iloc[tr], X.iloc[te], y.iloc[tr], y.iloc[te]


def repeat_splits(X, y, n=N_REPEATS) -> pd.DataFrame:
    """Points above baseline for each model, over n other 75/25 splits."""
    rows = []
    for seed in range(n):
        table = score_table(make_models(), *split(X, y, seed))
        rows.append(table.set_index("model")["pts_vs_baseline"])
    return pd.DataFrame(rows).reset_index(drop=True)


def main() -> None:
    # The MLP can hit max_iter on every fit. Handout section 7: accept it and
    # report the score as is. We say so once below instead of 50+ times.
    warnings.simplefilter("ignore", ConvergenceWarning)

    w = load_cases()
    X, y, dropped = build_features(w)
    print(f"cases: {len(w)} loaded, {len(X)} used; features: {list(X.columns)}")
    print(f"dropped (no information in this file): {dropped}")
    print(f"base rate of unsolved: {y.mean():.3f}")

    X_tr, X_te, y_tr, y_te = split(X, y)
    models = make_models()
    table = score_table(models, X_tr, X_te, y_tr, y_te)
    print(f"\n=== Main result (seed {SEED}, {len(X_tr)} train / {len(X_te)} test) ===")
    print(table.round(3).to_string(index=False))
    print(f"baseline (always predict majority): {baseline(y_te):.3f}")
    mlp = models["mlp"].named_steps["mlpclassifier"]
    if mlp.n_iter_ >= mlp.max_iter:
        print(f"note: the MLP stopped at max_iter={mlp.max_iter} without converging")

    print("\n=== Logistic coefficients (standardized) ===")
    print(logistic_coefs(models["logistic"], X.columns).round(3).to_string())
    imp = tree_importances(models["tree"], X.columns)
    print("\n=== Tree importances ===")
    print(imp.round(3).to_string())
    IMPORTANCES_OUT.parent.mkdir(exist_ok=True)
    imp.round(6).to_csv(IMPORTANCES_OUT)
    print(f"saved: {IMPORTANCES_OUT.as_posix()}")

    print("\n=== Check 1: same-day, same-place victims kept together ===")
    grouped = grouped_split(w, X, y)
    print(score_table(make_models(), *grouped).round(3).to_string(index=False))
    print(f"baseline: {baseline(grouped[3]):.3f}")

    print(f"\n=== Check 2: points vs baseline over {N_REPEATS} other splits ===")
    reps = repeat_splits(X, y)
    print(pd.DataFrame({
        "mean": reps.mean(), "min": reps.min(), "max": reps.max(),
        "splits_above_baseline": (reps > 0).sum(),
    }).round(1).to_string())


if __name__ == "__main__":
    main()
