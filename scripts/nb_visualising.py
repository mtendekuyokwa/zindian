"""Notebooks and practice data for Working with Data > Visualising Data.

The practice data is the CLEAN version of data learners have already met:
the market prices, the rainfall log from the Files and Libraries project,
and the farm survey from the pandas project, cleaned with the rules those
notebooks state. All of it is made up.

This module also writes app/components/viz/farmData.ts, so the charts in
the lessons are drawn from exactly the same numbers as the notebooks.
"""

import csv
import io
import json
from datetime import datetime

from nbkit import HEADER, ROOT, code, md, write, write_data
from nb_files_and_libraries import rainfall_csv
from nb_pandas import FARM_DISTRICTS, IMPOSSIBLE_YIELD, SEASONS, _save_cell, farm_raw_rows, prices_csv

# ---------------------------------------------------------------- clean data


def rainfall_clean_rows() -> list[dict]:
    """The rainfall log cleaned with the project's rules. None = missing."""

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

    rows = csv.DictReader(io.StringIO(rainfall_csv()))
    return [
        {"station": r["station"].strip().title(), "date": parse(r["date"]).isoformat(), "rainfall_mm": clean(r["rainfall_mm"])}
        for r in rows
    ]


def rainfall_clean_csv() -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=["station", "date", "rainfall_mm"], lineterminator="\n")
    w.writeheader()
    for r in rainfall_clean_rows():
        w.writerow({**r, "rainfall_mm": "" if r["rainfall_mm"] is None else r["rainfall_mm"]})
    return buf.getvalue()


FARM_CLEAN_COLUMNS = [
    "farm_id", "season", "district", "region", "plot_ha", "maize_kg",
    "fertiliser", "variety", "rain_mm", "yield_kg_ha",
]


def farm_clean_rows() -> list[dict]:
    """The farm survey after the pandas project's cleaning rules and merge."""
    seen, out = set(), []
    for r in farm_raw_rows():
        key = tuple(r.values())
        if key in seen:
            continue  # an exact duplicate
        seen.add(key)
        if r["plot_ha"] == "" or r["maize_kg"] == "":
            continue
        plot, kg = float(r["plot_ha"]), int(r["maize_kg"])
        yld = kg / plot
        if yld > IMPOSSIBLE_YIELD:
            continue
        district = r["district"].strip().title()
        region, *rain = FARM_DISTRICTS[district]
        out.append({
            "farm_id": r["farm_id"],
            "season": r["season"],
            "district": district,
            "region": region,
            "plot_ha": plot,
            "maize_kg": kg,
            "fertiliser": r["fertiliser"].strip().lower().startswith("y"),
            "variety": r["variety"],
            "rain_mm": rain[SEASONS.index(r["season"])],
            "yield_kg_ha": round(yld, 1),
        })
    return out


def farm_clean_csv() -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FARM_CLEAN_COLUMNS, lineterminator="\n")
    w.writeheader()
    w.writerows(farm_clean_rows())
    return buf.getvalue()


# ---------------------------------------------------------------- truth


def _mean(xs):
    return sum(xs) / len(xs)


def _percentile(xs, q):
    """NumPy's default (linear) percentile, which matplotlib and seaborn use."""
    s = sorted(xs)
    pos = (len(s) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def _corr(xs, ys):
    mx, my = _mean(xs), _mean(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    return sxy / (sxx * syy) ** 0.5


def vis_truth() -> dict:
    farms = farm_clean_rows()
    y = [f["yield_kg_ha"] for f in farms]
    by = lambda key, val: [f["yield_kg_ha"] for f in farms if f[key] == val]
    d25 = {d: _mean([f["yield_kg_ha"] for f in farms if f["district"] == d and f["season"] == "2024/25"]) for d in FARM_DISTRICTS}
    d24 = {d: _mean([f["yield_kg_ha"] for f in farms if f["district"] == d and f["season"] == "2023/24"]) for d in FARM_DISTRICTS}
    rain = rainfall_clean_rows()
    lil = [r["rainfall_mm"] for r in rain if r["station"] == "Lilongwe" and r["rainfall_mm"] is not None]
    return {
        "farms": len(farms),
        "yield_mean": round(_mean(y), 1),
        "yield_median": round(_percentile(y, 0.5), 1),
        "yield_min": min(y),
        "yield_max": max(y),
        "box": {
            v: [round(_percentile(by("variety", v), q), 1) for q in (0, 0.25, 0.5, 0.75, 1)]
            for v in ("hybrid", "local")
        },
        "corr_plot_kg": round(_corr([f["plot_ha"] for f in farms], [f["maize_kg"] for f in farms]), 2),
        "corr_plot_yield": round(_corr([f["plot_ha"] for f in farms], y), 2),
        "corr_rain_yield": round(_corr([f["rain_mm"] for f in farms], y), 2),
        "district_2025": {d: round(v, 1) for d, v in d25.items()},
        "district_change": {d: round(d25[d] - d24[d], 1) for d in FARM_DISTRICTS},
        "lilongwe_days": len(lil),
        "lilongwe_dry_share": round(sum(1 for v in lil if v < 1.0) / len(lil) * 100),
        "lilongwe_max": max(lil),
    }


# ---------------------------------------------------------------- data for the lesson diagrams


def write_farm_ts() -> None:
    farms = farm_clean_rows()
    districts = list(FARM_DISTRICTS)
    rows = [
        [districts.index(f["district"]), SEASONS.index(f["season"]), f["plot_ha"], f["maize_kg"], int(f["fertiliser"]), int(f["variety"] == "hybrid"), f["yield_kg_ha"]]
        for f in farms
    ]
    lil = [r["rainfall_mm"] for r in rainfall_clean_rows() if r["station"] == "Lilongwe" and r["rainfall_mm"] is not None]
    text = (
        "// GENERATED by scripts/nb_visualising.py. Do not edit by hand: run `npm run notebooks`.\n"
        "// The clean farm survey (made-up data) and Lilongwe's daily rainfall (made up),\n"
        "// exactly as the Visualising Data notebooks load them.\n\n"
        f"export const districts = {json.dumps(districts)} as const;\n"
        f"export const seasons = {json.dumps(SEASONS)} as const;\n\n"
        "// [district index, season index, plot_ha, maize_kg, fertiliser (1 = yes), hybrid (1 = yes), yield_kg_ha]\n"
        "export type FarmRow = [number, number, number, number, number, number, number];\n"
        "export const farms: FarmRow[] = [\n"
        + "".join(f"  {json.dumps(r)},\n" for r in rows)
        + "];\n\n"
        "// Lilongwe's recorded daily rainfall in mm, 1 Dec 2024 to 28 Feb 2025, missing days left out.\n"
        f"export const lilongweRain: number[] = {json.dumps(lil)};\n"
    )
    out = ROOT / "app" / "components" / "viz" / "farmData.ts"
    out.write_text(text)
    print(f"wrote {out.relative_to(ROOT)}")


# ---------------------------------------------------------------- notebooks

DATA_NOTE = """\
Three practice files, all **made up**, and all ones you've met before:

- `market-prices.csv`: monthly prices of maize, beans and rice at four markets, January to June 2025.
- `rainfall-clean.csv`: the daily rainfall log from the rainfall project, already cleaned.
- `farm-survey-clean.csv`: the farm survey from the pandas project, cleaned and joined to the rainfall."""

SAVE_ALL = None  # built lazily: the cell is large


def _setup(extra: str = "") -> str:
    cell = _save_cell(
        {
            "market-prices.csv": prices_csv(),
            "rainfall-clean.csv": rainfall_clean_csv(),
            "farm-survey-clean.csv": farm_clean_csv(),
        },
        "It saves the practice files into Colab's Files panel.",
    )
    return cell + "\nimport matplotlib.pyplot as plt\n" + extra + (
        '\nprices = pd.read_csv("market-prices.csv")\n'
        'rain = pd.read_csv("rainfall-clean.csv", parse_dates=["date"])\n'
        'farms = pd.read_csv("farm-survey-clean.csv")\n'
        'print(len(prices), len(rain), len(farms))'
    )


def first_charts():
    t = vis_truth()
    write(
        "your-first-charts.ipynb",
        [
            md(HEADER.format(title="Practice: Your first charts")),
            md(DATA_NOTE),
            code(_setup()),
            md("""\
In every exercise, start with `fig, ax = plt.subplots()` and draw on `ax`.
The check cells look at `ax` to see what you drew, so keep that name."""),
            md("""\
## Exercise 1: a line chart

Draw Lilongwe's **maize** price for each month as a line. Give the chart a
title and label both axes. Remember to say the units on the y axis: the
prices are in kwacha (MWK) per kg."""),
            code('lilongwe = prices[(prices["market"] == "Lilongwe") & (prices["crop"] == "maize")]\n\n# Your code here\n'),
            code('# Check\nassert len(ax.lines) == 1, "draw one line with ax.plot"\nassert list(ax.lines[0].get_ydata()) == [955, 1025, 920, 780, 650, 620]\nassert ax.get_title() and ax.get_xlabel() and ax.get_ylabel(), "add a title and both axis labels"\nprint("Correct!")'),
            md("""\
## Exercise 2: two lines and a legend

Draw Lilongwe's and Mzuzu's maize prices on the **same** axes, with
`label=` on each line, then add a legend with `ax.legend()`."""),
            code("# Your code here\n"),
            code('# Check\nassert len(ax.lines) == 2, "draw two lines on the same ax"\nassert ax.get_legend() is not None, "add ax.legend()"\nlabels = [t.get_text() for t in ax.get_legend().get_texts()]\nassert sorted(labels) == ["Lilongwe", "Mzuzu"], labels\nprint("Correct!")'),
            md("""\
## Exercise 3: a bar chart

Work out each crop's average price with `groupby`, then draw it as a bar
chart with `ax.bar`."""),
            code("# Your code here\n"),
            code('# Check\nheights = sorted(round(p.get_height(), 2) for p in ax.patches)\nassert heights == [816.67, 2570.83, 3016.67], heights\nprint("Correct!")'),
            md(f"""\
## Exercise 4: a histogram

How much rain falls on a typical day in Lilongwe? Draw a histogram of
Lilongwe's daily `rainfall_mm` with **15 bins**. (Missing days are `NaN`:
use `.dropna()` first.) What shape is it, and why?"""),
            code("# Your code here\n"),
            code(f'# Check\nassert len(ax.patches) == 15, "use bins=15"\nassert sum(p.get_height() for p in ax.patches) == {t["lilongwe_days"]}, "one count per recorded day"\nprint("Correct!")'),
            md("""\
## Exercise 5: a scatter plot

Do bigger plots harvest more maize? Draw a scatter plot of `plot_ha` (x)
against `maize_kg` (y) for every farm."""),
            code("# Your code here\n"),
            code(f'# Check\nassert len(ax.collections) == 1, "use ax.scatter once"\nassert len(ax.collections[0].get_offsets()) == {t["farms"]}\nassert ax.get_xlabel() and ax.get_ylabel()\nprint("Correct!")'),
            md("""\
## Exercise 6: the pandas shortcut

A Series or DataFrame can draw itself with `.plot()`, which uses matplotlib
underneath and returns the `ax`. Draw the number of farms in each
district as a bar chart, using `value_counts()` and `.plot(kind="bar")`,
and store what it returns in `ax`."""),
            code("fig, ax = plt.subplots()\n# Your code here\n"),
            code('# Check\nassert len(ax.patches) == 8, "one bar per district"\nprint("Correct!")'),
            md("""\
## Exercise 7: save it

Save the figure from Exercise 6 as `districts.png` with
`fig.savefig(..., dpi=150, bbox_inches="tight")`, then find it in the
Files panel and download it."""),
            code("# Your code here\n"),
            code('# Check\nimport os\nassert os.path.exists("districts.png"), "save the figure as districts.png"\nprint("Correct!")'),
        ],
    )


def distributions():
    t = vis_truth()
    write(
        "distributions-and-relationships.ipynb",
        [
            md(HEADER.format(title="Practice: Distributions and relationships")),
            md(DATA_NOTE),
            code(_setup("import seaborn as sns\n")),
            md("""\
## Exercise 1: how many bins?

Draw two histograms of `yield_kg_ha` side by side, one with 8 bins and one
with 40. Use `fig, axes = plt.subplots(1, 2, figsize=(10, 4))` and draw on
`axes[0]` and `axes[1]`. Which one shows the shape better?"""),
            code("# Your code here\n"),
            code('# Check\nassert len(axes[0].patches) == 8 and len(axes[1].patches) == 40\nprint("Correct!")'),
            md("""\
## Exercise 2: mean and median

Store the mean yield in `mean_yield` and the median in `median_yield`.
Then draw a histogram and mark both with `ax.axvline`, using different
line styles and a legend. Which is bigger, and what does that tell you
about the shape?"""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(mean_yield, 1) == {t["yield_mean"]}\nassert round(median_yield, 1) == {t["yield_median"]}\nassert len(ax.lines) >= 2, "mark both with ax.axvline"\nprint("Correct!")'),
            md("""\
## Exercise 3: a box plot

Compare yields for hybrid and local seed with
`ax = sns.boxplot(data=farms, x="variety", y="yield_kg_ha")`. Then store
the median yield of each variety in `variety_medians` (a Series, using
`groupby`)."""),
            code("# Your code here\n"),
            code(f'# Check\nassert len(ax.get_xticklabels()) == 2\nassert round(variety_medians["hybrid"], 1) == {t["box"]["hybrid"][2]}\nassert round(variety_medians["local"], 1) == {t["box"]["local"][2]}\nprint("Correct!")'),
            md("""\
## Exercise 4: colour by group

Draw `plot_ha` against `maize_kg` with seaborn, colouring each point by
`fertiliser`: `sns.scatterplot(data=farms, x=..., y=..., hue=...)`. Store
the result in `ax`. What do the two colours show?"""),
            code("# Your code here\n"),
            code('# Check\nassert ax.get_legend() is not None, "use hue= to colour by fertiliser"\nassert ax.get_xlabel() == "plot_ha" and ax.get_ylabel() == "maize_kg"\nprint("Correct!")'),
            md("""\
## Exercise 5: correlation

Store the correlation between `plot_ha` and `maize_kg` in `r_size`, and
between `rain_mm` and `yield_kg_ha` in `r_rain`, using `.corr()` on one
column with another."""),
            code("# Your code here\n"),
            code(f'# Check\nassert round(r_size, 2) == {t["corr_plot_kg"]}\nassert round(r_rain, 2) == {t["corr_rain_yield"]}\nprint("Correct!")'),
            md("""\
## Exercise 6: a correlation table

Make a table of the correlations between `plot_ha`, `maize_kg`, `rain_mm`
and `yield_kg_ha`, and store it in `table`. Then look at it: why is the
correlation between `plot_ha` and `yield_kg_ha` so close to zero, when the
one between `plot_ha` and `maize_kg` is so strong?"""),
            code("# Your code here\n"),
            code(f'# Check\nassert table.shape == (4, 4)\nassert round(table.loc["plot_ha", "yield_kg_ha"], 2) == {t["corr_plot_yield"]}\nprint("Correct!")\ntable.round(2)'),
        ],
    )


def honest_charts():
    t = vis_truth()
    write(
        "clear-and-honest-charts.ipynb",
        [
            md(HEADER.format(title="Practice: Clear and honest charts")),
            md(DATA_NOTE),
            code(_setup() + '\n\nby_district = farms[farms["season"] == "2024/25"].groupby("district")["yield_kg_ha"].mean()\nby_district.round()'),
            md("""\
## Exercise 1: start at zero

Run this cell. The bars make Kasungu look several times better than
Mangochi. Then, in the next cell, draw the same chart **honestly**: the
y axis must start at 0."""),
            code('fig, ax = plt.subplots()\nax.bar(by_district.index, by_district.values)\nax.set_ylim(1700, 2250)\nax.set_title("Kasungu crushes Mangochi")\nplt.show()'),
            code("# Your code here\n"),
            code('# Check\nassert ax.get_ylim()[0] == 0, "the y axis should start at 0"\nprint("Correct!")'),
            md("""\
## Exercise 2: sort the bars

Draw the same bars sorted from highest to lowest, so the order is easy to
read. Use `.sort_values()` before drawing, and label the y axis with its
units."""),
            code("# Your code here\n"),
            code('# Check\nheights = [p.get_height() for p in ax.patches]\nassert heights == sorted(heights, reverse=True), "sort highest first"\nassert "kg" in ax.get_ylabel(), "say the units on the y axis"\nprint("Correct!")'),
            md("""\
## Exercise 3: highlight one

Compute each district's **change** in average yield from 2023/24 to
2024/25 and draw it as a bar chart. Colour every bar grey (`"lightgrey"`)
except Chikwawa, which improved most, in one strong colour. Give the
chart a title that says what it shows."""),
            code("# Your code here\n"),
            code('# Check\ncolours = [tuple(p.get_facecolor()) for p in ax.patches]\nassert len(ax.patches) == 8\nassert len(set(colours)) == 2, "use exactly two colours"\nodd = [c for c in set(colours) if colours.count(c) == 1]\nassert len(odd) == 1, "only one bar should stand out"\nprint("Correct!")'),
            md("""\
## Exercise 4: small multiples

Draw two histograms of `yield_kg_ha`, one for farms **with** fertiliser and
one **without**, side by side with `plt.subplots(1, 2, sharex=True,
sharey=True)`. Sharing the axes makes them fair to compare. Give each one
a title."""),
            code("# Your code here\n"),
            code('# Check\nassert axes[0].get_shared_x_axes().joined(axes[0], axes[1]), "use sharex=True"\nassert axes[0].get_shared_y_axes().joined(axes[0], axes[1]), "use sharey=True"\nassert axes[0].get_title() and axes[1].get_title()\nprint("Correct!")'),
        ],
    )


def farm_eda():
    t = vis_truth()
    write(
        "exploring-the-farm-survey.ipynb",
        [
            md(HEADER.format(title="Project: Exploring the farm survey")),
            md("""\
## The data

`farm-survey-clean.csv` is the farm survey from the pandas project, cleaned
with that project's rules and joined to the rainfall table: one row per
farm per season.

**This data is made up for practice.** The districts and their regions are
real; the farms, rainfall and harvests are not. Don't quote them.

| Column | Meaning |
| --- | --- |
| `farm_id`, `season`, `district`, `region` | Who and where |
| `plot_ha` | Size of the maize plot, in hectares |
| `maize_kg` | Maize harvested, in kg |
| `fertiliser` | `True` if fertiliser was used on the plot |
| `variety` | `hybrid` or `local` seed |
| `rain_mm` | The district's rainfall that season, in mm |
| `yield_kg_ha` | `maize_kg / plot_ha`, in kg per hectare |

Imagine someone is going to build a model to **predict `yield_kg_ha`**.
Before they do, they want to know what's in the data. Your job is to show
them, in a short report of charts."""),
            code(_save_cell({"farm-survey-clean.csv": farm_clean_csv()}, "It saves the clean survey into Colab's Files panel.")
                 + '\nimport matplotlib.pyplot as plt\nimport seaborn as sns\n\nfarms = pd.read_csv("farm-survey-clean.csv")\nfarms.head()'),
            md("""\
## Requirement 1: the target

Draw a histogram of `yield_kg_ha`. Mark the mean and the median. In a
text cell below it, describe the shape in one or two sentences."""),
            code("# Your code here\n"),
            md("""\
## Requirement 2: one number against another

Draw a scatter plot of `rain_mm` against `yield_kg_ha`. Then draw
`plot_ha` against `yield_kg_ha`. Print the correlation for each. Which
one might help predict yield, and which won't?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 3: groups

Compare yields between groups, using box plots:

1. hybrid and local seed,
2. with and without fertiliser,
3. the three regions."""),
            code("# Your code here\n"),
            md("""\
## Requirement 4: two things at once

Draw a chart that shows the effect of fertiliser **within each seed
variety**. For example, a box plot with `x="variety"` and
`hue="fertiliser"`, or a bar chart of a pivot table. Does fertiliser still
help when you compare like with like?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 5: districts and seasons

Draw a bar chart of each district's average yield in each season, sorted
so that it's easy to read. Highlight or label the district that improved
most."""),
            code("# Your code here\n"),
            md("""\
## Requirement 6: your report

Choose your **four** most useful charts. Make each one clear and honest: a
title that says what it shows, axis labels with units, bars starting at
zero, and no more colours than it needs. Then, in a text cell under each,
write one sentence about what it means for someone predicting yield.

Finish with a text cell: which columns look most useful for predicting
yield, and what would you warn the model-builder about?

Write here."""),
            md("""\
## Extra credit

- Draw a correlation heatmap of the number columns with
  `sns.heatmap(..., annot=True)`, using a diverging colour map centred on 0.
- Save your four report charts as PNG files and put them together in a
  one-page document or slide to share with the chapter.
- Try `sns.pairplot` on the number columns, coloured by `variety`. What does
  it show that your other charts didn't?"""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def build():
    first_charts()
    distributions()
    honest_charts()
    farm_eda()
    write_data("farm-survey-clean-practice.csv", farm_clean_csv())
    write_farm_ts()


if __name__ == "__main__":
    print(json.dumps(vis_truth(), indent=1))
