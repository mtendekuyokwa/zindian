"""Notebooks and practice data for Machine Learning > Classic ML > Your First Models.

Two datasets:
- the clean farm survey (made up), for regression;
- a new, made-up survey of maize fields inspected for grey leaf spot, for
  classification. Grey leaf spot is a real maize disease that does favour
  humid weather and fields where maize followed maize; the fields, numbers
  and the strength of each effect here are invented.

scikit-learn results can't be computed in plain Python like earlier
sections, so the numbers quoted in lessons and check cells are stored in
EXPECTED below. They were produced with scikit-learn 1.6.1 (Colab's
version, November 2026), and the notebook tests re-run scikit-learn and
check that it still gives them.
"""

import csv
import io
import json
import math
import random

from nbkit import HEADER, ROOT, code, md, write, write_data
from nb_pandas import FARM_DISTRICTS, _save_cell
from nb_visualising import farm_clean_csv

# ---------------------------------------------------------------- disease survey

DISEASE_COLUMNS = ["field_id", "district", "humidity", "rain_days", "temperature", "maize_last_season", "variety", "disease"]
TRAIN_N, TEST_N = 1200, 500


def _disease_rows(n: int, seed: int, start: int) -> list[dict]:
    rng = random.Random(seed)
    districts = list(FARM_DISTRICTS)
    rows = []
    for i in range(n):
        district = rng.choice(districts)
        humidity = rng.randint(55, 95)  # mean relative humidity (%) over the last 2 weeks
        rain_days = max(0, min(14, round((humidity - 55) / 40 * 10 + rng.gauss(0, 2.5))))
        temperature = round(rng.uniform(18, 30), 1)
        maize_last = rng.random() < 0.5
        hybrid = rng.random() < 0.5
        z = -12.5 + 0.135 * humidity + 0.12 * rain_days + 1.4 * maize_last - 0.7 * hybrid + 0.04 * (temperature - 24)
        p = 1 / (1 + math.exp(-z))
        rows.append({
            "field_id": f"FI{start + i:04d}",
            "district": district,
            "humidity": humidity,
            "rain_days": rain_days,
            "temperature": temperature,
            "maize_last_season": "yes" if maize_last else "no",
            "variety": "hybrid" if hybrid else "local",
            "disease": int(rng.random() < p),
        })
    return rows


def disease_train() -> list[dict]:
    return _disease_rows(TRAIN_N, 5150, 1)


def disease_test() -> list[dict]:
    return _disease_rows(TEST_N, 5151, TRAIN_N + 1)


def _csv(rows, columns) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=columns, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def train_csv() -> str:
    return _csv(disease_train(), DISEASE_COLUMNS)


def test_csv() -> str:
    return _csv(disease_test(), DISEASE_COLUMNS[:-1])


def sample_submission_csv() -> str:
    return _csv([{"field_id": r["field_id"], "disease": 0} for r in disease_test()], ["field_id", "disease"])


def disease_truth() -> dict:
    tr, te = disease_train(), disease_test()
    return {
        "train_rate": round(sum(r["disease"] for r in tr) / len(tr), 3),
        "test_rate": round(sum(r["disease"] for r in te) / len(te), 3),
        "test_baseline": round(1 - sum(r["disease"] for r in te) / len(te), 3),
    }


# Results from scikit-learn 1.6.1. The notebook tests check these still hold.
EXPECTED = {
    # Lesson 1: farm survey, train_test_split(test_size=0.25, random_state=0)
    "split_shapes": [[346, 3], [116, 3]],
    "baseline_mae": 709.7,
    "linear_mae": 371.6,
    "new_farm_pred": 2216.7,
    # Lesson 2
    "size_coef": 1769.5,
    "size_intercept": 91.7,
    "multi_mae": 371.6,
    "multi_rmse": 486.1,
    "district_mae": 381.8,
    # Lesson 3 and project: disease survey
    "hum_coef": 0.13711136870787943,
    "hum_intercept": -11.581792549523842,
    "hum_probs": [0.0337, 0.3514, 0.681],
    "clf_test_acc": 0.82,
    "proj_acc": 0.844,
}

# ---------------------------------------------------------------- notebooks


def _farm_setup() -> str:
    return _save_cell({"farm-survey-clean.csv": farm_clean_csv()}, "It saves the practice file into Colab's Files panel.") + (
        "\nimport numpy as np\n"
        'farms = pd.read_csv("farm-survey-clean.csv")\n'
        'farms["hybrid"] = farms["variety"] == "hybrid"\n'
        "farms.head(3)"
    )


def _disease_setup() -> str:
    return _save_cell({"grey-leaf-spot-train.csv": train_csv()}, "It saves the practice file into Colab's Files panel.") + (
        "\nimport numpy as np\n"
        'fields = pd.read_csv("grey-leaf-spot-train.csv")\n'
        "fields.head(3)"
    )


FARM_NOTE = "The practice data is the clean farm survey you've used before. **It is made up for practice.**"
DISEASE_NOTE = """\
The practice data is a survey of maize fields inspected for **grey leaf spot**,
a fungal disease of maize leaves. **It is made up for practice.** The disease
is real, and it really does favour humid weather and fields where maize
followed maize, but the fields and the strength of each effect are invented.

| Column | Meaning |
| --- | --- |
| `field_id`, `district` | Which field, and where |
| `humidity` | Average relative humidity over the two weeks before the inspection, in % |
| `rain_days` | Days with rain in those two weeks |
| `temperature` | Average temperature in those two weeks, in °C |
| `maize_last_season` | Was maize grown in this field last season? `yes` or `no` |
| `variety` | `hybrid` or `local` seed |
| `disease` | 1 if the inspector found grey leaf spot, 0 if not: the target |"""


def what_is_a_model_nb():
    e = EXPECTED
    write(
        "what-is-a-model.ipynb",
        [
            md(HEADER.format(title="Practice: What is a model?")),
            md(FARM_NOTE),
            code(_farm_setup()),
            md("""\
## Exercise 1: features and target

Store the features `rain_mm`, `fertiliser` and `hybrid` in `X` (a
DataFrame) and the target, `yield_kg_ha`, in `y`. Then split them into a
training set and a test set with

```python
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=0)
```"""),
            code("# Your code here\n"),
            code(f'# Check\nassert list(X.columns) == ["rain_mm", "fertiliser", "hybrid"]\nassert X_train.shape == {tuple(e["split_shapes"][0])} and X_test.shape == {tuple(e["split_shapes"][1])}\nprint("Correct!")'),
            md("""\
## Exercise 2: a baseline

The simplest possible model predicts the **training** set's mean yield for
every farm. Store the mean absolute error of that on the **test** set in
`baseline_mae`. Use `mean_absolute_error` from `sklearn.metrics`."""),
            code("from sklearn.metrics import mean_absolute_error\n# Your code here\n"),
            code(f'# Check\nassert round(baseline_mae, 1) == {e["baseline_mae"]}\nprint("Correct!", round(baseline_mae, 1))'),
            md("""\
## Exercise 3: your first scikit-learn model

Make a `LinearRegression`, `fit` it on the training set, `predict` the test
set, and store the test MAE in `linear_mae`. How much better than the
baseline is it?"""),
            code("from sklearn.linear_model import LinearRegression\n# Your code here\n"),
            code(f'# Check\nassert round(linear_mae, 1) == {e["linear_mae"]}\nassert linear_mae < baseline_mae\nprint("Correct!", round(linear_mae, 1))'),
            md("""\
## Exercise 4: predict a new farm

Use your model to predict the yield of a new farm: 900 mm of rain,
fertiliser, local seed. `predict` needs a table with the same columns as
`X`, even for a single farm. Store the prediction (a single number) in
`new_pred`."""),
            code("new_farm = pd.DataFrame({\"rain_mm\": [900], \"fertiliser\": [True], \"hybrid\": [False]})\n# Your code here\n"),
            code(f'# Check\nassert round(float(new_pred), 1) == {e["new_farm_pred"]}\nprint("Correct!", round(float(new_pred), 1))'),
            md("""\
## Exercise 5: same answer as before

Fit a new `LinearRegression` on **all** the farms, `X` and `y`, and print
its `coef_` and `intercept_`. Compare them with the weights you found with
`np.linalg.lstsq` and with gradient descent in the maths projects."""),
            code("# Your code here\n"),
            code('# Check\nassert np.allclose(full.coef_, [1.228, 988.31, 493.292], atol=0.01)\nassert abs(full.intercept_ - 164.6) < 0.1\nprint("Correct!")'),
        ],
    )


def linear_regression_nb():
    e = EXPECTED
    write(
        "linear-regression.ipynb",
        [
            md(HEADER.format(title="Practice: Linear regression with scikit-learn")),
            md(FARM_NOTE),
            code(_farm_setup() + "\nimport matplotlib.pyplot as plt\nfrom sklearn.linear_model import LinearRegression\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.metrics import mean_absolute_error, root_mean_squared_error"),
            md("""\
## Exercise 1: one feature, one line

Fit a `LinearRegression` that predicts `maize_kg` from `plot_ha` alone,
using **all** the farms. Store it in `size_model`. Then draw a scatter plot
of the farms with the fitted line on top. (Note the double brackets in
`farms[["plot_ha"]]`: scikit-learn wants a table of features, even when
there's only one.)"""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(size_model.coef_[0], 1) == {e["size_coef"]}\nassert round(size_model.intercept_, 1) == {e["size_intercept"]}\nprint("Correct!", size_model.coef_.round(1), round(size_model.intercept_, 1))'),
            md("""\
## Exercise 2: several features, two errors

Split `farms[["rain_mm", "fertiliser", "hybrid"]]` and `yield_kg_ha` with
`test_size=0.25, random_state=0`, fit a model on the training set, and
store its test MAE in `mae` and its test RMSE in `rmse`. Why is the RMSE
bigger?"""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(mae, 1) == {e["multi_mae"]}\nassert round(rmse, 1) == {e["multi_rmse"]}\nprint("Correct!")'),
            md("""\
## Exercise 3: a text column

`district` is text, so a model can't use it directly. Turn it into
one-hot columns with `pd.get_dummies(farms["district"], dtype=int)`, put
them next to the three features with `pd.concat(..., axis=1)`, and store
the result in `X_more`. Split it the same way (`random_state=0`), fit, and
store the test MAE in `district_mae`. Did the districts help?"""),
            code("# Your code here\n"),
            code(f'# Check\nassert X_more.shape == (462, 11)\nassert round(district_mae, 1) == {e["district_mae"]}\nprint("Correct!", round(district_mae, 1))'),
            md("""\
## Exercise 4: where is it wrong?

Using the model from Exercise 2, draw a scatter plot of predicted against
actual yield for the test farms, with the line `y = x`. Then find the test
farm with the biggest error and look at its row. Can you see why the model
got it wrong?"""),
            code("# Your code here\n"),
        ],
    )


def logistic_regression_nb():
    e = EXPECTED
    t = disease_truth()
    write(
        "logistic-regression.ipynb",
        [
            md(HEADER.format(title="Practice: Classification with logistic regression")),
            md(DISEASE_NOTE),
            code(_disease_setup() + "\nfrom sklearn.linear_model import LogisticRegression\nfrom sklearn.model_selection import train_test_split"),
            md("""\
## Exercise 1: how common is the disease?

Store the share of fields with disease in `rate`. If a "model" always
guessed **no disease**, what share would it get right? Store that in
`always_no`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(rate, 3) == {t["train_rate"]}\nassert np.isclose(always_no, 1 - rate)\nprint("Correct!")'),
            md("""\
## Exercise 2: one feature

Fit a `LogisticRegression` that predicts `disease` from `humidity` alone,
on all the fields. Store it in `hum_model`. Then use `predict_proba` to
store the probability of disease at 60%, 80% and 90% humidity in `probs`
(the second column of `predict_proba` is the probability of a 1)."""),
            code("# Your code here\n"),
            code(f'# Check\nassert np.allclose(probs, {e["hum_probs"]!r}, atol=0.001)\nprint("Correct!", probs.round(3))'),
            md("""\
## Exercise 3: all the features

Make `X` with `humidity`, `rain_days`, `temperature`, and two 0/1 columns:
`maize_last_season == "yes"` and `variety == "hybrid"`. Split it and
`disease` with `test_size=0.25, random_state=0, stratify=y`. Fit a
`LogisticRegression(max_iter=1000)` and store its test accuracy
(`.score`) in `acc`. Is it better than always guessing "no"?"""),
            code("# Your code here\n"),
            code(f'# Check\nassert X.shape == (1200, 5)\nassert round(acc, 3) == {e["clf_test_acc"]}\nprint("Correct!", acc)'),
            md("""\
## Exercise 4: the threshold

`predict` says 1 when the probability is at least 0.5. Make your own
predictions with a threshold of **0.3** instead, and store how many test
fields they flag as diseased in `flagged_03`, and how many `predict` flags
in `flagged_05`. When might a lower threshold be the better choice?"""),
            code("# Your code here\n"),
            code('# Check\nassert flagged_03 > flagged_05\nprint("Correct!", flagged_05, "->", flagged_03)'),
            md("""\
## Exercise 5: reading the weights

Print the model's `coef_` next to the feature names. Which features push
the probability of disease **up**, and which **down**? Do they make sense?"""),
            code("# Your code here\n"),
        ],
    )


def project_nb():
    t = disease_truth()
    labels = "".join(str(r["disease"]) for r in disease_test())
    setup = _save_cell(
        {"Train.csv": train_csv(), "Test.csv": test_csv(), "SampleSubmission.csv": sample_submission_csv()},
        "It saves the competition files into Colab's Files panel,\n# and defines score(), which plays the part of Zindi's leaderboard.",
    ) + (
        "\nimport numpy as np\n\n"
        "# The test set's answers, which only the 'leaderboard' knows. Don't peek:\n"
        "# in a real competition you can't.\n"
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
        "your-first-submission.ipynb",
        [
            md(HEADER.format(title="Project: Your first submission")),
            md(DISEASE_NOTE + """

## The competition

This works like a Zindi competition, with three files:

- `Train.csv`: 1,200 fields **with** the `disease` column.
- `Test.csv`: 500 more fields **without** it. You predict these.
- `SampleSubmission.csv`: the format to submit: `field_id` and `disease`
  (0 or 1), one row per test field, in the same order as `Test.csv`.

The metric is **accuracy**: the share of test fields you get right. The
`score` function in the next cell plays the part of the leaderboard."""),
            code(setup),
            md("""\
## Requirement 1: look at the data

Load `Train.csv` and `Test.csv`. Print their shapes, the share of diseased
fields in the training data, and compare a few feature averages between
the two files. Do they look like they come from the same kind of fields?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 2: a baseline submission

Write `submission_baseline.csv`, predicting **no disease** for every test
field, and score it. Every model you build should beat this."""),
            code("# Your code here\n"),
            md("""\
## Requirement 3: prepare the features

Write a function `make_features(df)` that returns the feature table for
either file: the number columns, plus 0/1 columns for `maize_last_season`
and `variety`. Using a function means train and test are prepared in
exactly the same way."""),
            code("# Your code here\n"),
            md("""\
## Requirement 4: a validation split

Before submitting, check your model on data it wasn't trained on: split the
training data 75/25 with `random_state=0` and `stratify`, fit a
`LogisticRegression(max_iter=1000)` on the 75%, and print its accuracy on
the 25%."""),
            code("# Your code here\n"),
            md("""\
## Requirement 5: submit

Fit the model on **all** of `Train.csv`, predict `Test.csv`, write
`submission.csv` in the same format as the sample, and score it. How close
was your validation accuracy to the "leaderboard" score?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 6: try to improve it

Try at least two changes, such as adding one-hot `district` columns,
dropping a feature, or a different threshold, each checked on your
validation split **before** you score it. Keep a note of what you tried.
Then double-click the next cell and explain what helped and what didn't.

Write here."""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def write_disease_ts() -> None:
    tr = disease_train()
    text = (
        "// GENERATED by scripts/nb_first_models.py. Do not edit by hand: run `npm run notebooks`.\n"
        "// Humidity and disease (0/1) for the 1,200 made-up training fields,\n"
        "// and the humidity-only logistic regression fitted by scikit-learn 1.6.1.\n\n"
        f"export const humidity: number[] = {json.dumps([r['humidity'] for r in tr])};\n"
        f"export const disease: number[] = {json.dumps([r['disease'] for r in tr])};\n"
        f"export const humFit = {{ weight: {EXPECTED['hum_coef']}, bias: {EXPECTED['hum_intercept']} }};\n"
        f"export const sizeFit = {{ slope: {EXPECTED['size_coef']}, intercept: {EXPECTED['size_intercept']} }};\n"
    )
    out = ROOT / "app" / "components" / "viz" / "modelData.ts"
    out.write_text(text)
    print(f"wrote {out.relative_to(ROOT)}")


def build():
    what_is_a_model_nb()
    linear_regression_nb()
    logistic_regression_nb()
    project_nb()
    write_data("grey-leaf-spot-train-practice.csv", train_csv())
    write_disease_ts()


if __name__ == "__main__":
    print(json.dumps(disease_truth(), indent=1))
