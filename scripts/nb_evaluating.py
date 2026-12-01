"""Notebooks for Machine Learning > Classic ML > Evaluating Models.

All four use the made-up grey leaf spot survey from Your First Models.
The scikit-learn results they quote come from scripts/sklearn_results.json,
written by scripts/sklearn_results.py (scikit-learn 1.6.1, Colab's version).
This module only reads that file, so building the notebooks doesn't need
scikit-learn. It also writes app/components/viz/evalData.ts for the
lesson diagrams.
"""

import json
import random
from pathlib import Path

from nbkit import HEADER, ROOT, code, md, write
from nb_first_models import DISEASE_NOTE, disease_test, sample_submission_csv, test_csv, train_csv
from nb_pandas import _save_cell

KS = [1, 3, 5, 9, 15, 25, 41, 65, 101, 151, 251, 401, 601, 899]
THRESHOLDS = [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7]
PUBLIC_SEED = 77
RESULTS = Path(__file__).with_name("sklearn_results.json")


def features(df):
    """The five model features. Imported by sklearn_results.py, so pandas only."""
    import pandas as pd

    return pd.DataFrame({
        "humidity": df["humidity"],
        "rain_days": df["rain_days"],
        "temperature": df["temperature"],
        "maize_last": (df["maize_last_season"] == "yes").astype(int),
        "hybrid": (df["variety"] == "hybrid").astype(int),
    })


def sprayed_column(diseases: list[int]) -> list[int]:
    """A leaky column: whether the field was sprayed with fungicide AFTER the
    inspection, which mostly happens because disease was found. Made up."""
    rng = random.Random(31)
    return [int(rng.random() < (0.9 if d else 0.05)) for d in diseases]


def add_sprayed(df):
    X = features(df)
    X["sprayed"] = sprayed_column(df["disease"].tolist())
    return X


def results() -> dict:
    return json.loads(RESULTS.read_text())


FEATURES_CODE = '''

def make_features(df):
    """The five features from the last section, as numbers."""
    return pd.DataFrame({
        "humidity": df["humidity"],
        "rain_days": df["rain_days"],
        "temperature": df["temperature"],
        "maize_last": (df["maize_last_season"] == "yes").astype(int),
        "hybrid": (df["variety"] == "hybrid").astype(int),
    })


X = make_features(fields)
y = fields["disease"]
X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)
print(X_train.shape, X_val.shape)'''


def _setup() -> str:
    return _save_cell({"grey-leaf-spot-train.csv": train_csv()}, "It saves the practice file and prepares the features.") + (
        "\nimport numpy as np\nimport matplotlib.pyplot as plt\n"
        "from sklearn.model_selection import train_test_split\n"
        "from sklearn.pipeline import make_pipeline\n"
        "from sklearn.preprocessing import StandardScaler\n"
        "from sklearn.neighbors import KNeighborsClassifier\n"
        "from sklearn.linear_model import LogisticRegression\n\n"
        'fields = pd.read_csv("grey-leaf-spot-train.csv")' + FEATURES_CODE
    )


def _acc(r, k):
    return next(row for row in r["k_curve"] if row[0] == k)


def overfitting_nb():
    r = results()
    k1 = _acc(r, 1)
    k601 = _acc(r, 601)
    best_val = max(row[2] for row in r["k_curve"])
    best_ks = [row[0] for row in r["k_curve"] if row[2] == best_val]
    write(
        "overfitting-and-validation.ipynb",
        [
            md(HEADER.format(title="Practice: Overfitting and validation")),
            md(DISEASE_NOTE),
            code(_setup()),
            md("""\
## Exercise 1: a model that memorises

k-nearest neighbours predicts each field from the `k` most similar fields
in the training data. With `k = 1`, it copies the single closest one.
Make `make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=1))`,
fit it on the training set, and store its accuracy on the **training** set
in `train_acc` and on the **validation** set in `val_acc`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(train_acc, 3) == {round(k1[1], 3)}\nassert round(val_acc, 3) == {round(k1[2], 3)}\nprint("Correct!", train_acc, val_acc)'),
            md(f"""\
## Exercise 2: the whole curve

For every `k` in `ks`, fit the same pipeline and record the training and
validation accuracy in two lists, `train_scores` and `val_scores`. Plot
both against `k`, with `ax.set_xscale("log")`."""),
            code(f"ks = {KS!r}\n# Your code here\n"),
            code(f'# Check\nassert len(train_scores) == len(val_scores) == {len(KS)}\nassert np.allclose(val_scores, {[row[2] for row in r["k_curve"]]!r}, atol=0.001)\nprint("Correct!")'),
            md("""\
## Exercise 3: the best k

Store the `k` with the highest **validation** accuracy in `best_k`. (If two
are tied, either is fine.) Where is it on your plot: at the left, the
right, or in between?"""),
            code("# Your code here\n"),
            code(f'# Check\nassert best_k in {best_ks!r}\nprint("Correct!", best_k)'),
            md("""\
## Exercise 4: too simple

With `k = 601`, more than half the training fields vote on every
prediction. Store the validation accuracy in `acc_601`, and the share of
**healthy** fields in the validation set in `baseline`. Compare them. What
is the model doing?"""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(acc_601, 3) == {round(k601[2], 3)}\nassert round(baseline, 3) == {round(r["baseline_val"], 3)}\nprint("Correct!")'),
            md("""\
## Exercise 5: a different kind of model

Fit `make_pipeline(StandardScaler(), LogisticRegression())` on the
training set and store its validation accuracy in `logreg_acc`. How does
it compare with your best k?"""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(logreg_acc, 3) == {round(r["logreg_val"], 3)}\nprint("Correct!", logreg_acc)'),
        ],
    )


def cross_validation_nb():
    r = results()
    best = max(r["knn_cv"], key=lambda row: row[1])
    write(
        "cross-validation.ipynb",
        [
            md(HEADER.format(title="Practice: Cross-validation")),
            md(DISEASE_NOTE),
            code(_setup() + "\nfrom sklearn.model_selection import cross_val_score, GridSearchCV, StratifiedKFold"),
            md("""\
## Exercise 1: five folds

Use `cross_val_score` with `cv=5` to score
`make_pipeline(StandardScaler(), LogisticRegression())` on **all** of `X`
and `y`. Store the five scores in `scores`, and print their mean and
standard deviation. How far apart are the best and worst folds?"""),
            code("# Your code here\n"),
            code(f'# Check\nassert np.allclose(scores, {r["logreg_folds"]!r}, atol=0.001)\nprint("Correct!", scores.round(3), scores.mean().round(3), scores.std().round(3))'),
            md(f"""\
## Exercise 2: choosing k fairly

For each `k` in `ks`, store the mean 5-fold cross-validation accuracy of
the k-nearest neighbours pipeline in a dictionary `cv_means`. Store the
best `k` in `best_k`."""),
            code(f"ks = {KS[:10]!r}\n# Your code here\n"),
            code(f'# Check\nassert best_k == {best[0]}\nassert round(cv_means[{best[0]}], 3) == {round(best[1], 3)}\nprint("Correct!", best_k, round(cv_means[best_k], 3))'),
            md("""\
## Exercise 3: the same, with GridSearchCV

`GridSearchCV` does the loop for you. Run it with the parameter name
`"kneighborsclassifier__n_neighbors"` and the same `ks`, store it in
`grid`, and print `grid.best_params_` and `grid.best_score_`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert grid.best_params_["kneighborsclassifier__n_neighbors"] == {r["grid_best_k"]}\nassert round(grid.best_score_, 3) == {round(r["grid_best_score"], 3)}\nprint("Correct!")'),
            md("""\
## Exercise 4: a leak

Run this cell. It adds a column, `sprayed`: whether the field was sprayed
with fungicide **after** the inspection. Then cross-validate logistic
regression with it, and store the mean accuracy in `leak_score`. Why is it
so high, and why would this model be useless in practice?"""),
            code(f"sprayed = {sprayed_column([r_['disease'] for r_ in __import__('nb_first_models').disease_train()])!r}\nX_leaky = X.copy()\nX_leaky[\"sprayed\"] = sprayed\nprint(pd.crosstab(X_leaky[\"sprayed\"], y))"),
            code("# Your code here\n"),
            code(f'# Check\nassert round(leak_score, 3) == {round(r["leak_cv"], 3)}\nprint("Correct!", leak_score)'),
            md("""\
## Exercise 5: shuffled folds

`cv=5` uses the rows in order. Score the logistic regression pipeline again
with `cv=StratifiedKFold(5, shuffle=True, random_state=1)`. Do the mean and
the spread change much? Try a few different `random_state`s."""),
            code("# Your code here\n"),
            code('# Check\nassert len(shuffled) == 5 and abs(shuffled.mean() - scores.mean()) < 0.02\nprint("Correct!", shuffled.mean().round(3))'),
        ],
    )


def metrics_nb():
    r = results()
    best_t = max(r["sweep"], key=lambda row: row[2])
    write(
        "classification-metrics.ipynb",
        [
            md(HEADER.format(title="Practice: Classification metrics")),
            md(DISEASE_NOTE),
            code(_setup() + "\nfrom sklearn.metrics import confusion_matrix, precision_score, recall_score, f1_score, roc_auc_score, log_loss\n\nmodel = make_pipeline(StandardScaler(), LogisticRegression()).fit(X_train, y_train)\nprobs = model.predict_proba(X_val)[:, 1]\npred = model.predict(X_val)"),
            md("""\
## Exercise 1: the confusion matrix

Store `confusion_matrix(y_val, pred)` in `cm`. Which number is the true
negatives, false positives, false negatives and true positives? Store them
in `tn`, `fp`, `fn` and `tp`. (`cm.ravel()` gives them in that order.)"""),
            code("# Your code here\n"),
            code(f'# Check\nassert cm.tolist() == {r["cm"]!r}\nassert (tn, fp, fn, tp) == {tuple(v for row in r["cm"] for v in row)!r}\nprint("Correct!")'),
            md("""\
## Exercise 2: precision, recall and F1 by hand

From `tp`, `fp` and `fn`, work out `precision`, `recall` and `f1` yourself,
then check them against scikit-learn's functions."""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(precision, 3) == {round(r["precision"], 3)}\nassert round(recall, 3) == {round(r["recall"], 3)}\nassert round(f1, 3) == {round(r["f1"], 3)}\nassert np.isclose(f1, f1_score(y_val, pred))\nprint("Correct!")'),
            md(f"""\
## Exercise 3: moving the threshold

For each threshold in `thresholds`, turn `probs` into predictions and
record precision, recall and F1. Put them in a DataFrame `sweep`, with one
row per threshold, and store the threshold with the highest F1 in
`best_threshold`."""),
            code(f"thresholds = {THRESHOLDS!r}\n# Your code here\n"),
            code(f'# Check\nassert len(sweep) == {len(THRESHOLDS)}\nassert best_threshold == {best_t[0]}\nprint("Correct!", best_threshold)\nsweep'),
            md("""\
## Exercise 4: scores that use the probabilities

Store `roc_auc_score(y_val, probs)` in `auc` and `log_loss(y_val, probs)`
in `ll`. Neither needs a threshold."""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(auc, 3) == {round(r["auc"], 3)}\nassert round(ll, 3) == {round(r["log_loss"], 3)}\nprint("Correct!")'),
            md("""\
## Exercise 5: overconfidence

Imagine the same predictions, but stated with total confidence: 0.999 for
every field the model calls diseased, and 0.001 for the rest. Store the log
loss of those in `ll_confident`. Is it better or worse than `ll`? Why?"""),
            code("# Your code here\n"),
            code(f'# Check\nassert ll_confident > ll\nprint("Correct!", round(ll, 3), "->", round(ll_confident, 3))'),
        ],
    )


def project_nb():
    test = disease_test()
    labels = "".join(str(t["disease"]) for t in test)
    rng = random.Random(PUBLIC_SEED)
    idx = list(range(len(test)))
    rng.shuffle(idx)
    public = set(idx[: len(test) * 3 // 10])
    mask = "".join("1" if i in public else "0" for i in range(len(test)))
    setup = _save_cell(
        {"Train.csv": train_csv(), "Test.csv": test_csv(), "SampleSubmission.csv": sample_submission_csv()},
        "It saves the competition files and defines the leaderboard.",
    ) + (
        "\nimport numpy as np\n"
        "from sklearn.metrics import f1_score\n\n"
        "# The test answers and which rows are public. Only the leaderboard knows these.\n"
        f'_ANSWERS = "{labels}"\n'
        f'_PUBLIC = "{mask}"\n\n\n'
        "def _check(path):\n"
        "    sub = pd.read_csv(path)\n"
        '    test = pd.read_csv("Test.csv")\n'
        '    assert list(sub.columns) == ["field_id", "disease"], "columns must be field_id, disease"\n'
        '    assert sub["field_id"].tolist() == test["field_id"].tolist(), "field_id must match Test.csv, in order"\n'
        '    assert set(sub["disease"].unique()) <= {0, 1}, "disease must be 0 or 1"\n'
        '    return sub["disease"].to_numpy(), np.array([int(c) for c in _ANSWERS]), np.array([c == "1" for c in _PUBLIC])\n\n\n'
        "def public_score(path):\n"
        '    """The public leaderboard: F1 on 30% of the test rows. You can call it as often as you like."""\n'
        "    pred, answers, public = _check(path)\n"
        "    return round(f1_score(answers[public], pred[public]), 4)\n\n\n"
        "def private_score(path):\n"
        '    """The private leaderboard: F1 on the other 70%. Only call it at the very end!"""\n'
        "    pred, answers, public = _check(path)\n"
        "    return round(f1_score(answers[~public], pred[~public]), 4)"
    )
    write(
        "public-and-private-leaderboards.ipynb",
        [
            md(HEADER.format(title="Project: Public and private leaderboards")),
            md(DISEASE_NOTE + """

## The competition

The same files as in Your First Models, with two differences, both just
like a real Zindi competition:

- The metric is **F1** for the diseased class, not accuracy.
- There are two leaderboards. `public_score` scores your submission on 30%
  of the test rows, and you can call it as often as you like.
  `private_score` scores it on the other 70%, and decides the final
  ranking. In a real competition you only see it after the end, so in this
  notebook, call it **only in requirement 6**."""),
            code(setup),
            md("""\
## Requirement 1: features and a baseline

Load the files and prepare the features with a function, as last time. Then
score a baseline that predicts **disease for every field** on the public
leaderboard. (Why is that a better F1 baseline than predicting no disease
for every field?)"""),
            code("# Your code here\n"),
            md("""\
## Requirement 2: cross-validated probabilities

Use `cross_val_predict(..., cv=5, method="predict_proba")` to get an
out-of-fold probability of disease for every **training** field, from
`make_pipeline(StandardScaler(), LogisticRegression())`. These are honest:
each comes from a model that never saw that field."""),
            code("# Your code here\n"),
            md("""\
## Requirement 3: choose a threshold by cross-validation

For thresholds from 0.2 to 0.7 in steps of 0.05, work out the F1 of the
out-of-fold probabilities. Plot F1 against the threshold, and choose your
threshold from this plot."""),
            code("# Your code here\n"),
            md("""\
## Requirement 4: compare two kinds of model

Do requirements 2 and 3 for k-nearest neighbours too, for a few values of
`k`. Which model and settings does cross-validation prefer?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 5: the public leaderboard

Fit your chosen model on all of `Train.csv` and make submissions with
**several** thresholds, from 0.2 to 0.7. Score each on the **public**
leaderboard only. Which threshold would you pick if you trusted the public
leaderboard? Is it the same as the one cross-validation chose?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 6: the end of the competition

Now, and only now, score the same submissions on the **private**
leaderboard. Which did better there: the threshold the public leaderboard
liked, or the one cross-validation chose? Explain why in a text cell, and
say what you'd do differently in a real competition.

Write here."""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def write_eval_ts() -> None:
    r = results()
    text = (
        "// GENERATED by scripts/nb_evaluating.py from scripts/sklearn_results.json.\n"
        "// Do not edit by hand. Results from the made-up grey leaf spot survey,\n"
        f"// computed with scikit-learn {r['sklearn']}.\n\n"
        "// [k, training accuracy, validation accuracy]\n"
        f"export const kCurve: [number, number, number][] = {json.dumps(r['k_curve'])};\n"
        f"export const baselineVal = {r['baseline_val']};\n"
        f"export const logregFolds: number[] = {json.dumps(r['logreg_folds'])};\n"
        "// Logistic regression's probability of disease for the 300 validation fields, and the truth.\n"
        f"export const valProbs: number[] = {json.dumps(r['val_probs'])};\n"
        f"export const valLabels: number[] = {json.dumps(r['val_labels'])};\n"
        "// [threshold, cross-validated F1, public F1, private F1]\n"
        f"export const projectThresholds: [number, number, number, number][] = {json.dumps(r['project_thresholds'])};\n"
    )
    out = ROOT / "app" / "components" / "viz" / "evalData.ts"
    out.write_text(text)
    print(f"wrote {out.relative_to(ROOT)}")


def build():
    if not RESULTS.exists():
        raise SystemExit("scripts/sklearn_results.json is missing: run scripts/sklearn_results.py first")
    overfitting_nb()
    cross_validation_nb()
    metrics_nb()
    project_nb()
    write_eval_ts()
