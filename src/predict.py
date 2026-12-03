"""Week 13: Operation The Model. Run: python -m src.predict"""
# src/predict.py - Week 13: The Models (scikit-learn)
#
# Target: "unsolved" from data/wapo_dallas.csv (week 9), Option A per the
# supplement - disposition is explicit, 1,567 cases, 2007-2017.
from pathlib import Path

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

WAPO_FILE = Path("data/wapo_dallas.csv")
IMPORTANCES_OUT = Path("reports/feature_importances.csv")
NOTES_OUT = Path("reports/model_notes.md")


def build_features() -> tuple[pd.DataFrame, pd.Series]:
    w = pd.read_csv(WAPO_FILE)
    w["date"] = pd.to_datetime(w.reported_date, format="%Y%m%d")
    w["year"] = w.date.dt.year
    w["month"] = w.date.dt.month
    w["age"] = pd.to_numeric(w.victim_age, errors="coerce")        # "Unknown" -> NaN
    w["unsolved"] = (w.disposition != "Closed by arrest").astype(int)

    # Every victim_age in this file is "Unknown" (0/1567 parse), so dropna on
    # age would empty the table. Drop age as a feature instead; note the loss.
    cases = w.dropna(subset=["lat", "lon"])
    X = pd.get_dummies(cases[["year", "month", "lat", "lon", "victim_sex", "victim_race"]],
                       columns=["victim_sex", "victim_race"], drop_first=True)
    y = cases["unsolved"]
    return X, y


def main() -> None:
    X, y = build_features()
    print(X.shape, y.mean())

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42)

    models = {
        "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
        "tree":     DecisionTreeClassifier(max_depth=4, random_state=42),
        "mlp":      make_pipeline(StandardScaler(),
                                  MLPClassifier(hidden_layer_sizes=(32, 16), max_iter=500, random_state=42)),
    }
    results = []
    for name, m in models.items():
        m.fit(X_tr, y_tr)
        results.append({"model": name, "train": m.score(X_tr, y_tr), "test": m.score(X_te, y_te)})
    scores = pd.DataFrame(results).round(3)
    print(scores)
    baseline = round(max(y_te.mean(), 1 - y_te.mean()), 3)
    print("baseline (always predict majority):", baseline)

    tree = models["tree"]
    imp = pd.Series(tree.feature_importances_, index=X.columns).sort_values(ascending=False)
    print(imp.head(10))

    IMPORTANCES_OUT.parent.mkdir(exist_ok=True)
    imp.to_csv(IMPORTANCES_OUT)
    print(f"saved: {IMPORTANCES_OUT}")

    top = imp.index[0]
    test_score = scores.loc[scores.model == "tree", "test"].iloc[0]
    NOTES_OUT.write_text(
        f"# Model notes\n\n"
        f"- `{top}` is associated with a higher probability of a case remaining "
        f"unsolved in the 2007-2017 Dallas data (test accuracy {test_score} vs "
        f"baseline {baseline}); this may reflect case-mix drift rather than a "
        "causal effect.\n"
        "- The literature says weapon and victim-offender relationship dominate "
        "nationally; WaPo's Dallas file carries neither field, so the model "
        "cannot find what it was not given.\n"
        "- `victim_age` is \"Unknown\" for every row in this file and was "
        "dropped as a feature rather than used to drop rows, which would "
        "have emptied the table.\n\n"
        "The two strongest attacks received in cross-examination were: "
        "____ and ____. Our responses: ____.\n",
        encoding="utf-8")
    print(f"saved: {NOTES_OUT}")


if __name__ == "__main__":
    main()
