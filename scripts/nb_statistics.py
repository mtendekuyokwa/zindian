"""Notebooks for Maths Intuition for ML > Probability and Statistics.

Data: the clean rainfall log and the clean farm survey, both made up.
Deterministic numbers (probabilities counted from the data, means, standard
deviations) are worked out here in plain Python. Simulations use NumPy's
random generator with a fixed seed in the notebooks; their check cells use
tolerances, not exact values, because the exact numbers depend on the seed.
"""

import json
import math
from datetime import date

from nbkit import HEADER, code, md, write
from nb_pandas import _save_cell
from nb_visualising import farm_clean_csv, farm_clean_rows, rainfall_clean_csv, rainfall_clean_rows


def _mean(xs):
    return sum(xs) / len(xs)


def _std(xs, ddof=0):
    m = _mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - ddof))


def statistics_truth() -> dict:
    rain = rainfall_clean_rows()
    known = [r for r in rain if r["rainfall_mm"] is not None]
    rainy = [r for r in known if r["rainfall_mm"] >= 1.0]

    # Lilongwe, day after day: is a rainy day more likely after a rainy day?
    lil = {date.fromisoformat(r["date"]): r["rainfall_mm"] for r in rain if r["station"] == "Lilongwe"}
    pairs = [(lil[d], lil.get(date.fromordinal(d.toordinal() + 1))) for d in sorted(lil)]
    pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
    after_rain = [b >= 1.0 for a, b in pairs if a >= 1.0]
    lil_known = [v for v in lil.values() if v is not None]

    farms = farm_clean_rows()
    y = [f["yield_kg_ha"] for f in farms]
    m, s0, s1 = _mean(y), _std(y), _std(y, 1)
    fert = [f for f in farms if f["fertiliser"]]
    nofert = [f for f in farms if not f["fertiliser"]]
    hyb = [f for f in farms if f["variety"] == "hybrid"]
    loc = [f for f in farms if f["variety"] == "local"]
    by_f106 = next(f for f in farms if f["farm_id"] == "F0106")

    def group(district, season="2024/25"):
        return [f["yield_kg_ha"] for f in farms if f["district"] == district and f["season"] == season]

    mz, ks = group("Mzimba"), group("Kasungu")
    hy_f = [f["yield_kg_ha"] for f in hyb if f["fertiliser"]]
    hy_n = [f["yield_kg_ha"] for f in hyb if not f["fertiliser"]]

    lil_rain = [v for v in lil_known]
    return {
        "known_days": len(known),
        "p_rainy": round(len(rainy) / len(known), 3),
        "lil_p_rainy": round(sum(v >= 1.0 for v in lil_known) / len(lil_known), 3),
        "lil_p_rainy_after_rainy": round(sum(after_rain) / len(after_rain), 3),
        "lil_pairs_after_rain": len(after_rain),
        "p_fert": round(len(fert) / len(farms), 3),
        "p_fert_given_hybrid": round(sum(f["fertiliser"] for f in hyb) / len(hyb), 3),
        "p_fert_given_local": round(sum(f["fertiliser"] for f in loc) / len(loc), 3),
        "p_high_given_fert": round(sum(f["yield_kg_ha"] > 2000 for f in fert) / len(fert), 3),
        "p_high_given_nofert": round(sum(f["yield_kg_ha"] > 2000 for f in nofert) / len(nofert), 3),
        "mean": round(m, 2),
        "std_numpy": round(s0, 2),
        "std_pandas": round(s1, 2),
        "z_f106": round((by_f106["yield_kg_ha"] - m) / s0, 2),
        "within_1": round(sum(abs(v - m) <= s0 for v in y) / len(y), 3),
        "within_2": round(sum(abs(v - m) <= 2 * s0 for v in y) / len(y), 3),
        "lil_rain_mean": round(_mean(lil_rain), 2),
        "lil_rain_median": sorted(lil_rain)[len(lil_rain) // 2] if len(lil_rain) % 2 else round((sorted(lil_rain)[len(lil_rain) // 2 - 1] + sorted(lil_rain)[len(lil_rain) // 2]) / 2, 2),
        "lil_rain_above_mean": round(sum(v > _mean(lil_rain) for v in lil_rain) / len(lil_rain), 3),
        "se_30": round(s0 / math.sqrt(30), 1),
        "fert_diff": round(_mean([f["yield_kg_ha"] for f in fert]) - _mean([f["yield_kg_ha"] for f in nofert]), 1),
        "n_fert": len(fert),
        "n_nofert": len(nofert),
        "hybrid_fert_diff": round(_mean(hy_f) - _mean(hy_n), 1),
        "n_hybrid": (len(hy_f), len(hy_n)),
        "mz_ks_diff": round(_mean(ks) - _mean(mz), 1),
        "n_mz_ks": (len(mz), len(ks)),
        "std_mz_ks": (round(_std(mz, 1)), round(_std(ks, 1))),
    }


# ---------------------------------------------------------------- notebooks

DATA_NOTE = """\
Practice data, all **made up**: `rainfall-clean.csv` (daily rainfall at five
stations, December 2024 to February 2025) and `farm-survey-clean.csv` (the
farm survey from earlier projects)."""


def _setup(files=("rain", "farms")) -> str:
    d = {}
    if "rain" in files:
        d["rainfall-clean.csv"] = rainfall_clean_csv()
    if "farms" in files:
        d["farm-survey-clean.csv"] = farm_clean_csv()
    out = _save_cell(d, "It saves the practice files into Colab's Files panel.") + "\nimport numpy as np\nimport matplotlib.pyplot as plt\n"
    if "rain" in files:
        out += '\nrain = pd.read_csv("rainfall-clean.csv", parse_dates=["date"])'
    if "farms" in files:
        out += '\nfarms = pd.read_csv("farm-survey-clean.csv")\nfarms["hybrid"] = farms["variety"] == "hybrid"'
    return out


def probability_nb():
    t = statistics_truth()
    write(
        "probability-basics.ipynb",
        [
            md(HEADER.format(title="Practice: Probability basics")),
            md(DATA_NOTE),
            code(_setup()),
            md("""\
## Exercise 1: flipping a coin

`rng.random(n)` gives `n` random numbers between 0 and 1, so
`rng.random(n) < 0.5` is a fair coin flipped `n` times (`True` for heads).
Store the share of heads in 10 flips in `share_10`, and in 100,000 flips in
`share_100k`. Run the cell a few times without the seed: which one changes
more?"""),
            code("rng = np.random.default_rng(42)\n# Your code here\n"),
            code('# Check\nassert 0 <= share_10 <= 1\nassert abs(share_100k - 0.5) < 0.01, "with 100,000 flips the share should be very close to 0.5"\nprint("Correct!", share_10, share_100k)'),
            md("""\
## Exercise 2: rolling a die

Simulate 60,000 rolls of a six-sided die with `rng.integers(1, 7, size=...)`
(the 7 is left out, like `range`). Store the share of sixes in `share_six`.
What should it be?"""),
            code("# Your code here\n"),
            code('# Check\nassert abs(share_six - 1 / 6) < 0.01\nprint("Correct!", share_six)'),
            md("""\
## Exercise 3: a probability from data

A **rainy day** has 1.0 mm or more. Using every station and leaving out
missing days, store the probability that a day is rainy in `p_rainy`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(p_rainy, 3) == {t["p_rainy"]}\nprint("Correct!", round(p_rainy, 3))'),
            md("""\
## Exercise 4: conditional probability

Store the probability that a farm used fertiliser in `p_fert`. Then store
the probability that a farm used fertiliser **given** it planted hybrid
seed in `p_fert_hybrid`, and **given** local seed in `p_fert_local`.
(Filter first, then take the mean of the `True`/`False` column.)"""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(p_fert, 3) == {t["p_fert"]}\nassert round(p_fert_hybrid, 3) == {t["p_fert_given_hybrid"]}\nassert round(p_fert_local, 3) == {t["p_fert_given_local"]}\nprint("Correct!")'),
            md("""\
## Exercise 5: a high yield

Store the probability of a yield above 2,000 kg/ha **given** fertiliser in
`p_high_fert`, and **given** no fertiliser in `p_high_none`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(p_high_fert, 3) == {t["p_high_given_fert"]}\nassert round(p_high_none, 3) == {t["p_high_given_nofert"]}\nprint("Correct!")'),
            md("""\
## Exercise 6: does rain follow rain?

For Lilongwe, store the probability of a rainy day in `p_rain`, and the
probability of a rainy day **given that the day before was rainy** in
`p_rain_after_rain`. Use `.shift(1)` on the rainy column to line each day
up with the day before, and leave out days where either is missing.

If the two are about the same, rainy days are **independent** of the day
before. Would you expect that in real rainfall?"""),
            code('lil = rain[rain["station"] == "Lilongwe"].sort_values("date").copy()\n# Your code here\n'),
            code(f'# Check\nassert round(p_rain, 3) == {t["lil_p_rainy"]}\nassert round(p_rain_after_rain, 3) == {t["lil_p_rainy_after_rainy"]}\nprint("Correct!", round(p_rain, 3), round(p_rain_after_rain, 3))'),
        ],
    )


def normal_nb():
    t = statistics_truth()
    write(
        "distributions-and-the-normal-curve.ipynb",
        [
            md(HEADER.format(title="Practice: Distributions and the normal curve")),
            md(DATA_NOTE),
            code(_setup()),
            md("""\
## Exercise 1: two standard deviations

Store the mean yield in `mean`, the standard deviation from NumPy
(`np.std`) in `std_np`, and from pandas (`farms["yield_kg_ha"].std()`) in
`std_pd`. Why are they slightly different?"""),
            code("y = farms[\"yield_kg_ha\"].to_numpy()\n# Your code here\n"),
            code(f'# Check\nassert round(mean, 2) == {t["mean"]}\nassert round(std_np, 2) == {t["std_numpy"]}\nassert round(std_pd, 2) == {t["std_pandas"]}\nprint("Correct!")'),
            md("""\
## Exercise 2: a z-score

How unusual is farm F0106's yield? Store its **z-score**, the number of
standard deviations it is from the mean, in `z`. Use `std_np`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(z, 2) == {t["z_f106"]}\nprint("Correct!", round(z, 2))'),
            md("""\
## Exercise 3: the 68-95 rule

If yields followed a normal curve, about 68% would be within one standard
deviation of the mean and about 95% within two. Store the real shares in
`within_1` and `within_2`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(within_1, 3) == {t["within_1"]}\nassert round(within_2, 3) == {t["within_2"]}\nprint("Correct!", within_1, within_2)'),
            md("""\
## Exercise 4: a simulated normal

Draw 100,000 values from a normal distribution with the same mean and
standard deviation, using `rng.normal(mean, std_np, 100_000)`. Store the
share within one standard deviation of the mean in `sim_within_1`."""),
            code("rng = np.random.default_rng(1)\n# Your code here\n"),
            code('# Check\nassert abs(sim_within_1 - 0.683) < 0.01\nprint("Correct!", sim_within_1)'),
            md("""\
## Exercise 5: draw the curve

Draw a histogram of the yields with `density=True`, so the bars' total area
is 1, and draw the normal curve with the same mean and standard deviation
on top. The formula for the curve is:

```python
curve = np.exp(-0.5 * ((xs - mean) / std_np) ** 2) / (std_np * np.sqrt(2 * np.pi))
```

Where do the bars and the curve disagree?"""),
            code("# Your code here\n"),
            md("""\
## Exercise 6: rainfall isn't normal

For Lilongwe's recorded days, store the mean rainfall in `rain_mean`, the
median in `rain_median`, and the share of days **above** the mean in
`share_above`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(rain_mean, 2) == {t["lil_rain_mean"]}\nassert round(rain_median, 2) == {t["lil_rain_median"]}\nassert round(share_above, 3) == {t["lil_rain_above_mean"]}\nprint("Correct!")'),
        ],
    )


def samples_nb():
    t = statistics_truth()
    write(
        "samples-and-uncertainty.ipynb",
        [
            md(HEADER.format(title="Practice: Samples and uncertainty")),
            md(DATA_NOTE + "\n\nIn this notebook, treat all 462 farms as the whole **population**, and see what happens when you only get to see a **sample** of them."),
            code(_setup(("farms",)) + '\n\ny = farms["yield_kg_ha"].to_numpy()\nprint("Population mean:", y.mean().round(1), " std:", y.std().round(1))'),
            md("""\
## Exercise 1: one sample

Draw a random sample of 30 farms without replacement with
`rng.choice(y, 30, replace=False)`, and store its mean in `one_mean`. How
far is it from the population mean?"""),
            code("rng = np.random.default_rng(7)\n# Your code here\n"),
            code('# Check\nassert abs(one_mean - y.mean()) < 600\nprint("Correct!", one_mean.round(1))'),
            md(f"""\
## Exercise 2: many samples

Draw 2,000 samples of 30 farms and store their means in an array
`means_30`. This time sample **with replacement**
(`rng.choice(y, 30, replace=True)`), so the same farm can come up twice.
That makes the 462 farms behave like an endless population, which is what
the standard error formula assumes. Draw a histogram of them. Store their standard deviation in
`se_30`: this is the **standard error** of a mean of 30. Compare it with
`y.std() / np.sqrt(30)`, about **{t["se_30"]}**."""),
            code("# Your code here\n"),
            code(f'# Check\nassert len(means_30) == 2000\nassert abs(se_30 - {t["se_30"]}) < 15\nprint("Correct!", se_30.round(1))'),
            md("""\
## Exercise 3: bigger samples

Do the same, with replacement, with samples of 5 and of 120 farms, storing the standard
deviations of their means in `se_5` and `se_120`. How does the standard
error change when the sample is 4 times bigger?"""),
            code("# Your code here\n"),
            code(f'# Check\nassert se_5 > se_30 > se_120\nassert abs(se_30 / se_120 - 2) < 0.25, "4 times the sample should give about half the standard error"\nprint("Correct!", se_5.round(1), se_30.round(1), se_120.round(1))'),
            md("""\
## Exercise 4: a bootstrap confidence interval

In real life you only have **one** sample. The **bootstrap** estimates the
uncertainty from that one sample: resample it **with replacement**, many
times, and look at how much the means vary.

For the sample below, draw 2,000 bootstrap resamples of the same size,
store their means in `boot_means`, and store the 95% confidence interval,
`np.percentile(boot_means, [2.5, 97.5])`, in `ci`. Does it contain the
population mean?"""),
            code("sample = np.random.default_rng(3).choice(y, 30, replace=False)\nprint(sample.mean().round(1))\nrng = np.random.default_rng(11)\n# Your code here\n"),
            code('# Check\nassert len(boot_means) == 2000\nassert ci[0] < sample.mean() < ci[1]\nassert 400 < ci[1] - ci[0] < 800\nprint("Correct!", ci.round(1))'),
            md("""\
## Exercise 5: a leaderboard

On Zindi, your predictions are scored on a **public** part of the test set
during the competition, and on a separate **private** part at the end.
Here is a made-up model's error on 1,000 test rows. Split them at random,
300 public and 700 private, and store each part's mean absolute error in
`public` and `private`. Repeat with different random splits: how much can
the public score differ from the private one, for exactly the same
predictions?"""),
            code("errors = np.abs(np.random.default_rng(5).normal(0, 400, 1000))\nrng = np.random.default_rng(21)\n# Your code here\n"),
            code('# Check\nassert abs(public - private) < 60\nprint("Correct!", public.round(1), private.round(1))'),
        ],
    )


def project_nb():
    t = statistics_truth()
    write(
        "is-the-difference-real.ipynb",
        [
            md(HEADER.format(title="Project: Is the difference real?")),
            md(f"""\
## The question

In the farm survey, farms that used fertiliser averaged about
**{t["fert_diff"]:,} kg/ha** more maize than farms that didn't. But a survey
is a sample. Could a difference that big appear **by chance**, even if
fertiliser made no difference at all?

You'll answer that with two simulations: a **bootstrap confidence
interval** and a **permutation test**. Then you'll try them on a much
smaller difference: Kasungu against Mzimba in 2024/25.

**This data is made up for practice.** The districts are real; the farms
and harvests are not."""),
            code(_setup(("farms",)) + '\nrng = np.random.default_rng(2025)'),
            md("""\
## Requirement 1: the observed difference

Split the yields into `with_fert` and `without_fert` (NumPy arrays), and
store the difference in their means in `observed`."""),
            code("# Your code here\n"),
            md("""\
## Requirement 2: a bootstrap confidence interval

Repeat 2,000 times: resample each group **with replacement** (keeping each
group's size), and record the difference in means. Print the 95% confidence
interval, and draw a histogram of the differences. Does the interval
include 0?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 3: a permutation test

If fertiliser made no difference, the "fertiliser" labels could be swapped
around between farms without changing anything. Repeat 2,000 times: shuffle
the labels with `rng.permutation`, and record the difference in means
between the shuffled groups. The **p-value** is the share of shuffled
differences at least as big as `observed`. What is it?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 4: like with like

Fertiliser and hybrid seed went together. Repeat requirements 1 to 3 using
**hybrid farms only**. Is the fertiliser effect still clear?"""),
            code("# Your code here\n"),
            md(f"""\
## Requirement 5: a small difference

In 2024/25, Kasungu's farms averaged **{t["mz_ks_diff"]} kg/ha** more than
Mzimba's, from only {t["n_mz_ks"][1]} and {t["n_mz_ks"][0]} farms. Run the same
bootstrap and permutation test. Is this difference real?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 6: what did you find?

Double-click this cell and write 4 to 6 sentences. Which differences are
clearly real, and which could easily be chance? What did requirement 4 add?
Finally, think about a Zindi leaderboard: if your new model beats your old
one by a tiny amount on the public leaderboard, what does this project
suggest you should check before believing it?

Write here."""),
            md("""\
## Extra credit

- Write a function `permutation_test(a, b, n=2000)` that returns the
  p-value, and use it for both questions.
- How many farms per district would you need for a difference of 170
  kg/ha to be clear? Simulate it: draw bigger samples from each district
  with replacement and rerun the test.
- Read about the "two-sided" p-value, and change your test to count big
  differences in either direction."""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def build():
    probability_nb()
    normal_nb()
    samples_nb()
    project_nb()


if __name__ == "__main__":
    print(json.dumps(statistics_truth(), indent=1))
