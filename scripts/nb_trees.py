"""Notebooks and practice data for Machine Learning > Classic ML > Trees and Ensembles.

A new made-up dataset of maize variety trials, generated with the kind of
non-linear effects real yields have and straight-line models can't capture:
rain helps up to a point and then hurts, fertiliser pays off only when
there's enough moisture, hybrid seed needs fertiliser, clay waterlogs in
very wet seasons, and late planting costs yield. The shapes are plausible;
every number is invented.

scikit-learn and LightGBM results come from scripts/sklearn_results.py
(scripts/sklearn_results.json); this module only reads them.
"""

import csv
import io
import json
import math
import random

from nbkit import HEADER, ROOT, code, md, write, write_data
from nb_evaluating import RESULTS
from nb_pandas import _save_cell

TRIAL_COLUMNS = ["trial_id", "rain_mm", "planting_week", "fertiliser_kg_ha", "soil", "variety", "previous_crop", "yield_kg_ha"]
TRAIN_N, TEST_N = 2000, 1000
DEPTHS = list(range(1, 16))
TREE_COUNTS = [1, 2, 5, 10, 25, 50, 100, 200, 400]
BOOST_STAGES = [1, 2, 3, 5, 10, 20, 50, 100, 300]


def _trial_rows(n: int, seed: int, start: int) -> list[dict]:
    rng = random.Random(seed)
    rows = []
    for i in range(n):
        rain = rng.randint(350, 1500)  # season rainfall, mm
        week = rng.randint(-2, 8)  # planting week, relative to the first good rains
        fert = rng.choice([0, 0, 25, 50, 50, 75, 100, 100, 150])  # kg of nitrogen per hectare
        soil = rng.choice(["sandy", "loam", "loam", "clay"])
        hybrid = rng.random() < 0.5
        prev = rng.choice(["maize", "maize", "legume", "fallow"])
        y = 500 + 3000 * math.exp(-(((rain - 1000) / 380) ** 2))  # too little and too much rain both hurt
        y -= 160 * max(0, week - 2)  # planting late
        y += (1800 if rain > 650 else 350) * (1 - math.exp(-fert / 60))  # fertiliser needs moisture
        y += {"sandy": -300, "loam": 0, "clay": 150}[soil]
        if soil == "clay" and rain > 1250:
            y -= 900  # waterlogging
        if hybrid:
            y += 450 if fert >= 50 else 50  # hybrids need feeding
        y += {"maize": 0, "legume": 350, "fallow": 150}[prev]
        y += rng.gauss(0, 280)
        rows.append({
            "trial_id": f"T{start + i:04d}",
            "rain_mm": rain,
            "planting_week": week,
            "fertiliser_kg_ha": fert,
            "soil": soil,
            "variety": "hybrid" if hybrid else "local",
            "previous_crop": prev,
            "yield_kg_ha": round(max(100, y)),
        })
    return rows


def trials_train() -> list[dict]:
    return _trial_rows(TRAIN_N, 808, 1)


def trials_test() -> list[dict]:
    return _trial_rows(TEST_N, 809, TRAIN_N + 1)


def _csv(rows, columns) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=columns, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def train_csv() -> str:
    return _csv(trials_train(), TRIAL_COLUMNS)


def test_csv() -> str:
    return _csv(trials_test(), TRIAL_COLUMNS[:-1])


def sample_submission_csv() -> str:
    return _csv([{"trial_id": r["trial_id"], "yield_kg_ha": 0} for r in trials_test()], ["trial_id", "yield_kg_ha"])


def features(df):
    """One-hot features for the models. Imported by sklearn_results.py."""
    import pandas as pd

    return pd.get_dummies(df.drop(columns=["trial_id", "yield_kg_ha"], errors="ignore"), dtype=int)


def results() -> dict:
    return json.loads(RESULTS.read_text())["trees"]


# ---------------------------------------------------------------- notebooks

TRIALS_NOTE = """\
The practice data is a set of **maize variety trials**: plots where
researchers recorded the growing conditions and the harvest. **It is made
up for practice.** It was generated with effects that real maize does show,
like too much rain hurting as well as too little, but every number is
invented.

| Column | Meaning |
| --- | --- |
| `trial_id` | Which trial plot |
| `rain_mm` | Rainfall over the season, in mm |
| `planting_week` | Week of planting, counted from the first good rains (negative is before them) |
| `fertiliser_kg_ha` | Nitrogen fertiliser applied, in kg per hectare |
| `soil` | `sandy`, `loam` or `clay` |
| `variety` | `hybrid` or `local` seed |
| `previous_crop` | What grew in the plot last season: `maize`, `legume` or `fallow` |
| `yield_kg_ha` | Maize harvested, in kg per hectare: the target |"""

SPLIT_CODE = '''

def make_features(df):
    """Number columns as they are, text columns one-hot encoded."""
    return pd.get_dummies(df.drop(columns=["trial_id", "yield_kg_ha"], errors="ignore"), dtype=int)


X = make_features(trials)
y = trials["yield_kg_ha"]
X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.25, random_state=0)
print(X.shape, list(X.columns))'''


def _setup(extra_imports: str = "") -> str:
    return _save_cell({"maize-trials.csv": train_csv()}, "It saves the practice file and prepares the features.") + (
        "\nimport numpy as np\nimport matplotlib.pyplot as plt\n"
        "from sklearn.model_selection import train_test_split, cross_val_score\n"
        "from sklearn.metrics import root_mean_squared_error\n"
        + extra_imports
        + '\ntrials = pd.read_csv("maize-trials.csv")'
        + SPLIT_CODE
    )


def trees_nb():
    r = results()
    write(
        "decision-trees.ipynb",
        [
            md(HEADER.format(title="Practice: Decision trees")),
            md(TRIALS_NOTE),
            code(_setup("from sklearn.linear_model import LinearRegression\nfrom sklearn.tree import DecisionTreeRegressor, export_text, plot_tree\n")),
            md("""\
## Exercise 1: a straight line first

Fit a `LinearRegression` on the training set and store its validation RMSE
in `linear_rmse`. Keep this number: it's what the trees have to beat."""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(linear_rmse, 1) == {round(r["linear_val_rmse"], 1)}\nprint("Correct!", round(linear_rmse, 1))'),
            md("""\
## Exercise 2: a small tree

Fit `DecisionTreeRegressor(max_depth=2, random_state=0)` on the training
set, store it in `small_tree`, and print its rules with
`export_text(small_tree, feature_names=list(X.columns))`. Read them: which
feature does the tree ask about first? Then store its validation RMSE in
`small_rmse`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert small_tree.tree_.feature[0] == list(X.columns).index("rain_mm")\nassert round(small_rmse, 1) == {round(r["depth_val"][1], 1)}\nprint("Correct!", round(small_rmse, 1))'),
            md(f"""\
## Exercise 3: how deep?

For every depth in `depths`, fit a tree and record the training and
validation RMSE in `train_rmse` and `val_rmse`. Plot both against depth.
Which depth is best on validation? What happens to the training RMSE?"""),
            code(f"depths = {DEPTHS!r}\n# Your code here\n"),
            code(f'# Check\nassert np.allclose(val_rmse, {[round(v, 1) for v in r["depth_val"]]!r}, atol=0.1)\nassert train_rmse[-1] < train_rmse[0]\nprint("Correct!", depths[int(np.argmin(val_rmse))])'),
            md("""\
## Exercise 4: draw it

Fit a tree with `max_depth=3` and draw it with
`plot_tree(tree, feature_names=list(X.columns), filled=True, fontsize=7)`
on a big figure, `plt.figure(figsize=(16, 6))`. Follow one path from the top
to a leaf and say in words what kind of trial it describes."""),
            code("# Your code here\n"),
            md("""\
## Exercise 5: which features matter?

Fit a tree with `max_depth=6` and look at `tree.feature_importances_`. Put
them in a Series indexed by `X.columns`, sorted from most to least
important, and store it in `importance`. Which feature comes first?"""),
            code("# Your code here\n"),
            code(f'# Check\nassert importance.index[0] == "{r["tree_top_feature"]}"\nassert abs(importance.sum() - 1) < 1e-9\nprint("Correct!")\nimportance.round(3)'),
        ],
    )


def forests_nb():
    r = results()
    write(
        "random-forests.ipynb",
        [
            md(HEADER.format(title="Practice: Random forests")),
            md(TRIALS_NOTE),
            code(_setup("from sklearn.tree import DecisionTreeRegressor\nfrom sklearn.ensemble import RandomForestRegressor\n")),
            md("""\
## Exercise 1: one tree against a forest

Fit a full-depth `DecisionTreeRegressor(random_state=0)` and a
`RandomForestRegressor(n_estimators=200, random_state=0, n_jobs=-1)` on the
training set. Store their validation RMSEs in `tree_rmse` and
`forest_rmse`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(tree_rmse, 1) == {round(r["full_tree_val"], 1)}\nassert round(forest_rmse, 1) == {round(r["forest_val"], 1)}\nprint("Correct!", round(tree_rmse, 1), round(forest_rmse, 1))'),
            md("""\
## Exercise 2: what each tree says

`forest.estimators_` is the list of the forest's trees. For the first
validation trial, `X_val.iloc[[0]]`, store every tree's prediction in an
array `votes`. Check that their mean equals the forest's prediction, and
draw a histogram of them. (Each tree expects a NumPy array, so use
`X_val.iloc[[0]].to_numpy()`.)"""),
            code("# Your code here\n"),
            code('# Check\nassert len(votes) == 200\nassert np.isclose(votes.mean(), forest.predict(X_val.iloc[[0]])[0])\nprint("Correct!", votes.min().round(), votes.max().round(), votes.mean().round())'),
            md(f"""\
## Exercise 3: how many trees?

For each number in `counts`, fit a forest with that many trees
(`random_state=0`, `n_jobs=-1`) and record its validation RMSE in
`forest_scores`. Plot them. Does adding trees ever make it worse?"""),
            code(f"counts = {TREE_COUNTS!r}\n# Your code here\n"),
            code(f'# Check\nassert np.allclose(forest_scores, {[round(v, 1) for v in r["forest_counts"]]!r}, atol=0.1)\nprint("Correct!")'),
            md("""\
## Exercise 4: a free validation score

Each tree is trained on a random sample of the rows, so each row is left
out of about a third of the trees. `oob_score=True` scores every row using
only those trees. Fit a forest of 200 trees with `oob_score=True` on the
**whole** dataset `X, y`, and store `forest.oob_score_` (an R²) in
`oob`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(oob, 3) == {round(r["oob_r2"], 3)}\nprint("Correct!", round(oob, 3))'),
            md("""\
## Exercise 5: importance

Store the forest's feature importances, sorted from most to least
important, in a Series `importance`. Compare it with the single tree's from
the last lesson."""),
            code("# Your code here\n"),
            code(f'# Check\nassert importance.index[0] == "{r["forest_top_feature"]}"\nprint("Correct!")\nimportance.round(3)'),
        ],
    )


def boosting_nb():
    r = results()
    write(
        "gradient-boosting.ipynb",
        [
            md(HEADER.format(title="Practice: Gradient boosting")),
            md(TRIALS_NOTE),
            code(_setup("from sklearn.ensemble import GradientBoostingRegressor, HistGradientBoostingRegressor\nimport lightgbm as lgb\n")),
            md("""\
## Exercise 1: boosting by hand

Boosting fits each new tree to the **errors** left by the trees so far.
Do two rounds yourself, with small trees of depth 2:

1. Fit tree 1 to `y_train`. Its predictions are `p1`.
2. Work out the residuals, `y_train - p1`, and fit tree 2 to them.
3. Predict validation yields as tree 1's prediction plus tree 2's.

Store the validation RMSE after one tree in `rmse_1` and after two in
`rmse_2`."""),
            code("from sklearn.tree import DecisionTreeRegressor\n# Your code here\n"),
            code(f'# Check\nassert round(rmse_1, 1) == {round(r["hand_boost"][0], 1)}\nassert round(rmse_2, 1) == {round(r["hand_boost"][1], 1)}\nassert rmse_2 < rmse_1\nprint("Correct!", round(rmse_1, 1), round(rmse_2, 1))'),
            md(f"""\
## Exercise 2: many small steps

Fit `GradientBoostingRegressor(n_estimators=300, max_depth=3,
learning_rate=0.1, random_state=0)`. Use `staged_predict(X_val)` to get the
validation predictions after each tree, and store the validation RMSE after
every stage in a list `stage_rmse`. Plot it."""),
            code("# Your code here\n"),
            code(f'# Check\nassert len(stage_rmse) == 300\nassert abs(stage_rmse[-1] - {round(r["gbr_val_300"], 1)}) < 0.5\nprint("Correct!", round(stage_rmse[-1], 1))'),
            md("""\
## Exercise 3: the learning rate

Repeat Exercise 2 with `learning_rate=1.0` and with `learning_rate=0.01`,
and plot all three curves together. What does each one do?"""),
            code("# Your code here\n"),
            md("""\
## Exercise 4: the fast boosters

Score `HistGradientBoostingRegressor(random_state=0)` and
`lgb.LGBMRegressor(verbose=-1, random_state=0)` with 5-fold
cross-validation on the whole of `X, y`
(`scoring="neg_root_mean_squared_error"`, then flip the sign). Store their
mean RMSEs in `hgb_cv` and `lgbm_cv`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert abs(hgb_cv - {round(r["hgb_cv"], 1)}) < 0.5\nassert abs(lgbm_cv - {round(r["lgbm_cv"], 1)}) < 0.5\nprint("Correct!", round(hgb_cv, 1), round(lgbm_cv, 1))'),
            md("""\
## Exercise 5: the whole family

Make a table of 5-fold cross-validated RMSE for `LinearRegression`, a
`DecisionTreeRegressor(max_depth=8, random_state=0)`, a
`RandomForestRegressor(n_estimators=200, random_state=0, n_jobs=-1)` and
your two boosters. Which would you choose for a competition, and why?"""),
            code("from sklearn.linear_model import LinearRegression\nfrom sklearn.ensemble import RandomForestRegressor\n# Your code here\n"),
        ],
    )


def project_nb():
    answers = ",".join(str(r["yield_kg_ha"]) for r in trials_test())
    setup = _save_cell(
        {"Train.csv": train_csv(), "Test.csv": test_csv(), "SampleSubmission.csv": sample_submission_csv()},
        "It saves the competition files and defines score(), the leaderboard.",
    ) + (
        "\nimport numpy as np\n\n"
        "# The test answers. Only the leaderboard knows these.\n"
        f'_ANSWERS = "{answers}"\n\n\n'
        "def score(path):\n"
        '    """RMSE of a submission file, like a leaderboard score. Lower is better."""\n'
        "    sub = pd.read_csv(path)\n"
        '    test = pd.read_csv("Test.csv")\n'
        '    assert list(sub.columns) == ["trial_id", "yield_kg_ha"], "columns must be trial_id, yield_kg_ha"\n'
        '    assert sub["trial_id"].tolist() == test["trial_id"].tolist(), "trial_id must match Test.csv, in order"\n'
        '    assert sub["yield_kg_ha"].notna().all(), "every row needs a prediction"\n'
        '    truth = np.array([float(v) for v in _ANSWERS.split(",")])\n'
        '    return round(float(np.sqrt(((sub["yield_kg_ha"].to_numpy() - truth) ** 2).mean())), 1)'
    )
    write(
        "maize-trials-competition.ipynb",
        [
            md(HEADER.format(title="Project: The maize trials competition")),
            md(TRIALS_NOTE + """

## The competition

- `Train.csv`: 2,000 trials **with** `yield_kg_ha`.
- `Test.csv`: 1,000 trials **without** it.
- `SampleSubmission.csv`: `trial_id` and `yield_kg_ha`, one row per test
  trial, in order.

The metric is **RMSE**, in kg per hectare: lower is better. `score(path)`
plays the leaderboard. Choose your model by **cross-validation** on the
training data, and use `score` only to submit."""),
            code(setup),
            md("""\
## Requirement 1: explore

Load the files and look at the data with charts: how does yield relate to
`rain_mm`, to `fertiliser_kg_ha`, and to `planting_week`? Do any of the
relationships look like straight lines?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 2: a baseline and a linear model

Write a feature function. Then cross-validate a baseline that predicts the
mean (`DummyRegressor` from `sklearn.dummy`) and a `LinearRegression`, with
5-fold RMSE."""),
            code("# Your code here\n"),
            md("""\
## Requirement 3: trees and a forest

Cross-validate a decision tree (try a few depths) and a random forest the
same way."""),
            code("# Your code here\n"),
            md("""\
## Requirement 4: boosting

Cross-validate `HistGradientBoostingRegressor` and LightGBM. Then try to
improve LightGBM by changing **one setting at a time**, such as
`n_estimators`, `learning_rate`, `num_leaves` or `min_child_samples`,
keeping a table of what you tried and its cross-validated RMSE."""),
            code("# Your code here\n"),
            md("""\
## Requirement 5: submit

Fit your best model on all of `Train.csv`, predict `Test.csv`, write
`submission.csv` and score it. Also submit the linear model, for
comparison. How close were the scores to your cross-validated RMSEs?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 6: what did the model learn?

Look at your best model's feature importances, and at its biggest errors
on a validation split. Then double-click this cell and write 4 to 6
sentences: which model won and by how much, which features mattered most,
and why trees beat a straight line on this data.

Write here."""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def write_trees_ts() -> None:
    r = results()
    text = (
        "// GENERATED by scripts/nb_trees.py from scripts/sklearn_results.json.\n"
        "// Do not edit by hand. Results on the made-up maize trials data,\n"
        f"// from scikit-learn {json.loads(RESULTS.read_text())['sklearn']}.\n\n"
        "// The depth-3 decision tree, as nested nodes.\n"
        f"export const tree3 = {json.dumps(r['tree3'])} as const;\n"
        "// [depth, training RMSE, validation RMSE]\n"
        f"export const depthCurve: [number, number, number][] = {json.dumps([[d, round(t, 1), round(v, 1)] for d, t, v in zip(DEPTHS, r['depth_train'], r['depth_val'])])};\n"
        f"export const linearVal = {round(r['linear_val_rmse'], 1)};\n"
        "// Five validation trials: their features, true yield, and each of 25 trees' predictions.\n"
        f"export const forestExamples = {json.dumps(r['forest_examples'])};\n"
        "// Boosting on rainfall alone: the rain values on a grid, a sample of trials, and predictions after each stage.\n"
        f"export const boostGrid: number[] = {json.dumps(r['boost_grid'])};\n"
        f"export const boostPoints: [number, number][] = {json.dumps(r['boost_points'])};\n"
        f"export const boostStages: {{ stage: number; pred: number[]; rmse: number }}[] = {json.dumps(r['boost_stages'])};\n"
    )
    out = ROOT / "app" / "components" / "viz" / "treesData.ts"
    out.write_text(text)
    print(f"wrote {out.relative_to(ROOT)}")


def build():
    trees_nb()
    forests_nb()
    boosting_nb()
    project_nb()
    write_data("maize-trials-practice.csv", train_csv())
    write_trees_ts()
