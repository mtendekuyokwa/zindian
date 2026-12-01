"""Work out the scikit-learn results quoted by the Evaluating Models section.

This is the one script that needs scikit-learn. It writes
scripts/sklearn_results.json, which the notebook builder reads, so that
`npm run notebooks` keeps working without scikit-learn installed.

Run it with the library versions Colab ships (see CONTRIBUTING.md):

    python scripts/sklearn_results.py

The notebook tests then re-run scikit-learn and check that its answers
still match this file.
"""

import io
import json
import random
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    confusion_matrix,
    f1_score,
    log_loss,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, cross_val_predict, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import nb_first_models as fm
from nb_evaluating import KS, PUBLIC_SEED, THRESHOLDS, add_sprayed, features
import nb_trees as nt

warnings.simplefilter("ignore", DeprecationWarning)  # raised inside scikit-learn/SciPy


def main():
    train = pd.read_csv(io.StringIO(fm.train_csv()))
    test = pd.read_csv(io.StringIO(fm.test_csv()))
    answers = np.array([r["disease"] for r in fm.disease_test()])
    X, y = features(train), train["disease"]
    Xtr, Xva, ytr, yva = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)

    def knn(k):
        return make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k))

    def logreg():
        return make_pipeline(StandardScaler(), LogisticRegression())

    out = {"sklearn": sklearn.__version__}

    # Lesson 1: train vs validation accuracy across k
    curve = []
    for k in KS:
        m = knn(k).fit(Xtr, ytr)
        curve.append([k, round(m.score(Xtr, ytr), 6), round(m.score(Xva, yva), 6)])
    out["k_curve"] = curve
    out["baseline_val"] = round(1 - yva.mean(), 6)
    out["logreg_val"] = round(logreg().fit(Xtr, ytr).score(Xva, yva), 6)

    # Lesson 2: cross-validation
    folds = cross_val_score(logreg(), X, y, cv=5)
    out["logreg_folds"] = [round(v, 6) for v in folds]
    cv_k = []
    for k in KS[:10]:
        s = cross_val_score(knn(k), X, y, cv=5)
        cv_k.append([k, round(s.mean(), 6), round(s.std(), 6)])
    out["knn_cv"] = cv_k
    Xs = add_sprayed(train)
    out["leak_cv"] = round(cross_val_score(logreg(), Xs, y, cv=5).mean(), 6)
    grid = GridSearchCV(knn(5), {"kneighborsclassifier__n_neighbors": KS[:10]}, cv=5).fit(X, y)
    out["grid_best_k"] = grid.best_params_["kneighborsclassifier__n_neighbors"]
    out["grid_best_score"] = round(grid.best_score_, 6)

    # Lesson 3: metrics on the validation split
    lr = logreg().fit(Xtr, ytr)
    p = lr.predict_proba(Xva)[:, 1]
    pred = lr.predict(Xva)
    out["val_probs"] = [round(v, 6) for v in p]
    out["val_labels"] = [int(v) for v in yva]
    out["cm"] = confusion_matrix(yva, pred).tolist()
    out["precision"] = round(precision_score(yva, pred), 6)
    out["recall"] = round(recall_score(yva, pred), 6)
    out["f1"] = round(f1_score(yva, pred), 6)
    out["auc"] = round(roc_auc_score(yva, p), 6)
    out["log_loss"] = round(log_loss(yva, p), 6)
    out["sweep"] = [
        [t, confusion_matrix(yva, (p >= t).astype(int)).tolist(), round(f1_score(yva, (p >= t).astype(int)), 6)]
        for t in THRESHOLDS
    ]

    # Project: cross-validated thresholds against public and private leaderboards
    rng = random.Random(PUBLIC_SEED)
    idx = list(range(len(test)))
    rng.shuffle(idx)
    public = np.zeros(len(test), bool)
    public[idx[: len(test) * 3 // 10]] = True
    probs_cv = cross_val_predict(logreg(), X, y, cv=5, method="predict_proba")[:, 1]
    full = logreg().fit(X, y)
    pt = full.predict_proba(features(test))[:, 1]
    rows = []
    for t in THRESHOLDS:
        q = (pt >= t).astype(int)
        rows.append([
            t,
            round(f1_score(y, (probs_cv >= t).astype(int)), 6),
            round(f1_score(answers[public], q[public]), 6),
            round(f1_score(answers[~public], q[~public]), 6),
        ])
    out["project_thresholds"] = rows

    out["trees"] = trees_results()

    path = Path(__file__).with_name("sklearn_results.json")
    path.write_text(json.dumps(out, indent=1) + "\n")
    print(f"wrote {path.name} with scikit-learn {sklearn.__version__}")


def trees_results() -> dict:
    """Trees and Ensembles, on the made-up maize trials."""
    import lightgbm as lgb
    from sklearn.ensemble import GradientBoostingRegressor, HistGradientBoostingRegressor, RandomForestRegressor
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import root_mean_squared_error as rmse
    from sklearn.tree import DecisionTreeRegressor

    trials = pd.read_csv(io.StringIO(nt.train_csv()))
    X, y = nt.features(trials), trials["yield_kg_ha"]
    Xtr, Xva, ytr, yva = train_test_split(X, y, test_size=0.25, random_state=0)
    cols = list(X.columns)
    r = {}
    r["linear_val_rmse"] = rmse(yva, LinearRegression().fit(Xtr, ytr).predict(Xva))

    r["depth_train"], r["depth_val"] = [], []
    for d in nt.DEPTHS:
        t = DecisionTreeRegressor(max_depth=d, random_state=0).fit(Xtr, ytr)
        r["depth_train"].append(rmse(ytr, t.predict(Xtr)))
        r["depth_val"].append(rmse(yva, t.predict(Xva)))
    imp = pd.Series(DecisionTreeRegressor(max_depth=6, random_state=0).fit(Xtr, ytr).feature_importances_, index=cols)
    r["tree_top_feature"] = imp.sort_values(ascending=False).index[0]

    t3 = DecisionTreeRegressor(max_depth=3, random_state=0).fit(Xtr, ytr).tree_

    def node(i):
        n = {"samples": int(t3.n_node_samples[i]), "value": round(float(t3.value[i][0][0]))}
        if t3.children_left[i] != -1:
            n["feature"] = cols[t3.feature[i]]
            n["threshold"] = round(float(t3.threshold[i]), 1)
            n["left"] = node(t3.children_left[i])
            n["right"] = node(t3.children_right[i])
        return n

    r["tree3"] = node(0)

    r["full_tree_val"] = rmse(yva, DecisionTreeRegressor(random_state=0).fit(Xtr, ytr).predict(Xva))
    forest = RandomForestRegressor(n_estimators=200, random_state=0, n_jobs=-1).fit(Xtr, ytr)
    r["forest_val"] = rmse(yva, forest.predict(Xva))
    r["forest_counts"] = [
        rmse(yva, RandomForestRegressor(n_estimators=n, random_state=0, n_jobs=-1).fit(Xtr, ytr).predict(Xva)) for n in nt.TREE_COUNTS
    ]
    r["oob_r2"] = RandomForestRegressor(n_estimators=200, random_state=0, n_jobs=-1, oob_score=True).fit(X, y).oob_score_
    r["forest_top_feature"] = pd.Series(forest.feature_importances_, index=cols).sort_values(ascending=False).index[0]
    small = RandomForestRegressor(n_estimators=25, random_state=0, n_jobs=-1).fit(Xtr, ytr)
    raw = trials.loc[Xva.index]
    examples = []
    for i in range(5):
        row = Xva.iloc[[i]].to_numpy()
        src = raw.iloc[i]
        examples.append({
            "id": src["trial_id"],
            "rain": int(src["rain_mm"]),
            "week": int(src["planting_week"]),
            "fert": int(src["fertiliser_kg_ha"]),
            "soil": src["soil"],
            "variety": src["variety"],
            "prev": src["previous_crop"],
            "actual": int(src["yield_kg_ha"]),
            "trees": [round(float(e.predict(row)[0])) for e in small.estimators_],
        })
    r["forest_examples"] = examples

    t1 = DecisionTreeRegressor(max_depth=2, random_state=0).fit(Xtr, ytr)
    t2 = DecisionTreeRegressor(max_depth=2, random_state=0).fit(Xtr, ytr - t1.predict(Xtr))
    r["hand_boost"] = [rmse(yva, t1.predict(Xva)), rmse(yva, t1.predict(Xva) + t2.predict(Xva))]
    gbr = GradientBoostingRegressor(n_estimators=300, max_depth=3, learning_rate=0.1, random_state=0).fit(Xtr, ytr)
    r["gbr_val_300"] = rmse(yva, gbr.predict(Xva))
    neg = "neg_root_mean_squared_error"
    r["hgb_cv"] = -cross_val_score(HistGradientBoostingRegressor(random_state=0), X, y, cv=5, scoring=neg).mean()
    r["lgbm_cv"] = -cross_val_score(lgb.LGBMRegressor(verbose=-1, random_state=0), X, y, cv=5, scoring=neg).mean()
    r["linear_cv"] = -cross_val_score(LinearRegression(), X, y, cv=5, scoring=neg).mean()
    r["forest_cv"] = -cross_val_score(RandomForestRegressor(n_estimators=200, random_state=0, n_jobs=-1), X, y, cv=5, scoring=neg).mean()
    r["tree8_cv"] = -cross_val_score(DecisionTreeRegressor(max_depth=8, random_state=0), X, y, cv=5, scoring=neg).mean()

    # Boosting on rainfall alone, for the diagram.
    grid = list(range(350, 1501, 10))
    rain_tr, rain_va = Xtr[["rain_mm"]], Xva[["rain_mm"]]
    g1 = GradientBoostingRegressor(n_estimators=300, max_depth=2, learning_rate=0.1, random_state=0).fit(rain_tr, ytr)
    gridX = pd.DataFrame({"rain_mm": grid})
    staged_grid = list(g1.staged_predict(gridX))
    staged_val = list(g1.staged_predict(rain_va))
    r["boost_grid"] = grid
    pts = trials.loc[Xtr.index[:300]]
    r["boost_points"] = [[int(a), int(b)] for a, b in zip(pts["rain_mm"], pts["yield_kg_ha"])]
    r["boost_stages"] = [
        {"stage": s, "pred": [round(float(v)) for v in staged_grid[s - 1]], "rmse": round(rmse(yva, staged_val[s - 1]), 1)}
        for s in nt.BOOST_STAGES
    ]

    # Project: the leaderboard scores of a few submissions.
    test = pd.read_csv(io.StringIO(nt.test_csv()))
    truth = np.array([t["yield_kg_ha"] for t in nt.trials_test()])
    Xt = nt.features(test)[cols]
    r["project_linear"] = rmse(truth, LinearRegression().fit(X, y).predict(Xt))
    r["project_lgbm"] = rmse(truth, lgb.LGBMRegressor(verbose=-1, random_state=0).fit(X, y).predict(Xt))
    r["project_mean"] = rmse(truth, np.full(len(truth), y.mean()))
    return {k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()}


if __name__ == "__main__":
    main()
