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

    path = Path(__file__).with_name("sklearn_results.json")
    path.write_text(json.dumps(out, indent=1) + "\n")
    print(f"wrote {path.name} with scikit-learn {sklearn.__version__}")


if __name__ == "__main__":
    main()
