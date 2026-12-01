"""Notebooks and practice data for Working with Data > pandas.

Like the other modules, this runs without pandas installed. The numbers the
check cells and the lessons quote are worked out here in plain Python
(the *_truth functions), and the notebook tests confirm that pandas gives
the same answers.
"""

import csv
import io
import random

from nbkit import HEADER, code, md, write, write_data
from nb_files_and_libraries import rainfall_csv, rainfall_truth
from nb_numpy import GRID, MARKETS

# ---------------------------------------------------------------- market prices
#
# Monthly prices (MWK per kg) for three crops at four markets, January to
# June 2025. MADE UP for practice. The maize prices are the same grid as the
# NumPy lessons, so learners can see pandas give the answers they already
# know. Keep in sync with app/components/viz/pandasData.ts.

REGIONS = {"Lilongwe": "Central", "Blantyre": "Southern", "Mzuzu": "Northern", "Zomba": "Southern"}
MONTHS = ["2025-01", "2025-02", "2025-03", "2025-04", "2025-05", "2025-06"]
PRICES = {
    "maize": GRID,
    "beans": [
        [2600, 2650, 2700, 2550, 2400, 2350],
        [2750, 2800, 2850, 2700, 2550, 2500],
        [2450, 2500, 2550, 2400, 2300, 2250],
        [2700, 2750, 2800, 2650, 2500, 2450],
    ],
    "rice": [
        [3100, 3150, 3150, 3050, 2950, 2900],
        [3250, 3300, 3300, 3200, 3100, 3050],
        [2900, 2950, 2950, 2850, 2800, 2750],
        [3000, 3050, 3050, 2950, 2850, 2800],
    ],
}
# Made-up numbers of registered traders, for practising joins. Zomba is
# missing on purpose, and Karonga has no prices.
MARKET_INFO = [("Lilongwe", 420), ("Blantyre", 380), ("Mzuzu", 150), ("Karonga", 90)]


def price_rows() -> list[dict]:
    rows = []
    for m, month in enumerate(MONTHS):
        for i, market in enumerate(MARKETS):
            for crop, grid in PRICES.items():
                rows.append({"market": market, "region": REGIONS[market], "month": month, "crop": crop, "price": grid[i][m]})
    return rows


def _csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def prices_csv() -> str:
    return _csv(price_rows())


def market_info_csv() -> str:
    return _csv([{"market": m, "traders": t} for m, t in MARKET_INFO])


def _save_cell(files: dict[str, str], note: str) -> str:
    """A setup cell that writes each practice file into Colab's Files panel."""
    lines = ["# Run this cell first. " + note, "import pandas as pd", ""]
    for i, (name, text) in enumerate(files.items()):
        var = f"DATA_{i + 1}" if len(files) > 1 else "DATA"
        lines.append(f"{var} = '''{text}'''")
        lines.append(f'with open("{name}", "w") as f:\n    f.write({var})\n')
    lines.append('print("Saved " + ", ".join(' + repr(list(files)) + "))")
    return "\n".join(lines)


def _mean(xs):
    return sum(xs) / len(xs)


def prices_truth() -> dict:
    rows = price_rows()
    by = lambda **kw: [r["price"] for r in rows if all(r[k] == v for k, v in kw.items())]
    return {
        "crop_means": {c: round(_mean(by(crop=c)), 2) for c in PRICES},
        "beans_over_2700": sum(1 for r in rows if r["crop"] == "beans" and r["price"] > 2700),
        "mzuzu_maize": round(_mean(by(market="Mzuzu", crop="maize")), 2),
        "blantyre_beans": round(_mean(by(market="Blantyre", crop="beans")), 2),
        "june_maize_by_region": {
            reg: _mean([r["price"] for r in rows if r["region"] == reg and r["crop"] == "maize" and r["month"] == "2025-06"])
            for reg in ("Central", "Northern", "Southern")
        },
    }


# ---------------------------------------------------------------- rainfall, cleaned


def rainfall_pandas_truth() -> dict:
    """Extra numbers for the cleaning lesson, on top of rainfall_truth()."""
    from datetime import datetime

    rows = list(csv.DictReader(io.StringIO(rainfall_csv())))
    t = rainfall_truth()
    # pandas reads "" and "N/A" as missing by itself, but not "-999".
    default_missing = sum(1 for r in rows if r["rainfall_mm"] in ("", "N/A"))

    def clean(v):
        s = v.strip().lower()
        if s in ("", "n/a", "-999"):
            return None
        if s == "trace":
            return 0.0
        return float(s.replace("mm", "").strip().replace(",", "."))

    def parse(s):
        for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
            try:
                return datetime.strptime(s, fmt).date()
            except ValueError:
                pass
        raise ValueError(s)

    clean_rows = [(r["station"].strip().title(), parse(r["date"]), clean(r["rainfall_mm"])) for r in rows]
    known = [r for r in clean_rows if r[2] is not None]
    wettest = max(known, key=lambda r: r[2])
    return {
        "default_missing": default_missing,
        "missing": t["missing"],
        "stations_raw": t["stations_raw"],
        "lilongwe_total": round(t["by_station"]["Lilongwe"]["total"], 1),
        "lilongwe_missing": t["by_station"]["Lilongwe"]["missing"],
        "mzuzu_rainy": t["by_station"]["Mzuzu"]["rainy"],
        "lilongwe_jan_rainy": sum(1 for s, d, mm in known if s == "Lilongwe" and d.month == 1 and mm >= 1.0),
        "wettest": (wettest[0], wettest[1].isoformat(), wettest[2]),
        "wettest_count": sum(1 for r in known if r[2] == wettest[2]),
    }


# ---------------------------------------------------------------- farm survey
#
# A household survey of maize harvests: one row per farm per season, in eight
# districts. SYNTHETIC: generated with a simple formula plus random noise.
# The rain figures, yields and the effect of fertiliser are all made up.
# The districts and their regions are real.
#
# The raw file is messy in the ways survey data entry usually is: district
# names typed inconsistently, yes/no answers written several ways, a few
# blanks, a few rows entered twice, and a few harvests typed with an extra
# zero. The cleaning rules are stated in the project notebook, and
# farm_truth() applies them, so the checklist numbers come from the same rules.

FARM_DISTRICTS = {
    # district: (region, made-up season rainfall in mm for 2023/24, 2024/25)
    "Mzimba": ("Northern", 980, 1040),
    "Kasungu": ("Central", 760, 880),
    "Lilongwe": ("Central", 720, 860),
    "Dedza": ("Central", 800, 900),
    "Zomba": ("Southern", 640, 940),
    "Mangochi": ("Southern", 560, 820),
    "Thyolo": ("Southern", 900, 1120),
    "Chikwawa": ("Southern", 420, 700),
}
SEASONS = ["2023/24", "2024/25"]
FARMS_PER_DISTRICT = 30
IMPOSSIBLE_YIELD = 8000  # kg per hectare; above this is a data entry error
FARM_COLUMNS = ["farm_id", "season", "district", "plot_ha", "maize_kg", "fertiliser", "variety"]


def _farm_records() -> list[dict]:
    """Clean, true records before any mess is added."""
    rng = random.Random(4471)
    records = []
    n = 0
    for s, season in enumerate(SEASONS):
        for district, (_region, *rain) in FARM_DISTRICTS.items():
            for _ in range(FARMS_PER_DISTRICT):
                n += 1
                hybrid = rng.random() < 0.5
                fert = rng.random() < (0.7 if hybrid else 0.3)
                plot = round(rng.uniform(0.2, 1.6), 2)
                noise = min(1.6, max(0.6, rng.lognormvariate(0, 0.25)))
                yld = (250 + 1.1 * rain[s] + (900 if fert else 0) + (500 if hybrid else 0)) * noise
                kg = int(round(yld * plot / 10) * 10)
                records.append({
                    "farm_id": f"F{n:04d}",
                    "season": season,
                    "district": district,
                    "plot_ha": plot,
                    "maize_kg": kg,
                    "fertiliser": fert,
                    "variety": "hybrid" if hybrid else "local",
                })
    return records


def farm_raw_rows() -> list[dict]:
    """The messy rows, as they appear in farm-survey.csv."""
    rng = random.Random(9137)
    rows = []
    typo_left = 5
    for i, rec in enumerate(_farm_records()):
        row = {k: str(v) for k, v in rec.items()}

        r = rng.random()
        d = rec["district"]
        row["district"] = d.upper() if r < 0.04 else d.lower() if r < 0.08 else f"{d} " if r < 0.11 else d

        yes = rec["fertiliser"]
        r = rng.random()
        if r < 0.82:
            row["fertiliser"] = "yes" if yes else "no"
        else:
            row["fertiliser"] = rng.choice(["Yes", "YES", "Y", "y"] if yes else ["No", "NO", "N", "n"])

        r = rng.random()
        if r < 0.02:
            row["plot_ha"] = ""
        elif r < 0.04:
            row["maize_kg"] = ""
        elif typo_left and i % 89 == 23 and rec["maize_kg"] / rec["plot_ha"] > 1000:
            row["maize_kg"] = str(rec["maize_kg"] * 10)  # an extra zero
            typo_left -= 1

        rows.append(row)
        if i % 61 == 40:
            rows.append(dict(row))  # entered twice
    return rows


def farm_csv() -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FARM_COLUMNS, lineterminator="\n")
    w.writeheader()
    w.writerows(farm_raw_rows())
    return buf.getvalue()


def district_rain_csv() -> str:
    rows = [
        {"district": d, "region": reg, "season": season, "rain_mm": rain[s]}
        for d, (reg, *rain) in FARM_DISTRICTS.items()
        for s, season in enumerate(SEASONS)
    ]
    return _csv(rows)


def farm_truth() -> dict:
    raw = farm_raw_rows()
    seen, rows = set(), []
    for r in raw:
        key = tuple(r.values())
        if key not in seen:
            seen.add(key)
            rows.append(r)
    duplicates = len(raw) - len(rows)
    districts_raw = len({r["district"] for r in rows})
    missing_plot = sum(1 for r in rows if r["plot_ha"] == "")
    missing_kg = sum(1 for r in rows if r["maize_kg"] == "")
    complete = [r for r in rows if r["plot_ha"] != "" and r["maize_kg"] != ""]
    for r in complete:
        r["yield"] = float(r["maize_kg"]) / float(r["plot_ha"])
    impossible = [r for r in complete if r["yield"] > IMPOSSIBLE_YIELD]
    good = [r for r in complete if r["yield"] <= IMPOSSIBLE_YIELD]
    for r in good:
        r["district"] = r["district"].strip().title()
        r["fert"] = r["fertiliser"].strip().lower().startswith("y")
        r["region"] = FARM_DISTRICTS[r["district"]][0]

    def mean_yield(rs):
        return round(_mean([r["yield"] for r in rs]))

    by_district = {
        season: {d: mean_yield([r for r in good if r["district"] == d and r["season"] == season]) for d in FARM_DISTRICTS}
        for season in SEASONS
    }
    return {
        "raw_rows": len(raw),
        "duplicates": duplicates,
        "after_duplicates": len(rows),
        "districts_raw": districts_raw,
        "missing_plot": missing_plot,
        "missing_kg": missing_kg,
        "complete": len(complete),
        "impossible": len(impossible),
        "impossible_ids": [r["farm_id"] for r in impossible],
        "final": len(good),
        "fertiliser_share": round(sum(r["fert"] for r in good) / len(good) * 100, 1),
        "mean_yield": mean_yield(good),
        "by_fertiliser": {f: mean_yield([r for r in good if r["fert"] == f]) for f in (True, False)},
        "by_variety": {v: mean_yield([r for r in good if r["variety"] == v]) for v in ("hybrid", "local")},
        "by_region": {reg: mean_yield([r for r in good if r["region"] == reg]) for reg in ("Northern", "Central", "Southern")},
        "by_season": {s: mean_yield([r for r in good if r["season"] == s]) for s in SEASONS},
        "by_district": by_district,
        "pivot": {
            (v, f): mean_yield([r for r in good if r["variety"] == v and r["fert"] == f])
            for v in ("hybrid", "local")
            for f in (True, False)
        },
        "hybrid_fert_share": {
            v: round(sum(r["fert"] for r in good if r["variety"] == v) / sum(1 for r in good if r["variety"] == v) * 100)
            for v in ("hybrid", "local")
        },
    }


# ---------------------------------------------------------------- lesson notebooks


def dataframes_and_series():
    t = prices_truth()
    write(
        "dataframes-and-series.ipynb",
        [
            md(HEADER.format(title="Practice: DataFrames and Series")),
            md("""\
The practice file, `market-prices.csv`, has the monthly price of maize,
beans and rice at four markets, January to June 2025, in kwacha per kg.
**These prices are made up for practice.** The maize prices are the same
ones you used in the NumPy lessons."""),
            code(_save_cell({"market-prices.csv": prices_csv()}, "It saves the practice file into Colab's Files panel.")),
            md("""\
## Exercise 1: load the file

Read `market-prices.csv` into a DataFrame called `df`, then look at its
first five rows with `df.head()`."""),
            code("# Your code here\n"),
            code('# Check\nassert df.shape == (72, 5), df.shape\nassert list(df.columns) == ["market", "region", "month", "crop", "price"]\nprint("Correct!")'),
            md("""\
## Exercise 2: get to know it

Run each of these in its own cell and read what comes back. Nothing to
check here, but answer the questions for yourself:

- `df.tail(3)`: what's in the last row?
- `df.info()`: what dtype does pandas give `price`? And `month`? Why?
- `df.describe()`: what's the cheapest price in the file, and the dearest?"""),
            code("df.tail(3)"),
            code("df.info()"),
            code("df.describe()"),
            md("""\
## Exercise 3: columns

Store the `price` column in `price_col`. Then store a smaller table with
only the `market`, `crop` and `price` columns in `small`."""),
            code("# Your code here\n"),
            code('# Check\nassert isinstance(price_col, pd.Series), "one column is a Series: use single brackets"\nassert isinstance(small, pd.DataFrame), "several columns are a DataFrame: use a list inside the brackets"\nassert list(small.columns) == ["market", "crop", "price"]\nprint("Correct!")'),
            md("""\
## Exercise 4: rows

1. Store the whole first row in `first_row`, using `.iloc`.
2. Store the price in the row labelled `71` in `last_price`, using `.loc`
   with a row label and a column name."""),
            code("# Your code here\n"),
            code('# Check\nassert isinstance(first_row, pd.Series)\nassert first_row["market"] == "Lilongwe" and first_row["crop"] == "maize"\nassert last_price == 2800\nprint("Correct!")'),
            md(f"""\
## Exercise 5: filtering

1. Store the maize rows only in `maize`.
2. Store the beans rows where the price is **above 2700** in `dear_beans`.
   Remember the brackets around each condition, and `&` for "and"."""),
            code("# Your code here\n"),
            code(f'# Check\nassert len(maize) == 24 and set(maize["crop"]) == {{"maize"}}\nassert len(dear_beans) == {t["beans_over_2700"]}\nassert (dear_beans["price"] > 2700).all()\nprint("Correct!")'),
            md("""\
## Exercise 6: counting

1. Store how many rows there are for each crop in `crop_counts`, using
   `.value_counts()`.
2. Store the number of different markets in `n_markets`, using `.nunique()`."""),
            code("# Your code here\n"),
            code('# Check\nassert crop_counts.to_dict() == {"maize": 24, "beans": 24, "rice": 24}\nassert n_markets == 4\nprint("Correct!")'),
            md("""\
## Exercise 7: the same answer as NumPy

In the NumPy lessons, the average of every maize price was 816.67. Store
the mean of the maize prices in `maize_mean`, using your `maize` table from
Exercise 5."""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(maize_mean, 2) == {t["crop_means"]["maize"]}\nprint("Correct!")'),
            md("""\
## Exercise 8: sorting

Store the five most expensive rows in `top5`: sort by price, highest first,
and take the first five. Which crop and which market are they?"""),
            code("# Your code here\n"),
            code('# Check\nassert top5["price"].tolist() == [3300, 3300, 3250, 3200, 3150]\nassert set(top5["crop"]) == {"rice"}\nprint("Correct!")\ntop5'),
        ],
    )


def cleaning_data():
    t = rainfall_pandas_truth()
    wet_station, wet_date, wet_mm = t["wettest"]
    write(
        "cleaning-data-with-pandas.ipynb",
        [
            md(HEADER.format(title="Practice: Cleaning data with pandas")),
            md("""\
This is the messy rainfall file from the **Cleaning rainfall records**
project: five stations, 1 December 2024 to 28 February 2025. **The numbers
are made up for practice.** This time you'll clean it with pandas.

The rules are the same as before:

- **Station names**: no spaces at either end, title case.
- **Dates** are `2025-01-03` (year-month-day) or `03/01/2025`
  (**day/month/year**).
- **Rainfall** may be written `12.5`, `12,5`, `12.5mm` or `12.5 mm`.
  `trace` counts as `0.0`.
- An empty value, `N/A` or `-999` means **missing**."""),
            code(_save_cell({"rainfall-raw.csv": rainfall_csv()}, "It saves the raw station log into Colab's Files panel.")),
            md("""\
## Exercise 1: a first look

Read `rainfall-raw.csv` into `raw`. Run `raw.info()` and
`raw.isna().sum()`. Why is `rainfall_mm` not a number column? Then store
how many rainfall values pandas already counts as missing in
`missing_now`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert len(raw) == 450\nassert missing_now == {t["default_missing"]}\nprint("Correct!")'),
            md("""\
## Exercise 2: tell pandas what "missing" looks like

pandas already treats empty cells and `N/A` as missing, but not `-999`.
Read the file again into `df`, this time passing `na_values=["-999"]`.
Store the new number of missing rainfall values in `missing`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert missing == {t["missing"]}\nprint("Correct!")'),
            md("""\
## Exercise 3: station names

Store how many different spellings of the station names there are in
`spellings_before`. Then clean the `station` column with `.str.strip()` and
`.str.title()`, and store the new count in `spellings_after`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert spellings_before == {t["stations_raw"]}\nassert spellings_after == 5\nassert sorted(df["station"].unique()) == ["Blantyre", "Karonga", "Lilongwe", "Mzuzu", "Nsanje"]\nprint("Correct!")'),
            md("""\
## Exercise 4: rainfall as numbers

Turn `rainfall_mm` into a column of numbers:

1. Use `.str.replace` to change `,` to `.` and to remove `mm`, then
   `.str.strip()` to remove spaces.
2. Use `.replace("trace", "0")` to deal with `trace`.
3. Convert with `pd.to_numeric`.

Store the result back in `df["rainfall_mm"]`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert df["rainfall_mm"].dtype == "float64", df["rainfall_mm"].dtype\nassert df["rainfall_mm"].isna().sum() == {t["missing"]}\nassert round(df.loc[df["station"] == "Lilongwe", "rainfall_mm"].sum(), 1) == {t["lilongwe_total"]}\nprint("Correct!")'),
            md("""\
## Exercise 5: dates

Use `pd.to_datetime` twice, once for each format, with `errors="coerce"` so
that values in the other format become `NaT` (missing) instead of an
error. Then combine them with `.fillna` and store the result back in
`df["date"]`.

```python
iso = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")
```"""),
            code("# Your code here\n"),
            code('# Check\nassert str(df["date"].dtype).startswith("datetime64"), df["date"].dtype\nassert df["date"].isna().sum() == 0\nassert str(df["date"].min().date()) == "2024-12-01"\nassert str(df["date"].max().date()) == "2025-02-28"\nprint("Correct!")'),
            md("""\
## Exercise 6: questions with filters

1. Store the five wettest days of the season, across all stations, in
   `wettest`, with the wettest first.
2. Store the number of days in **January 2025** on which Lilongwe had
   **1.0 mm or more** in `lilongwe_jan`. (Dates have a `.dt.month`.)"""),
            code("# Your code here\n"),
            code(f'# Check\nassert len(wettest) == 5\nassert wettest["rainfall_mm"].iloc[0] == {wet_mm}\nassert wettest["station"].iloc[0] == "{wet_station}"\nassert lilongwe_jan == {t["lilongwe_jan_rainy"]}\nprint("Correct!")\nwettest'),
            md("""\
## Exercise 7: a new column

Add a column `rainy` that is `True` when `rainfall_mm` is 1.0 or more.
Then store how many rainy days Mzuzu had in `mzuzu_rainy`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert df["rainy"].dtype == bool\nassert mzuzu_rainy == {t["mzuzu_rainy"]}\nprint("Correct!")'),
            md("""\
## Exercise 8: where are the gaps?

Store the number of missing rainfall values **per station** in
`missing_by_station`: filter the rows where `rainfall_mm` is missing, then
use `.value_counts()` on the station column."""),
            code("# Your code here\n"),
            code(f'# Check\nassert missing_by_station["Lilongwe"] == {t["lilongwe_missing"]}\nassert missing_by_station.sum() == {t["missing"]}\nprint("Correct!")\nmissing_by_station'),
            md("""\
## Exercise 9: save it

Save `df` as `rainfall-clean.csv` **without** the index. Then compare: how
many lines did the clean-up take you here, and how many in the project?"""),
            code("# Your code here\n"),
            code('# Check\ncheck = pd.read_csv("rainfall-clean.csv")\nassert "Unnamed: 0" not in check.columns, "use index=False so the row numbers aren\'t saved as a column"\nassert len(check) == 450\nprint("Correct!")'),
        ],
    )


def grouping_and_joining():
    t = prices_truth()
    jr = t["june_maize_by_region"]
    write(
        "grouping-and-joining.ipynb",
        [
            md(HEADER.format(title="Practice: Grouping and joining")),
            md("""\
Two practice files, both **made up**:

- `market-prices.csv`: the monthly prices from the first pandas lesson.
- `market-info.csv`: the number of registered traders at some markets.
  It doesn't have Zomba, and it has Karonga, which has no prices."""),
            code(_save_cell(
                {"market-prices.csv": prices_csv(), "market-info.csv": market_info_csv()},
                "It saves both practice files into Colab's Files panel.",
            ) + '\n\ndf = pd.read_csv("market-prices.csv")\ninfo = pd.read_csv("market-info.csv")\ninfo'),
            md("""\
## Exercise 1: one group at a time

Store the average price of each crop in `crop_means`, using `groupby`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert isinstance(crop_means, pd.Series)\nassert crop_means.round(2).to_dict() == {t["crop_means"]!r}\nprint("Correct!")\ncrop_means'),
            md("""\
## Exercise 2: grouping by two columns

Store the average price for each **market and crop** in `market_crop`.
Then look up Mzuzu's average maize price in it with
`market_crop.loc[("Mzuzu", "maize")]`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert len(market_crop) == 12\nassert round(market_crop.loc[("Mzuzu", "maize")], 2) == {t["mzuzu_maize"]}\nprint("Correct!")\nmarket_crop'),
            md("""\
## Exercise 3: several summaries at once

Store the smallest, largest and average price of each crop in `summary`,
using `.agg(["min", "max", "mean"])`."""),
            code("# Your code here\n"),
            code('# Check\nassert list(summary.columns) == ["min", "max", "mean"]\nassert summary.loc["rice", "max"] == 3300\nassert summary.loc["maize", "min"] == 575\nprint("Correct!")\nsummary'),
            md("""\
## Exercise 4: how many rows in each group?

Store the number of rows for each **region** in `region_rows`, using
`.size()`. Why does the Southern region have twice as many?"""),
            code("# Your code here\n"),
            code('# Check\nassert region_rows.to_dict() == {"Central": 18, "Northern": 18, "Southern": 36}\nprint("Correct!")'),
            md("""\
## Exercise 5: a pivot table

Make a table with one row per market, one column per crop, and the average
price in each cell. Store it in `table`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert table.shape == (4, 3)\nassert round(table.loc["Blantyre", "beans"], 2) == {t["blantyre_beans"]}\nprint("Correct!")\ntable'),
            md("""\
## Exercise 6: joining two tables

1. Add the number of traders to every price row: merge `df` with `info` on
   `market`, keeping **every** price row. Store it in `merged`.
2. Store how many rows of `merged` have no `traders` value in `no_traders`.
3. Store the result of an **inner** merge in `inner`. How many rows did it
   drop, and why?"""),
            code("# Your code here\n"),
            code('# Check\nassert len(merged) == 72, "a left merge keeps every row of the left table"\nassert no_traders == 18\nassert len(inner) == 54\nassert "Zomba" not in set(inner["market"])\nprint("Correct!")'),
            md("""\
## Exercise 7: the duplicate key trap

Run this cell. `info2` lists Lilongwe twice by mistake, and the merge
quietly makes **more** rows than `df` has. Then fix it: drop the duplicate
market from `info2` before merging, and store the result in `fixed`."""),
            code('info2 = pd.concat([info, info.iloc[[0]]], ignore_index=True)\nprint(info2)\nprint(len(df), "rows before,", len(df.merge(info2, on="market", how="left")), "rows after")'),
            code("# Your code here\n"),
            code('# Check\nassert len(fixed) == 72\nprint("Correct!")'),
            md("""\
## Exercise 8: put it together

What was the average **maize** price in **June 2025** in each region?
Filter first, then group. Store it in `june_maize`."""),
            code("# Your code here\n"),
            code(f'# Check\nassert june_maize.to_dict() == {jr!r}\nprint("Correct!")\njune_maize'),
        ],
    )


def farm_survey():
    setup = _save_cell(
        {"farm-survey.csv": farm_csv(), "district-rain.csv": district_rain_csv()},
        "It saves the two survey files into Colab's Files panel.\n"
        "# After that, treat them like any files you were given.",
    )
    write(
        "farm-survey.ipynb",
        [
            md(HEADER.format(title="Project: A farm survey")),
            md(f"""\
## The data

A survey of maize harvests in eight districts over two seasons, 2023/24 and
2024/25. Every row is one farm's maize plot in one season.

**This data is made up for practice.** The districts and their regions are
real; the farms, rainfall and harvests are not. Don't quote them.

`farm-survey.csv` has these columns:

| Column | Meaning |
| --- | --- |
| `farm_id` | The survey's ID for the farm |
| `season` | `2023/24` or `2024/25` |
| `district` | Where the farm is |
| `plot_ha` | Size of the maize plot, in hectares |
| `maize_kg` | Maize harvested from the plot, in kg |
| `fertiliser` | Did the farm use fertiliser on this plot? |
| `variety` | `hybrid` or `local` seed |

`district-rain.csv` has each district's `region` and its season's rainfall,
`rain_mm`, one row per district per season.

The cleaning rules:

- **Rows entered twice** are exact copies. Keep one of each.
- **District names** should have no spaces at either end, in title case.
- **Fertiliser** answers are written many ways (`yes`, `Y`, `NO`, `n`...).
  Anything starting with `y` means yes. Store it as `True` or `False`.
- A blank `plot_ha` or `maize_kg` is **missing**. Without both you can't
  work out the yield, so drop those rows.
- **Yield** is `maize_kg / plot_ha`, in kg per hectare. A yield above
  **{IMPOSSIBLE_YIELD:,} kg/ha** is a typing mistake (someone added a zero).
  Drop those rows too, but look at them first."""),
            code(setup),
            md("""\
## Requirement 1: load and inspect

Read both files. For the survey, print its shape, look at the first rows,
and use `.info()` to see the dtypes and the missing values."""),
            code("# Your code here\n"),
            md("""\
## Requirement 2: duplicates

Print how many rows are exact duplicates, then drop them."""),
            code("# Your code here\n"),
            md("""\
## Requirement 3: clean the columns

1. Clean `district`, and check there are exactly 8 districts afterwards.
2. Turn `fertiliser` into `True`/`False`. Check the result with
   `.value_counts()`."""),
            code("# Your code here\n"),
            md("""\
## Requirement 4: yield

1. Print how many values are missing in each column, then drop the rows
   with a missing `plot_ha` or `maize_kg`.
2. Add a column `yield_kg_ha`.
3. Show the rows with an impossible yield, then drop them.
4. Print how many rows are left."""),
            code("# Your code here\n"),
            md("""\
## Requirement 5: add the rainfall

Merge in `district-rain.csv`. Every farm row needs its own season's rain,
so join on **both** `district` and `season`. Check that the number of rows
didn't change and that no row is missing a `region`."""),
            code("# Your code here\n"),
            md("""\
## Requirement 6: summarise

Using `groupby`, `.agg` and `pivot_table`, print:

1. The average yield for farms with and without fertiliser.
2. The average yield for hybrid and local seed.
3. The average yield by region, and by season.
4. A table of average yield by district (rows) and season (columns). Which
   district had the highest average yield in 2024/25? Which improved most?
5. A pivot table of average yield with `variety` as rows and `fertiliser`
   as columns."""),
            code("# Your code here\n"),
            md("""\
## Requirement 7: what did you find?

Double-click this cell and write 4 to 6 sentences. How much did the clean-up
remove, and why? What do the summaries suggest about fertiliser, seed,
rainfall and region?

Then be careful: farms that used fertiliser got bigger harvests, but does
that prove fertiliser **caused** it? Look at how often hybrid farms and
local farms used fertiliser. What else differs between the groups?

Write here."""),
            md("""\
## Extra credit

- Save the clean table as `farm-survey-clean.csv` (without the index), then
  download it.
- For each district, work out the **change** in average yield from 2023/24
  to 2024/25 next to the change in rainfall. Do they move together?
- Use `pd.cut` to put rainfall into three bands (low, medium, high) and
  compare yields across the bands."""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def build():
    dataframes_and_series()
    cleaning_data()
    grouping_and_joining()
    farm_survey()
    write_data("farm-survey-practice.csv", farm_csv())
    write_data("district-rain-practice.csv", district_rain_csv())


if __name__ == "__main__":
    import json

    print(json.dumps({"prices": prices_truth(), "rainfall": rainfall_pandas_truth()}, indent=1, default=str))
    ft = farm_truth()
    ft["pivot"] = {f"{k[0]}/{'fert' if k[1] else 'none'}": v for k, v in ft["pivot"].items()}
    ft["by_fertiliser"] = {str(k): v for k, v in ft["by_fertiliser"].items()}
    print(json.dumps(ft, indent=1))
