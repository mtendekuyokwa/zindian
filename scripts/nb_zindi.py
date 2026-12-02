"""Notebooks for Competing on Zindi and the Capstone.

These are practice and template notebooks. The validation and encoding
notebooks use the made-up grey leaf spot and maize trials data from earlier
sections, so they run end to end without downloads. The two project templates
ask the learner to bring a competition's files (or use the practice files the
notebook saves).
"""

from nbkit import HEADER, code, md, write
from nb_first_models import (
    disease_test,
    sample_submission_csv,
    test_csv,
    train_csv as disease_train_csv,
)
from nb_pandas import _save_cell
from nb_trees import train_csv as trials_train_csv


DISEASE_FEATURES = '''

def make_features(df):
    """The five numeric features used throughout the course."""
    return pd.DataFrame({
        "humidity": df["humidity"],
        "rain_days": df["rain_days"],
        "temperature": df["temperature"],
        "maize_last": (df["maize_last_season"] == "yes").astype(int),
        "hybrid": (df["variety"] == "hybrid").astype(int),
    })


X = make_features(fields)
y = fields["disease"]
print(X.shape, y.mean().round(3))'''


def _disease_setup(extra: str = "") -> str:
    return _save_cell(
        {"grey-leaf-spot-train.csv": disease_train_csv()},
        "It saves the practice file into Colab's Files panel.",
    ) + (
        "\nimport numpy as np\nimport pandas as pd\n"
        'fields = pd.read_csv("grey-leaf-spot-train.csv")\n'
        + DISEASE_FEATURES
        + extra
    )


def _trials_setup(extra: str = "", classification: bool = True) -> str:
    target = (
        'trials["high_yield"] = (trials["yield_kg_ha"] > trials["yield_kg_ha"].median()).astype(int)\n'
        'y = trials["high_yield"]\n'
        if classification
        else 'y = trials["yield_kg_ha"]\n'
    )
    return _save_cell(
        {"maize-trials.csv": trials_train_csv()},
        "It saves the practice file into Colab's Files panel.",
    ) + (
        "\nimport numpy as np\nimport pandas as pd\n"
        'trials = pd.read_csv("maize-trials.csv")\n'
        + target
        + 'numeric = ["rain_mm", "planting_week", "fertiliser_kg_ha"]\n'
        'categorical = ["soil", "variety", "previous_crop"]\n'
        'X = trials[numeric + categorical]\n'
        + extra
    )


# ------------------------------------------------------------- choosing validation


def validation_nb():
    setup = _disease_setup(
        "\n# Pretend the rows arrived in this order, to demonstrate a time split.\n"
        'fields["arrival"] = np.random.RandomState(0).permutation(len(fields))\n'
        'fields = fields.sort_values("arrival").reset_index(drop=True)\n'
        'X = make_features(fields)\n'
        'y = fields["disease"]'
    )
    write(
        "choosing-validation.ipynb",
        [
            md(HEADER.format(title="Practice: Choosing a validation scheme")),
            md("""\
This notebook compares four validation schemes on the same made-up grey leaf
spot data. Each scheme answers a different question about how the test rows
were collected. Run the next cell first."""),
            code(setup),
            md("""\
## Exercise 1: a random holdout

Split the data 75/25 with `stratify=y` and `random_state=0`. Fit a pipeline of
`StandardScaler()` and `LogisticRegression(max_iter=1000)` on the training
part, and store its accuracy on the validation part in `holdout_acc`.

This is the scheme to use when the test rows are a random sample of the same
population."""),
            code("from sklearn.model_selection import train_test_split\nfrom sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import LogisticRegression\n\n# Your code here\n"),
            code('# Check\nassert 0.5 < holdout_acc < 1.0\nprint(f"Holdout accuracy: {holdout_acc:.3f}")'),
            md("""\
## Exercise 2: stratified 5-fold cross-validation

Run `cross_val_score` with `StratifiedKFold(n_splits=5, shuffle=True,
random_state=0)` and store the five scores in `cv_scores`. Print the mean and
the standard deviation.

Every row is validated exactly once, so the estimate uses all 1,200 fields."""),
            code("from sklearn.model_selection import StratifiedKFold, cross_val_score\n\n# Your code here\n"),
            code('# Check\nassert len(cv_scores) == 5\nassert 0.5 < cv_scores.mean() < 1.0\nprint(f"5-fold: {cv_scores.mean():.3f} +/- {cv_scores.std():.3f}")'),
            md("""\
## Exercise 3: grouped folds by district

The same district appears in many rows. A random split puts some fields from a
district in training and others in validation, so the model can learn the
district rather than the relationship.

Use `GroupKFold(n_splits=5)` with `groups=fields["district"]` and store the
five scores in `group_scores`. Compare the mean and spread with Exercise 2.
What does the difference tell you about this dataset?"""),
            code("from sklearn.model_selection import GroupKFold\n\n# Your code here\n"),
            code('# Check\nassert len(group_scores) == 5\nprint(f"Grouped: {group_scores.mean():.3f} +/- {group_scores.std():.3f}")'),
            md("""\
## Exercise 4: a time split

The `arrival` column is a pretend order. If the test set were the most recent
fields, a random split would train on the future.

Use `TimeSeriesSplit(n_splits=5)` on the data sorted by `arrival`, and store
the five scores in `time_scores`. The first fold trains on very little data,
so do not be surprised by a low score."""),
            code("from sklearn.model_selection import TimeSeriesSplit\n\n# Your code here\n"),
            code('# Check\nassert len(time_scores) == 5\nprint(f"Time split: {time_scores.mean():.3f} +/- {time_scores.std():.3f}")'),
            md("""\
## Exercise 5: which would you trust?

Write 4 to 6 sentences comparing the four estimates. Which scheme do you
think matches a real Zindi test set for this problem, and what would you need
to know from the host to be sure?

Write here."""),
            code("# Your answer here\n"),
        ],
    )


# ------------------------------------------------------------- encoding categories


def encoding_nb():
    write(
        "encoding-categories.ipynb",
        [
            md(HEADER.format(title="Practice: Encoding categorical data")),
            md("""\
This notebook compares encodings on the made-up maize trials data. The target
is a binary `high_yield` flag: whether a plot's yield is above the median.
Run the next cell first."""),
            code(_trials_setup()),
            md("""\
## Exercise 1: one-hot encoding

Build a `ColumnTransformer` that scales the numeric columns and one-hot
encodes the categorical ones. Put a `LogisticRegression(max_iter=1000)` after
it in a pipeline, and store the five stratified cross-validation scores in
`onehot_scores`.

Use `OneHotEncoder(handle_unknown="ignore")` so that an unseen category later
does not crash the model."""),
            code("from sklearn.compose import ColumnTransformer\nfrom sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import OneHotEncoder, StandardScaler\nfrom sklearn.linear_model import LogisticRegression\nfrom sklearn.model_selection import StratifiedKFold, cross_val_score\n\ncv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)\n\n# Your code here\n"),
            code('# Check\nassert len(onehot_scores) == 5\nprint(f"One-hot: {onehot_scores.mean():.3f} +/- {onehot_scores.std():.3f}")'),
            md("""\
## Exercise 2: ordinal encoding

Replace the one-hot encoder with `OrdinalEncoder(handle_unknown=
"use_encoded_value", unknown_value=-1)` and store the scores in
`ordinal_scores`.

The categories here have no order, so the integers are arbitrary. Does the
score change much? Why might a linear model cope better or worse than you
expected?"""),
            code("from sklearn.preprocessing import OrdinalEncoder\n\n# Your code here\n"),
            code('# Check\nassert len(ordinal_scores) == 5\nprint(f"Ordinal: {ordinal_scores.mean():.3f} +/- {ordinal_scores.std():.3f}")'),
            md("""\
## Exercise 3: frequency encoding

Frequency encoding replaces each category with how often it appears. The cell
below defines a small transformer that learns the counts in `fit` and applies
them in `transform`, so the counts are always computed on the training fold.

Build a pipeline with it and store the scores in `freq_scores`. Compare all
three encodings."""),
            code("""\
from sklearn.base import BaseEstimator, TransformerMixin


class FrequencyEncoder(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None):
        X = pd.DataFrame(X, columns=categorical)
        self.counts_ = {c: X[c].value_counts() for c in categorical}
        return self

    def transform(self, X):
        X = pd.DataFrame(X, columns=categorical)
        return np.column_stack([
            X[c].map(self.counts_[c]).fillna(0).to_numpy() for c in categorical
        ])


# Your code here
"""),
            code('# Check\nassert len(freq_scores) == 5\nprint(f"Frequency: {freq_scores.mean():.3f} +/- {freq_scores.std():.3f}")'),
            md("""\
## Exercise 4: an unseen category

Fit the one-hot pipeline on all the data, then transform a single new row with
`soil="volcanic"`, `variety="improved"` and `previous_crop="rice"` (none of
which appear in training). Store the result's shape in `new_shape`.

Do the same with the ordinal pipeline. What value does the unseen category
get? Check that neither crashes."""),
            code("new_row = pd.DataFrame([{ \"rain_mm\": 900, \"planting_week\": 6, \"fertiliser_kg_ha\": 50, \"soil\": \"volcanic\", \"variety\": \"improved\", \"previous_crop\": \"rice\" }])\n\n# Your code here\n"),
            code('# Check\nassert new_shape[0] == 1\nprint("Unseen category handled, shape:", new_shape)'),
            md("""\
## Exercise 5: target encoding, and why it leaks

The next cell adds a unique `plot_id` to every row, replaces it with that
row's own target mean, and cross-validates. The score will be almost perfect,
and it is worthless: each validation row's target has been used to build its
own feature.

Run it, then remove the leak by computing the means out-of-fold or by
smoothing them. Store the honest score in `honest_target_scores` and explain
in a comment what changed."""),
            code("""\
trials["plot_id"] = [f"P{i}" for i in range(len(trials))]
means = trials.groupby("plot_id")["high_yield"].mean()
X_leaky = X.copy()
X_leaky["plot_target"] = trials["plot_id"].map(means)
leaky_scores = cross_val_score(
    make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    X_leaky[numeric + ["plot_target"]], y, cv=cv,
)
print(f"Leaky target encoding: {leaky_scores.mean():.3f}")
"""),
            code("# Your code here\n"),
            code('# Check\nassert leaky_scores.mean() > 0.95, "the leak should look almost perfect"\nassert len(honest_target_scores) == 5\nprint("Leak demonstrated; honest score:", honest_target_scores.mean())'),
        ],
    )


# ------------------------------------------------------------- feature engineering project


def feature_engineering_nb():
    setup = _trials_setup(
        "\nfrom sklearn.compose import ColumnTransformer\n"
        "from sklearn.pipeline import make_pipeline\n"
        "from sklearn.preprocessing import OneHotEncoder, StandardScaler\n"
        "from sklearn.linear_model import LinearRegression\n"
        "from sklearn.model_selection import KFold, cross_val_score\n\n"
        "cv = KFold(n_splits=5, shuffle=True, random_state=0)\n\n"
        "def rmse(model, X_data, y_data):\n"
        "    scores = cross_val_score(\n"
        "        model, X_data, y_data, cv=cv,\n"
        "        scoring=\"neg_root_mean_squared_error\",\n"
        "    )\n"
        "    return -scores.mean(), scores.std()\n\n"
        "pre = ColumnTransformer([\n"
        "    (\"num\", StandardScaler(), numeric),\n"
        "    (\"cat\", OneHotEncoder(handle_unknown=\"ignore\"), categorical),\n"
        "])\n"
        "baseline = make_pipeline(pre, LinearRegression())\n"
        "baseline_rmse, baseline_std = rmse(baseline, X, y)\n"
        "print(f\"Baseline RMSE: {baseline_rmse:.1f} +/- {baseline_std:.1f}\")",
        classification=False,
    )
    write(
        "feature-engineering.ipynb",
        [
            md(HEADER.format(title="Project: Engineer features")),
            md("""\
## The task

Start from an honest baseline on the made-up maize trials data, then add one
group of features at a time. Keep a group only if it improves cross-validated
RMSE by more than the fold-to-fold variation.

The next cell saves the data, builds the baseline and defines `rmse(model,
X, y)`, which returns the mean and standard deviation across the same five
folds every time. Use it for every experiment."""),
            code(setup),
            md("""\
## Requirement 1: the baseline first

Run the cell above and record `baseline_rmse`. This is the number every change
must beat. In a text cell, explain what the pipeline does to the numeric and
categorical columns."""),
            code("# Your notes here\n"),
            md("""\
## Requirement 2: date-like features

`planting_week` is a rough date. Add features for early, mid and late
planting, and for the interaction between planting week and rainfall. Build a
new feature frame, fit the same pipeline, and record the mean and standard
deviation. Keep the group only if it beats the noise."""),
            code("# Your code here\n"),
            md("""\
## Requirement 3: agronomic interactions

Try `rain_mm ** 2`, `fertiliser_kg_ha` divided by rain, and a flag for high
fertiliser on sandy soil. Add them as one group and compare with the best
score so far. Does the curve in the data show up in the score?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 4: measure importance

Fit a random forest on your best feature set and compute permutation
importance on a validation split. Which features carry the signal? Are any of
your new ones in the top five? Use `n_repeats=20` so the result is stable."""),
            code("from sklearn.ensemble import RandomForestRegressor\nfrom sklearn.inspection import permutation_importance\nfrom sklearn.model_selection import train_test_split\n\n# Your code here\n"),
            md("""\
## Requirement 5: remove what does not earn its place

Drop the bottom three features by importance and re-run cross-validation.
Did the score fall by more than the variation? If not, keep the simpler set
and say so."""),
            code("# Your code here\n"),
            md("""\
## Requirement 6: the experiment table

Write a table of every experiment: features added or removed, mean RMSE,
standard deviation, kept or rejected. At the end, name the smallest feature
set that gets within one standard deviation of the best score."""),
            code("# Your table here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check the notebook still
works from top to bottom."""),
        ],
    )


# ------------------------------------------------------------- trustworthy leaderboard project


def leaderboard_nb():
    setup = _disease_setup(
        "\n# Three-way split: a training pool, a public slice and a private slice.\n"
        "rng = np.random.RandomState(0)\n"
        "order = rng.permutation(len(fields))\n"
        "n_pool = int(0.70 * len(fields))\n"
        "n_public = int(0.15 * len(fields))\n"
        "pool_idx = order[:n_pool]\n"
        "public_idx = order[n_pool:n_pool + n_public]\n"
        "private_idx = order[n_pool + n_public:]\n\n"
        "X_pool, y_pool = X.iloc[pool_idx], y.iloc[pool_idx]\n"
        "X_public, y_public = X.iloc[public_idx], y.iloc[public_idx]\n"
        "X_private, y_private = X.iloc[private_idx], y.iloc[private_idx]\n\n"
        "def accuracy_on(model, X_part, y_part):\n"
        "    return (model.predict(X_part) == y_part).mean()\n\n"
        "def public_score(model):\n"
        "    return accuracy_on(model, X_public, y_public)\n\n"
        "def private_score(model):\n"
        "    return accuracy_on(model, X_private, y_private)\n\n"
        "print(len(X_pool), len(X_public), len(X_private))"
    )
    write(
        "trustworthy-leaderboard.ipynb",
        [
            md(HEADER.format(title="Project: Build a trustworthy leaderboard")),
            md("""\
## The task

Split the made-up grey leaf spot data into a training pool, a public test
slice and a private test slice. Design a validation scheme, choose a model by
validation, then measure how much the public leaderboard would have misled
you.

The next cell makes the split with a fixed seed and defines `public_score` and
`private_score`. Do not call `private_score` until requirement 6."""),
            code(setup),
            md("""\
## Requirement 1: design the validation scheme

Look at the columns. Is there a group (district) or a time order? Choose a
scheme for the training pool and justify it in two sentences. Write your
answer, then use that scheme in requirement 2."""),
            code("# Your answer here\n"),
            md("""\
## Requirement 2: baseline and cross-validation

Score the majority-class baseline on the pool. Then run 5-fold cross-validation
with a logistic regression pipeline and store the scores in `cv_scores`.
Record the mean and standard deviation."""),
            code("from sklearn.dummy import DummyClassifier\nfrom sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import LogisticRegression\nfrom sklearn.model_selection import StratifiedKFold, cross_val_score\n\ncv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)\n\n# Your code here\n"),
            code('# Check\nassert len(cv_scores) == 5\nprint(f"CV: {cv_scores.mean():.3f} +/- {cv_scores.std():.3f}")'),
            md("""\
## Requirement 3: try a second model

Try a random forest, or k-nearest neighbours, on the same folds. Store its
scores in `second_scores`. Is the difference from logistic regression larger
than the fold-to-fold variation? Say which model you would choose."""),
            code("from sklearn.ensemble import RandomForestClassifier\n\n# Your code here\n"),
            code('# Check\nassert len(second_scores) == 5\nprint(f"Second model: {second_scores.mean():.3f} +/- {second_scores.std():.3f}")'),
            md("""\
## Requirement 4: the public leaderboard

Fit your chosen model on the whole training pool. Store its public accuracy
in `public_acc`, and compute the standard error for that accuracy in
`public_se`. How large a gap between two public scores would be noise?"""),
            code("# Your code here\n"),
            code('# Check\nassert 0.0 <= public_acc <= 1.0\nassert public_se > 0\nprint(f"Public: {public_acc:.3f} +/- {public_se:.3f}")'),
            md("""\
## Requirement 5: probe it honestly

Make five small, genuine changes to the model (a different threshold, one
feature removed, a different `k`, and so on). Score each on the public slice
and store the results in `public_trials`, a dictionary keyed by a short name.

Keep the best. How much of the gain is real, and how much is noise?"""),
            code("# Your code here\n"),
            code('# Check\nassert len(public_trials) == 5\nbest_name = max(public_trials, key=public_trials.get)\nprint("Public best:", best_name, round(public_trials[best_name], 3))'),
            md("""\
## Requirement 6: open the private leaderboard

Score three candidates on the private slice: the baseline, the model chosen by
cross-validation, and the public-best model. Store the scores in
`private_scores`, keyed by the same names. Then write a short report: which
would you have submitted, and what does the result say about trusting the
public leaderboard?"""),
            code("# Your code here\n"),
            code('# Check\nassert len(private_scores) == 3\nfor name, value in private_scores.items():\n    print(f"{name}: {value:.3f}")'),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check the notebook still
works from top to bottom."""),
        ],
    )


# ------------------------------------------------------------- practice competition project


def practice_competition_nb():
    truth = disease_test()
    labels = "".join(str(r["disease"]) for r in truth)
    setup = _save_cell(
        {
            "Train.csv": disease_train_csv(),
            "Test.csv": test_csv(),
            "SampleSubmission.csv": sample_submission_csv(),
        },
        "It saves the practice competition files and defines score().",
    ) + (
        "\nimport numpy as np\n\n"
        "# The test answers, which only the 'leaderboard' knows. Do not peek.\n"
        f'_ANSWERS = "{labels}"\n\n\n'
        "def score(path):\n"
        '    """Accuracy of a submission file, like a leaderboard score."""\n'
        "    sub = pd.read_csv(path)\n"
        '    test = pd.read_csv("Test.csv")\n'
        '    assert list(sub.columns) == ["field_id", "disease"], "columns must be field_id, disease"\n'
        '    assert len(sub) == len(test), f"need {len(test)} rows, got {len(sub)}"\n'
        '    assert sub["field_id"].tolist() == test["field_id"].tolist(), "field_id must match Test.csv, in the same order"\n'
        '    assert set(sub["disease"].unique()) <= {0, 1}, "disease must be 0 or 1"\n'
        "    answers = np.array([int(c) for c in _ANSWERS])\n"
        '    return (sub["disease"].to_numpy() == answers).mean()\n\n\n'
        'print("Sample submission scores", score("SampleSubmission.csv"))'
    )
    write(
        "practice-competition.ipynb",
        [
            md(HEADER.format(title="Project: A practice competition")),
            md("""\
## The competition

This is a full rehearsal, using the made-up grey leaf spot data:

- `Train.csv`: 1,200 fields **with** the `disease` column.
- `Test.csv`: 500 fields **without** it.
- `SampleSubmission.csv`: the format to submit.

If you chose a different dataset for the project, replace the file names in
the setup cell and delete the parts of `score()` that know the answers. The
rest of the routine is the same."""),
            code(setup),
            md("""\
## Requirement 1: write the brief

In a text cell, write the problem, data, metric, rules and success criterion.
Keep it to one screen. If you are using a past Zindi challenge, take the
details from its description page."""),
            code("# Your brief here\n"),
            md("""\
## Requirement 2: audit the data

Load `Train.csv` and `Test.csv`. Print their shapes, the share of diseased
fields, and compare summary statistics for train and test. Note any
differences that your validation scheme must respect."""),
            code("# Your code here\n"),
            md("""\
## Requirement 3: a baseline

Predict "no disease" for every test field, write `submission_baseline.csv`,
and score it. It should pass every format check before you improve it."""),
            code("# Your code here\n"),
            code('# Check\nassert 0.5 < score("submission_baseline.csv") < 1.0\nprint("Baseline scored.")'),
            md("""\
## Requirement 4: choose a validation scheme

Split `Train.csv` in a way that matches the test set. Use `stratify` on the
target, fit a logistic regression, and record its validation accuracy. Explain
in one sentence why the scheme is honest."""),
            code("from sklearn.model_selection import train_test_split\nfrom sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import LogisticRegression\n\n# Your code here\n"),
            md("""\
## Requirement 5: a real model

Fit the chosen model on all of `Train.csv`, predict `Test.csv`, write
`submission.csv`, and score it. Was the validation accuracy a good guide?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 6: format checks

Run the five assertions from the lesson on `submission.csv`: columns, row
count, ID order, no missing values, allowed values."""),
            code("# Your code here\n"),
            md("""\
## Requirement 7: the log

Write a small table of every submission: file name, model, validation score
and leaderboard score. Say which one you would submit if the competition
closed today."""),
            code("# Your log here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check the notebook still
works from top to bottom."""),
        ],
    )


# ------------------------------------------------------------- capstone template


def capstone_nb():
    setup = '''\
from pathlib import Path

TRAIN_FILE = "Train.csv"
TEST_FILE = "Test.csv"
SAMPLE_FILE = "SampleSubmission.csv"

missing = [name for name in (TRAIN_FILE, TEST_FILE, SAMPLE_FILE) if not Path(name).exists()]
if missing:
    print("Put these files in Colab's Files panel:", ", ".join(missing))
    print("Then re-run this cell. A past Zindi challenge's Data tab has all three.")
else:
    import pandas as pd
    train = pd.read_csv(TRAIN_FILE)
    test = pd.read_csv(TEST_FILE)
    sample = pd.read_csv(SAMPLE_FILE)
    print(train.shape, test.shape, sample.shape)'''
    write(
        "capstone-submission.ipynb",
        [
            md(HEADER.format(title="Project: Capstone submission")),
            md("""\
## The task

Take one challenge from raw data to a final submission and a written solution.
This notebook is a template: replace the file names in the first cell with
your challenge's files, then fill in one cell per requirement.

If you do not have a challenge yet, use the maize trials data and predict
`yield_kg_ha`, with RMSE as the metric."""),
            code(setup),
            md("""\
## Requirement 1: the brief

Write the problem, data, metric, validation plan, baseline and success
criteria. Keep it at the top of the notebook so you can find it in week two."""),
            code("# Your brief here\n"),
            md("""\
## Requirement 2: a working submission

Load the data, build a baseline, write a submission file and score it. It
must pass every format check before you improve anything."""),
            code("# Your code here\n"),
            md("""\
## Requirement 3: the validation scheme

Implement the scheme from your brief and record the baseline's validation
score. Explain in one paragraph why it matches the test set."""),
            code("# Your code here\n"),
            md("""\
## Requirement 4: features and models

Run at least five logged experiments. Each changes one thing, uses the same
folds, and records the validation score and its spread. Keep a table."""),
            code("# Your code here\n"),
            md("""\
## Requirement 5: the final submission

Refit the best setting on all the training data, write the submission, run the
format assertions, and submit."""),
            code("# Your code here\n"),
            md("""\
## Requirement 6: the write-up

Write the eight-section solution: summary, problem and data, validation,
approach, results, what did not work, limitations and next steps, and
reproduction."""),
            code("# Your write-up here\n"),
            md("""\
## Requirement 7: reproduce it

Restart the runtime, run the whole notebook, and confirm the final submission
is identical. Note the library versions you used."""),
            code("# Your check here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check the notebook still
works from top to bottom."""),
        ],
    )


def build():
    validation_nb()
    encoding_nb()
    feature_engineering_nb()
    leaderboard_nb()
    practice_competition_nb()
    capstone_nb()


if __name__ == "__main__":
    build()
