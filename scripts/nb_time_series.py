"""Notebooks and practice data for Machine Learning > Time Series Forecasting.

Two made-up series, both generated inside the notebooks:

- 1,095 days of daily maize prices (2021-2023): a slow trend, a weekly
  pattern, an annual season and noise. The day-of-week effects (Monday high,
  Friday low) and the annual wave are built in, so seasonal methods have
  something real to find.
- 260 weeks of market-stall sales units: an upward trend, an annual season
  and noise.

Every number is invented. Results were validated with pandas and
scikit-learn; check cells assert ranges, because library versions and
minor implementation details shift RMSEs slightly.
"""

from nbkit import HEADER, code, md, write

PRICE_GEN = '''\
def make_price_series(n=1095, seed=5):
    """Daily maize prices: trend + weekly pattern + annual season + noise."""
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2021-01-01", periods=n, freq="D")
    t = np.arange(n)
    dow_effect = np.array([28, 10, -5, -12, -25, -2, 6], float)  # Mon..Sun
    annual = 38 * np.sin(2 * np.pi * dates.dayofyear / 365.25 - 1.2)
    price = 380 + 0.05 * t + annual + dow_effect[dates.dayofweek] + rng.normal(0, 11, n)
    return pd.DataFrame({"date": dates, "price": np.round(price, 1)})


prices = make_price_series()
prices.head(3)'''

SALES_GEN = '''\
def make_sales_series(n=260, seed=9):
    """Weekly stall sales: trend + annual season + noise, in whole units."""
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2021-01-04", periods=n, freq="W-MON")
    t = np.arange(n)
    annual = 55 * np.sin(2 * np.pi * t / 52.18 - 0.8)
    units = 430 + 0.55 * t + annual + rng.normal(0, 24, n)
    units = np.round(np.clip(units, 120, None)).astype(int)
    return pd.DataFrame({"week": dates, "units": units})


sales = make_sales_series()
sales.head(3)'''

IMPORTS = """\
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import mean_absolute_error, mean_squared_error


def rmse(actual, predicted):
    return float(np.sqrt(mean_squared_error(actual, predicted)))
"""

PRICE_NOTE = """\
The practice data is a made-up series of **daily maize prices** for 1,095
days (2021 to 2023), in kwacha per kilogram. Prices follow a slow upward
trend, a weekly pattern (Mondays high, Fridays low), an annual season, and
day-to-day noise. **Every number is invented.**"""

SALES_NOTE = """\
The practice data is a made-up series of **weekly stall sales**: how many
units one market stall sold each week for 260 weeks (five years). Sales grow
slowly over time and follow an annual season. **Every number is invented.**"""


def _price_setup(extra=""):
    return IMPORTS + "\n" + PRICE_GEN + extra


def _sales_setup():
    return IMPORTS + "\n" + SALES_GEN


# ---------------------------------------------------------------- notebooks


def intro_nb():
    write(
        "time-series-intro.ipynb",
        [
            md(HEADER.format(title="Practice: Why time series is different")),
            md(PRICE_NOTE),
            code(_price_setup()
                 + "\n\nplt.figure(figsize=(10, 3))\nplt.plot(prices['date'], prices['price'])\nplt.ylabel('kwacha per kg')\nplt.show()\nplt.figure(figsize=(10, 3))\nplt.plot(prices['date'].iloc[-180:], prices['price'].iloc[-180:], marker='.')\nplt.ylabel('kwacha per kg')\nplt.show()"),
            md("""\
## Exercise 1: look at the shape of the data

Check the shape, the date range, and any missing values. Resample to weekly
means with `prices.set_index('date').resample('W').mean()` and print the
first three rows. Weekly means should number about 157.

Plot the last 180 days on their own. Can you see a seven-day rhythm?"""),
            code("# Your code here\n"),
            code('# Check\nassert prices.shape == (1095, 2)\nassert prices["price"].isna().sum() == 0\nweekly = prices.set_index("date").resample("W").mean()\nassert 150 <= len(weekly) <= 165\nprint("Correct!", len(weekly), "weekly means")'),
            md("""\
## Exercise 2: autocorrelation

`Series.autocorr(lag)` correlates the series with itself shifted by `lag`
days. Compute it for lags 1, 7, 28 and 364.

High autocorrelation at lag 7 means this week's prices resemble last week's.
Lag 364 is a year (52 weeks) earlier. Which lags stand out?"""),
            code("# Your code here\n"),
            code('# Check\nac1 = prices["price"].autocorr(1)\nac7 = prices["price"].autocorr(7)\nac364 = prices["price"].autocorr(364)\nassert 0.5 < ac1 < 0.95\nassert ac7 > ac1\nassert ac364 > 0.5\nprint("Correct!", round(ac1, 2), round(ac7, 2), round(ac364, 2))'),
            md("""\
## Exercise 3: the weekly pattern

Group prices by day of the week (`prices['date'].dt.dayofweek`, Monday is 0)
and take the mean of each group. Subtract the overall mean to get the effect
of each weekday. Print the seven effects.

Which weekday is highest? Which is lowest? Does that match the plot?"""),
            code("# Your code here\n"),
            code('# Check\ndow = prices.groupby(prices["date"].dt.dayofweek)["price"].mean()\neffects = dow - prices["price"].mean()\nassert effects.shape == (7,)\nassert int(effects.idxmax()) == 0\nassert int(effects.idxmin()) == 4\nprint("Correct! Monday effect:", round(float(effects.loc[0]), 1), "Friday:", round(float(effects.loc[4]), 1))'),
            md("""\
## Exercise 4: a centred rolling mean is not a forecast

Compute `prices['price'].rolling(7, center=True).mean()` and count the
non-missing values. The centred window uses three future days — fine for
describing the past, leakage for forecasting.

Write two sentences as comments: why does a centred window cheat, and which
setting (`center=False`, plus a `shift(1)`) is safe for one-step forecasts?"""),
            code("# Your code here\n"),
            code('# Check\ncentred = prices["price"].rolling(7, center=True).mean()\nassert centred.notna().sum() == 1095 - 6\nprint("Correct! Centred window drops 3 values at each end")'),
        ],
    )


def splits_nb():
    write(
        "time-splits.ipynb",
        [
            md(HEADER.format(title="Practice: Splitting time series")),
            md(PRICE_NOTE),
            code(_price_setup()
                 + "\ny = prices['price'].to_numpy(float)"),
            md("""\
## Exercise 1: one holdout, by time

Take the last 90 days as the test set and everything before as training.
Store them in `train` and `test`. Print the two ranges (first and last dates)
and confirm they do not overlap and together cover all 1,095 rows.

Never shuffle: a random split would train on days after the test days."""),
            code("# Your code here\n"),
            code('# Check\nassert len(train) == 1005 and len(test) == 90\nassert train["date"].max() < test["date"].min()\nprint("Correct!", str(train["date"].max().date()), "->", str(test["date"].min().date()))'),
            md("""\
## Exercise 2: expanding-window backtest

One holdout gives one number. A **backtest** repeats the exercise at several
origins. Starting at day 730, step forward 30 days at a time: train on
everything before the origin, forecast the next 30 days one step at a time
with the naive rule (tomorrow = today), and record the RMSE.

Store the fold RMSEs in `fold_rmse`. The naive rule needs no fitting, so each
fold just measures the series."""),
            code("# Your code here\n"),
            code('# Check\nassert len(fold_rmse) >= 3\nassert all(np.isfinite(fold_rmse))\nassert 10 < float(np.mean(fold_rmse)) < 35\nprint("Correct! Fold RMSEs:", [round(float(v), 1) for v in fold_rmse])'),
            md("""\
## Exercise 3: TimeSeriesSplit

scikit-learn's `TimeSeriesSplit(n_splits=4, test_size=90)` makes expanding
folds for you. Iterate over it on the price rows and, for the first fold,
print the last training index and first test index.

Confirm the test block always starts after training ends."""),
            code("# Your code here\n"),
            code('# Check\nfrom sklearn.model_selection import TimeSeriesSplit\ntscv = TimeSeriesSplit(n_splits=4, test_size=90)\nfolds = list(tscv.split(prices))\nassert len(folds) == 4\nfor tr_idx, te_idx in folds:\n    assert tr_idx.max() < te_idx.min()\nprint("Correct! First fold trains to index", int(folds[0][0].max()), "tests from", int(folds[0][1].min()))'),
            md("""\
## Exercise 4: a gap between train and test

With overlapping lag features, the last training rows share information with
the first test rows. `TimeSeriesSplit(gap=7)` inserts a seven-position gap.
Create it and print, for the first fold, `min(test) - max(train)`.

When would you add a gap in a prices competition? One sentence in a comment."""),
            code("# Your code here\n"),
            code('# Check\ntscv_gap = TimeSeriesSplit(n_splits=4, test_size=90, gap=7)\ntr_idx, te_idx = next(tscv_gap.split(prices))\nassert int(te_idx.min()) - int(tr_idx.max()) == 8\nprint("Correct! Gap of 7 leaves a distance of 8 between the blocks")'),
        ],
    )


def baselines_nb():
    write(
        "baselines.ipynb",
        [
            md(HEADER.format(title="Practice: Baselines and seasonality")),
            md(PRICE_NOTE),
            code(_price_setup()
                 + "\ny = prices['price'].to_numpy(float)"),
            md("""\
## Exercise 1: three one-step forecasts

Work with `y`, the price array. For each of the last 90 days, forecast with
only-past rules:

- **naive**: yesterday's price, `y[t-1]`;
- **seasonal naive (7)**: the price seven days ago, `y[t-7]`;
- **moving average (7)**: the mean of the previous seven days, `y[t-7:t]`.

Store the forecasts in arrays `naive_fc`, `seasonal_fc` and `ma_fc`, aligned
with the actuals in `actual` (the last 90 prices), and compute each RMSE with
the `rmse` helper from the setup cell."""),
            code("# Your code here\n"),
            code('# Check\nscores = {"naive": rmse(actual, naive_fc), "seasonal7": rmse(actual, seasonal_fc), "ma7": rmse(actual, ma_fc)}\nassert scores["seasonal7"] < scores["naive"]\nassert scores["seasonal7"] < 18\nprint("Correct!", {k: round(v, 1) for k, v in scores.items()})'),
            md("""\
## Exercise 2: seasonal naive beyond one step

Forecast the next 28 days (four weeks) from the end of the series by repeating
the last observed week: days 1–7 get `y[-7:]`, days 8–14 repeat it, and so
on. Store the 28 numbers in `forecast28`.

A seasonal-naive forecast never changes shape — it loops the last week
forever. When is that a reasonable forecast?"""),
            code("# Your code here\n"),
            code('# Check\nassert len(forecast28) == 28\nassert np.allclose(forecast28[:7], y[-7:])\nassert np.allclose(forecast28[7:14], y[-7:])\nprint("Correct! First week:", np.round(forecast28[:7], 1).tolist())'),
            md("""\
## Exercise 3: MASE — error relative to naive

The mean absolute scaled error divides your MAE by the in-sample seasonal
naive MAE: mean of `|y[t] - y[t-7]|` over the training history.

Compute the denominator on all but the last 90 days, then MASE for the
seasonal-naive forecasts from Exercise 1. Values below 1 beat the naive
benchmark in-sample scale."""),
            code("# Your code here\n"),
            code('# Check\nscale = float(np.mean(np.abs(y[:-90][7:] - y[:-90][:-7])))\nmase = mean_absolute_error(actual, seasonal_fc) / scale\nassert 0 < mase < 1.2\nprint("Correct! Seasonal-naive MASE:", round(mase, 2))'),
            md("""\
## Exercise 4: plot actuals against seasonal naive

Plot the last 90 actual prices and the seasonal-naive forecasts on one chart.
Where are the biggest misses? Are they at week boundaries, or scattered?"""),
            code("# Your code here\n"),
        ],
    )


def forecast_prices_project_nb():
    write(
        "forecast-prices.ipynb",
        [
            md(HEADER.format(title="Project: Forecast market prices")),
            md(PRICE_NOTE + """

## The task

A buyer needs next month's maize prices for budgeting. You have three years
of daily prices. Score the standard baselines honestly on a 90-day holdout,
backtest them at earlier origins, and forecast the next 28 days. The prices
are made up; the discipline is real. (Feature-based models come in the next
section — this project is about baselines done properly.)"""),
            code(_price_setup()
                 + "\ny = prices['price'].to_numpy(float)"),
            md("""\
## Requirement 1: explore

Print the shape, date range and summary statistics. Plot the full series and
the last 180 days. Compute the day-of-week effects and the autocorrelations
at lags 1, 7 and 364. Write two sentences about trend and seasonality."""),
            code("# Your code here\n"),
            code('# Check\nassert len(prices) == 1095\nassert prices["date"].is_monotonic_increasing\nprint("Correct!", str(prices["date"].iloc[0].date()), "to", str(prices["date"].iloc[-1].date()))'),
            md("""\
## Requirement 2: four baselines on the last 90 days

One step ahead, using only past actuals, compute forecasts for the last 90
days with four rules: naive (`y[t-1]`), seasonal naive (`y[t-7]`), 7-day
moving average (`y[t-7:t]` mean), and drift (`y[t-1]` plus the average daily
change from the start of the series to the day before each forecast).

Store the RMSEs in a dict `scores` with keys `"naive"`, `"seasonal7"`,
`"ma7"`, `"drift"`, and set `baseline_rmse = scores["seasonal7"]`."""),
            code("# Your code here\n"),
            code('# Check\nassert 10 < baseline_rmse < 18\nassert scores["seasonal7"] < scores["naive"]\nassert set(scores) == {"naive", "seasonal7", "ma7", "drift"}\nprint("Correct!", {k: round(v, 1) for k, v in scores.items()})'),
            md("""\
## Requirement 3: backtest at three earlier origins

Repeat the seasonal-naive and naive one-step forecasts for 90-day holdouts
starting 365, 270 and 180 days before the end. Store one dict per origin in
`backtest`, with keys `"seasonal7"` and `"naive"` holding RMSEs.

One holdout can be lucky. Three origins are harder to fool."""),
            code("# Your code here\n"),
            code('# Check\nassert len(backtest) == 3\nassert float(np.mean([r["seasonal7"] for r in backtest])) < float(np.mean([r["naive"] for r in backtest]))\nprint("Correct! Mean seasonal RMSE:", round(float(np.mean([r["seasonal7"] for r in backtest])), 1), "vs naive", round(float(np.mean([r["naive"] for r in backtest])), 1))'),
            md("""\
## Requirement 4: forecast the next 28 days two ways

Build `next_month`, a DataFrame with `date` (the 28 days after the series
ends), `seasonal` (the last observed week repeated four times) and `drift`
(last price plus the overall average daily change, stepped forward)."""),
            code("# Your code here\n"),
            code('# Check\nassert len(next_month) == 28\nassert next_month["date"].is_monotonic_increasing\nassert np.allclose(next_month["seasonal"].iloc[:7], y[-7:])\nassert bool((next_month["drift"].diff().dropna() > 0).all())\nprint("Correct!")\nnext_month'),
            md("""\
## Requirement 5: recommend

Double-click this cell and write 4 to 6 sentences to the buyer: which
baseline you would submit for the monthly budget and why, its backtest
scores, what each rule assumes, and what could break the forecast (a drought
announcement, a new import policy, a holiday week this series does not know
about).

Write here."""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def lag_features_nb():
    write(
        "lag-features.ipynb",
        [
            md(HEADER.format(title="Practice: Lag and rolling features")),
            md(PRICE_NOTE),
            code(_price_setup()),
            md("""\
## Exercise 1: build the lag frame

From the price series, build a frame with one row per forecastable day:

- `lag1, lag2, lag7, lag14, lag28`: price 1, 2, 7, 14 and 28 days ago,
  `s.shift(k)`;
- `roll7`: mean of the previous seven days, `s.shift(1).rolling(7).mean()`;
- `trend`: the day counter;
- the target is today's price.

Drop rows with any missing feature. Store the feature frame in `X` and the
target series in `y`, aligned row for row. How many rows survive, starting
from 1,095?"""),
            code("# Your code here\n"),
            code('# Check\nassert len(X) == 1095 - 40\nassert list(X.columns) == ["lag1", "lag2", "lag7", "lag14", "lag28", "roll7", "trend"]\nprint("Correct!", X.shape)'),
            md("""\
## Exercise 2: commit leakage on purpose, then fix it

Fit a Ridge model with a **leaky** feature added: today's price itself (call
it `lag0`), alongside the honest features. That is the extreme case of a
centred rolling mean, which also peeks at future days. Evaluate on the last
90 rows one step ahead and store the RMSE in `leaky_rmse`.

Then note the honest RMSE from Exercise 3 will be far larger. Leakage does
not make a model slightly optimistic — it makes it fictional."""),
            code("# Your code here\n"),
            code('# Check\nassert leaky_rmse < 2.0\nprint("Correct! Leaky RMSE:", round(leaky_rmse, 2), "— too good to be true")'),
            md("""\
## Exercise 3: honest models on the last 90 days

Fit `Ridge(alpha=1.0)` and `RandomForestRegressor(n_estimators=300,
random_state=0)` on rows before the last 90. Predict the holdout one step
ahead (actual lag values are known one step ahead). Store the RMSEs in
`ridge_rmse` and `rf_rmse`."""),
            code("# Your code here\n"),
            code('# Check\nassert ridge_rmse < 14.5\nassert rf_rmse < 17\nassert leaky_rmse < ridge_rmse\nprint("Correct! Ridge:", round(ridge_rmse, 1), "Forest:", round(rf_rmse, 1))'),
            md("""\
## Exercise 4: a longer rolling window

Add `roll28` (mean of the previous 28 days, shifted by one) and refit the
Ridge model. Store the new RMSE in `ridge28_rmse`.

Does the longer window help, hurt, or neither on this series? One sentence."""),
            code("# Your code here\n"),
            code('# Check\nassert ridge28_rmse < 18\nprint("Correct! Ridge with roll28:", round(ridge28_rmse, 1))'),
            md("""\
## Exercise 5: read the Ridge coefficients

Print the Ridge coefficients next to feature names, sorted by absolute
value. Which lags does the model lean on? Does the sign pattern make sense
for a weekly-seasonal series?"""),
            code("# Your code here\n"),
        ],
    )


def calendar_nb():
    write(
        "calendar-features.ipynb",
        [
            md(HEADER.format(title="Practice: Calendar features")),
            md(PRICE_NOTE),
            code(_price_setup()),
            md("""\
## Exercise 1: day-of-week effects

Group prices by weekday and compute each day's mean deviation from the
overall mean. Store the seven effects in a Series `dow_effects`, indexed
0 (Monday) to 6 (Sunday).

Which days would you expect a stall to charge more?"""),
            code("# Your code here\n"),
            code('# Check\nassert int(dow_effects.idxmax()) == 0 and int(dow_effects.idxmin()) == 4\nprint("Correct! Monday:", round(float(dow_effects.loc[0]), 1), "Friday:", round(float(dow_effects.loc[4]), 1))'),
            md("""\
## Exercise 2: Fourier terms for the annual season

A sine/cosine pair at frequency k cycles per year is
`sin(2πk·dayofyear/365.25)` and its cosine partner. Add k=1 and k=2 (four
columns) plus day-of-week sine/cosine to a lag frame like the last lesson's.
Store the combined frame in `cal` (lags plus calendar, target in `y`, aligned
like the previous lesson) and print its column names.

Fourier terms let a linear model bend smoothly through the year without a
dummy for every month."""),
            code("# Your code here\n"),
            code('# Check\nassert {"ann_sin1", "ann_cos1", "ann_sin2", "ann_cos2", "dow_sin", "dow_cos"} <= set(cal.columns)\nprint("Correct!", [c for c in cal.columns if c.startswith("ann_")])'),
            md("""\
## Exercise 3: lags only versus lags plus calendar

Fit Ridge on the lag features alone (`lag_rmse`) and on lags plus calendar
features (`cal_rmse`), same train/holdout split (last 90 days), one step
ahead. The calendar features are known in advance — that is their advantage."""),
            code("# Your code here\n"),
            code('# Check\nassert cal_rmse < lag_rmse\nassert cal_rmse < 12.5\nprint("Correct! Lags:", round(lag_rmse, 1), "plus calendar:", round(cal_rmse, 1))'),
            md("""\
## Exercise 4: a forest with calendar features

Fit the RandomForest on the full lag-plus-calendar frame and evaluate the
same way. Store the RMSE in `rf_cal_rmse`. Trees can discover the Monday
effect from a weekday number alone; the Fourier terms mainly help the
linear model."""),
            code("# Your code here\n"),
            code('# Check\nassert rf_cal_rmse < 16\nprint("Correct! Forest plus calendar:", round(rf_cal_rmse, 1))'),
            md("""\
## Exercise 5: what calendar cannot know

List three things that move real maize prices but never appear in a calendar:
a drought report, an import decision, a fuel-price change. For each, say what
extra column you would need, and whether that column would be known *before*
the forecast day. Comments only — no check."""),
            code("# Your code here\n"),
        ],
    )


def direct_recursive_nb():
    write(
        "direct-recursive.ipynb",
        [
            md(HEADER.format(title="Practice: Direct and recursive forecasting")),
            md(PRICE_NOTE),
            code(_price_setup()),
            md("""\
## Exercise 1: recursive forecasts, 28 days

Fit the lag Ridge model (lags 1, 2, 7, 14, 28; roll7; trend) on data up to
day 1,067. Forecast the next 28 days **recursively**: predict day 1, append
the prediction to history, predict day 2 from it, and so on. Store the 28
forecasts in `recursive_fc` and their RMSE in `recursive_rmse`.

After a few steps the model is reading its own predictions as if they were
prices. Errors compound."""),
            code("# Your code here\n"),
            code('# Check\nassert len(recursive_fc) == 28\nassert recursive_rmse < 20\nprint("Correct! Recursive 28-day RMSE:", round(recursive_rmse, 1))'),
            md("""\
## Exercise 2: direct forecasts by horizon

For each horizon h in (7, 14, 21, 28), train a separate Ridge model whose
target is the price h days ahead, using features known at the origin day.
Evaluate each model on origins in the last 90 days. Store the RMSEs in a
dict `direct_rmse` keyed by horizon.

Direct models never read their own predictions, but each horizon has its own
model to train — and less training data at long horizons."""),
            code("# Your code here\n"),
            code('# Check\nassert set(direct_rmse) == {7, 14, 21, 28}\nassert direct_rmse[28] > direct_rmse[7]\nprint("Correct!", {k: round(v, 1) for k, v in direct_rmse.items()})'),
            md("""\
## Exercise 3: seasonal naive as the 28-day referee

Forecast the same 28 days by repeating the last observed week four times.
Store the RMSE in `seasonal28_rmse` and compare all three numbers in a
comment: recursive, direct-at-28, seasonal. Which would you submit for a
month-ahead budget, and why?"""),
            code("# Your code here\n"),
            code('# Check\nassert seasonal28_rmse < 20\nprint("Correct! Seasonal 28-day RMSE:", round(seasonal28_rmse, 1))'),
            md("""\
## Exercise 4: forecast the next 28 days

Refit your chosen method on all 1,095 days and forecast the next 28 days.
Store a DataFrame `next_month` with `date` and `forecast` columns, 28 rows,
dates continuing daily after the last observed day."""),
            code("# Your code here\n"),
            code('# Check\nassert len(next_month) == 28\nassert next_month["date"].is_monotonic_increasing\nassert np.isfinite(next_month["forecast"]).all()\nprint("Correct!", str(next_month["date"].iloc[0].date()), "to", str(next_month["date"].iloc[-1].date()))'),
        ],
    )


def forecast_sales_project_nb():
    write(
        "forecast-sales.ipynb",
        [
            md(HEADER.format(title="Project: Forecast stall sales")),
            md(SALES_NOTE + """

## The task

A stall owner wants next quarter's stock levels. You have five years of
weekly sales. Forecast the last 26 weeks one step ahead, backtest honestly,
and produce a 12-week stock forecast. The sales are made up; the protocol is
the lesson."""),
            code(_sales_setup()),
            md("""\
## Requirement 1: explore

Print the shape, date range and summary statistics. Plot the full series and
the last 52 weeks. Compute autocorrelations at lags 1, 4 and 52. Write two
sentences about trend and season length."""),
            code("# Your code here\n"),
            code('# Check\nassert len(sales) == 260\nassert sales["week"].is_monotonic_increasing\nprint("Correct!", str(sales["week"].iloc[0].date()), "to", str(sales["week"].iloc[-1].date()))'),
            md("""\
## Requirement 2: seasonal-naive baseline (52 weeks)

One-step-ahead seasonal naive for the last 26 weeks: forecast each week as
the same week last year (`y[t-52]`). Compute its RMSE and store it in
`baseline_rmse`."""),
            code("# Your code here\n"),
            code('# Check\nassert 28 < baseline_rmse < 46\nprint("Correct! Seasonal-naive RMSE:", round(baseline_rmse, 1))'),
            md("""\
## Requirement 3: lag features with Ridge

Build features: lags 1, 2, 4 and 52; the mean of the previous four weeks
(shifted by one); and a week counter. Fit `Ridge(alpha=1.0)` on rows before
the last 26 weeks and predict the holdout one step ahead. Store the RMSE in
`model_rmse`."""),
            code("# Your code here\n"),
            code('# Check\nassert model_rmse < baseline_rmse\nassert model_rmse < 33\nprint("Correct! Ridge RMSE:", round(model_rmse, 1), "vs baseline", round(baseline_rmse, 1))'),
            md("""\
## Requirement 4: a forest, and a second backtest origin

Fit a RandomForest on the same features and store its holdout RMSE in
`rf_rmse`. Then repeat the Ridge evaluation on the previous 26-week block
(weeks −52 to −27) and store both RMSEs in a small dict `second_block` with
keys `"model"` and `"baseline"`."""),
            code("# Your code here\n"),
            code('# Check\nassert rf_rmse < 38\nassert set(second_block) == {"model", "baseline"}\nprint("Correct! Forest:", round(rf_rmse, 1), "second block:", {k: round(v, 1) for k, v in second_block.items()})'),
            md("""\
## Requirement 5: forecast the next 12 weeks

Refit the Ridge model on all 260 weeks and forecast the next 12 weeks
recursively, feeding predictions back as lags. Store a DataFrame
`next_12` with `week` and `forecast` columns."""),
            code("# Your code here\n"),
            code('# Check\nassert len(next_12) == 12\nassert np.isfinite(next_12["forecast"]).all()\nassert (next_12["forecast"] > 0).all()\nprint("Correct!")\nnext_12'),
            md("""\
## Requirement 6: recommend stock levels

Double-click this cell and write 4 to 6 sentences to the stall owner: the
method, its backtest scores, what the 12-week forecast assumes, what would
make you order extra stock anyway (a festival week the series cannot know),
and how often the forecast should be refreshed.

Write here."""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def build():
    intro_nb()
    splits_nb()
    baselines_nb()
    forecast_prices_project_nb()
    lag_features_nb()
    calendar_nb()
    direct_recursive_nb()
    forecast_sales_project_nb()


if __name__ == "__main__":
    build()
