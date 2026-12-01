"""Notebooks and practice data for Python Basics > Files and Libraries."""

import csv
import io
import random
from datetime import date, timedelta

from nbkit import HEADER, code, md, write, write_data

# ---------------------------------------------------------------- practice data
#
# Rainfall for the 2024/25 rainy season (1 December to 28 February) at five
# Malawian weather stations. SYNTHETIC: the values are randomly generated to
# look plausible (the north and the lakeshore are wetter, the Shire valley
# drier). They are not real observations. Real data: Malawi's Department of
# Climate Change and Meteorological Services, or CHIRPS.
#
# The "raw" file is deliberately messy in the ways real station logs are:
# inconsistent station names, two date formats, and rainfall written several
# different ways. The rules for cleaning it are stated in the project
# notebook, and rainfall_truth() applies them, so the checklist numbers in
# the lesson come from the same rules.

STATIONS = {
    # name: (chance of rain on a day, average mm on a rainy day)
    "Lilongwe": (0.56, 13.0),
    "Blantyre": (0.55, 13.5),
    "Mzuzu": (0.62, 13.0),
    "Karonga": (0.58, 16.0),
    "Nsanje": (0.42, 10.0),
}
SEASON_START = date(2024, 12, 1)
SEASON_DAYS = 90  # to 28 February 2025


def rainfall_rows() -> list[dict]:
    """The messy rows, as they appear in rainfall-raw.csv."""
    rng = random.Random(2412)
    rows = []
    for name, (p_rain, mean_mm) in STATIONS.items():
        for d in range(SEASON_DAYS):
            day = SEASON_START + timedelta(days=d)
            rained = rng.random() < p_rain
            mm = round(max(0.1, rng.expovariate(1 / mean_mm)), 1) if rained else 0.0

            # Station name: usually tidy, sometimes not.
            r = rng.random()
            station = (
                name.upper() if r < 0.03
                else name.lower() if r < 0.06
                else f" {name}" if r < 0.08
                else f"{name} " if r < 0.10
                else name
            )

            # Date: ISO most of the time, day/month/year sometimes.
            when = day.strftime("%d/%m/%Y") if rng.random() < 0.07 else day.isoformat()

            # Rainfall: missing, or written one of several ways.
            r = rng.random()
            if r < 0.015:
                value = ""
            elif r < 0.025:
                value = "N/A"
            elif r < 0.035:
                value = "-999"
            elif mm == 0.0:
                value = "trace" if rng.random() < 0.05 else "0"
            else:
                r = rng.random()
                if r < 0.06:
                    value = f"{mm:.1f}".replace(".", ",")
                elif r < 0.09:
                    value = f"{mm:.1f}mm"
                elif r < 0.11:
                    value = f"{mm:.1f} mm"
                else:
                    value = f"{mm:.1f}"
            rows.append({"station": station, "date": when, "rainfall_mm": value})
    return rows


def rainfall_csv() -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=["station", "date", "rainfall_mm"], lineterminator="\n")
    w.writeheader()
    w.writerows(rainfall_rows())
    return buf.getvalue()


# ---------------------------------------------------------------- lesson notebooks


def importing_libraries():
    write(
        "importing-libraries.ipynb",
        [
            md(HEADER.format(title="Practice: Using libraries")),
            md("""\
## Exercise 1: the math module

A farmer needs 7.2 bags of fertiliser. Bags are only sold whole.

1. Import the `math` module.
2. Store the square root of 2025 in `root`, using `math.sqrt`.
3. Store the number of bags the farmer must buy in `bags`, using `math.ceil`
   (it rounds **up** to the next whole number)."""),
            code("needed = 7.2\n# Your code here\n"),
            code('# Check\nassert root == 45.0\nassert bags == 8\nprint("Correct!")'),
            md("""\
## Exercise 2: statistics, and choosing what to import

Import just `mean` and `median` from the `statistics` module (use `from`),
then store the mean of `prices` in `mean_price` and the median in
`median_price`.

Afterwards, in a comment: why are the two so different? Which one better
describes a "typical" price here?"""),
            code("prices = [450, 480, 520, 610, 2000]\n# Your code here\n"),
            code('# Check\nassert mean_price == 812\nassert median_price == 520\nprint("Correct!")'),
            md("""\
## Exercise 3: random, and why seeds matter

1. Import `random`. Use `random.choice` to pick one market from `markets`
   and store it in `pick`. Run the cell a few times: the pick changes.
2. Now add `random.seed(42)` on the line **before** `random.choice` and run
   it a few times. What happens? Machine learning code sets a seed like this
   so that results can be repeated."""),
            code('markets = ["Lilongwe", "Blantyre", "Mzuzu", "Zomba", "Mangochi"]\n# Your code here\n'),
            code('# Check\nassert pick in markets\nprint("Correct!")'),
            md("""\
## Exercise 4: dates

Maize was planted on 25 November 2024 and harvested on 30 March 2025.
Import `date` from the `datetime` module, make the two dates, and store the
number of days between them in `days`.

Hint: subtracting one date from another gives a `timedelta`, which has a
`.days` attribute."""),
            code("# Your code here\n"),
            code('# Check\nassert days == 125\nprint("Correct!")'),
            md("""\
## Exercise 5: fix the imports

Each of these cells fails. Read the error, then fix the cell so it runs.
Don't change the last line of each cell."""),
            code("# Your code here\nfrom math import sqrt\nside = math.sqrt(16)"),
            code("# Your code here\nimport statistics as st\nmiddle = statistics.median([3, 1, 2])"),
            code('# Check\nassert side == 4.0\nassert middle == 2\nprint("Correct!")'),
            md("""\
## Exercise 6: read the documentation

The `statistics` module has a function called `mode`. Run `help(st.mode)`
(or type `st.mode?` in a cell) to find out what it does. Then use it to store
the most common crop in `crops` in `most_common`."""),
            code('crops = ["maize", "beans", "maize", "rice", "maize", "beans"]\n# Your code here\n'),
            code('# Check\nassert most_common == "maize"\nprint("Correct!")'),
        ],
    )


MARKETS_TXT = "Lilongwe\nBlantyre  \nMzuzu\n\nZomba\nMangochi\n"

MAIZE_CSV = """\
market,month,price_mwk_per_kg
"Lilongwe, Area 25",2025-01,955
Lilongwe Central,2025-01,940
Blantyre,2025-01,1010
Mzuzu,2025-01,870
Zomba,2025-01,925
"Mangochi, Boma",2025-01,980
"""


def reading_and_writing_files():
    setup = (
        "# Run this cell first. It creates two small files for the exercises.\n"
        "# (In the project you'll get a real file to work with.)\n"
        f"with open(\"markets.txt\", \"w\") as f:\n    f.write({MARKETS_TXT!r})\n\n"
        f"with open(\"maize-prices.csv\", \"w\") as f:\n    f.write({MAIZE_CSV!r})\n\n"
        'print("Created markets.txt and maize-prices.csv. Open the Files panel (folder icon, left) to see them.")'
    )
    write(
        "reading-and-writing-files.ipynb",
        [
            md(HEADER.format(title="Practice: Reading and writing files")),
            code(setup),
            md("""\
## Exercise 1: read a file line by line

`markets.txt` has one market per line. Read it with `with open(...)` and
build a list `markets` with each name **stripped** of spaces and the newline
at the end. Skip blank lines: there's one in the middle of the file.

Hint: `line.strip()` removes spaces and `\\n` from both ends, and an empty
string counts as false in an `if`."""),
            code("# Your code here\n"),
            code('# Check\nassert markets == ["Lilongwe", "Blantyre", "Mzuzu", "Zomba", "Mangochi"], markets\nprint("Correct!")'),
            md("""\
## Exercise 2: write a file

Write a file called `notes.txt` that contains exactly these two lines:

```
Maize is cheapest after harvest.
Prices rise in the lean season.
```

Remember that `write` doesn't add a newline for you."""),
            code("# Your code here\n"),
            code('# Check\nwith open("notes.txt") as f:\n    text = f.read()\nassert text == "Maize is cheapest after harvest.\\nPrices rise in the lean season.\\n", repr(text)\nprint("Correct!")'),
            md("""\
## Exercise 3: append, don't overwrite

Add a third line, `Beans swing less than maize.`, to the end of `notes.txt`
**without** losing the first two. Which mode do you need?"""),
            code("# Your code here\n"),
            code('# Check\nwith open("notes.txt") as f:\n    lines = f.read().splitlines()\nassert lines == ["Maize is cheapest after harvest.", "Prices rise in the lean season.", "Beans swing less than maize."], lines\nprint("Correct!")'),
            md("""\
## Exercise 4: why not just split on commas?

Run this cell. It reads the CSV file by splitting each line on commas.
Look at the second line of output: how many parts did the first market's
row split into, and why?"""),
            code('with open("maize-prices.csv") as f:\n    for line in f:\n        print(line.strip().split(","))'),
            md("""\
## Exercise 5: read a CSV properly

Use `csv.DictReader` to read `maize-prices.csv` into a list of dictionaries
called `rows`. Then store the average price, as a float, in `average_price`.

The prices come out of the file as strings. You know what to do about that."""),
            code("import csv\n\n# Your code here\n"),
            code('# Check\nassert len(rows) == 6\nassert rows[0]["market"] == "Lilongwe, Area 25"\nassert round(average_price, 2) == 946.67\nprint("Correct!")'),
            md("""\
## Exercise 6: write a CSV

Use `csv.DictWriter` to write `expensive.csv`, containing only the rows from
exercise 5 with a price **above 950**, with the same three columns and a
header row. Then download it from the Files panel and open it in a
spreadsheet to check it."""),
            code("# Your code here\n"),
            code('# Check\nwith open("expensive.csv") as f:\n    check = list(csv.DictReader(f))\nassert [r["market"] for r in check] == ["Lilongwe, Area 25", "Blantyre", "Mangochi, Boma"], check\nprint("Correct!")'),
        ],
    )


def errors_and_messy_data():
    write(
        "errors-and-messy-data.ipynb",
        [
            md(HEADER.format(title="Practice: Errors and messy data")),
            md("""\
## Exercise 1: read the traceback, fix the bug

Each cell below fails. Run it, read the **last line** of the error first,
then the line it points to. Fix the cell so it runs."""),
            code('# Your code here\nmarkt = "Lilongwe"\nmarket = markt\nprint(markett)'),
            code('# Your code here\nprice = "520"\ntotal = price + 30'),
            code('# Your code here\nprices = {"Lilongwe": 520, "Blantyre": 545}\nblantyre_price = prices["blantyre"]'),
            code("# Your code here\nprices = [450, 480, 520]\nlast = prices[3]"),
            code('# Check\nassert market == "Lilongwe"\nassert total == 550\nassert blantyre_price == 545\nassert last == 520\nprint("Correct!")'),
            md("""\
## Exercise 2: try and except

Write a function `to_number(text)` that returns `text` as a float, or `None`
if it can't be converted. Use `try` and `except ValueError`, not a list of
special cases."""),
            code("# Your code here\n"),
            code('# Check\nassert to_number("12.5") == 12.5\nassert to_number(" 7 ") == 7.0\nassert to_number("abc") is None\nassert to_number("") is None\nprint("Correct!")'),
            md("""\
## Exercise 3: tidy names

Write `clean_name(text)` that removes spaces from both ends and puts the name
in title case, so `"  nkhata bay "` becomes `"Nkhata Bay"`."""),
            code("# Your code here\n"),
            code('# Check\nassert clean_name("  nkhata bay ") == "Nkhata Bay"\nassert clean_name("BLANTYRE") == "Blantyre"\nassert clean_name("Mzuzu") == "Mzuzu"\nprint("Correct!")'),
            md("""\
## Exercise 4: clean a messy price

Prices were typed in by hand. Write `clean_price(text)` that returns an `int`
number of kwacha, or `None` if the price is missing. It must handle all of
these:

| Raw | Clean |
| --- | --- |
| `"MK 1,200"` | `1200` |
| `"MK450"` | `450` |
| `" 520 "` | `520` |
| `"mk 980"` | `980` |
| `"1,050"` | `1050` |
| `"n/a"` | `None` |
| `""` | `None` |

Here the comma separates thousands. In other data, like the rainfall
project, a comma is a decimal point. Always look at your data before you
decide what a comma means."""),
            code("# Your code here\n"),
            code('# Check\nraw = ["MK 1,200", "MK450", " 520 ", "mk 980", "1,050", "n/a", ""]\nassert [clean_price(r) for r in raw] == [1200, 450, 520, 980, 1050, None, None]\nprint("Correct!")'),
            md("""\
## Exercise 5: use your function on a column

Use `clean_price` on every value in `raw_prices`. Store how many are missing
in `missing`, and the total of the prices that aren't missing in `total`."""),
            code('raw_prices = ["MK 1,200", "MK450", "n/a", " 520 ", "", "1,050", "mk 980"]\n# Your code here\n'),
            code('# Check\nassert missing == 2\nassert total == 4200\nprint("Correct!")'),
        ],
    )


def rainfall_records():
    data = rainfall_csv()
    setup = (
        "# Run this cell first. It saves the season's raw station log as rainfall-raw.csv.\n"
        "# After that, treat it like any file you were given: open it and read it.\n"
        f"DATA = '''{data}'''\n\n"
        'with open("rainfall-raw.csv", "w") as f:\n    f.write(DATA)\n\n'
        'print("Saved rainfall-raw.csv")'
    )
    write(
        "rainfall-records.ipynb",
        [
            md(HEADER.format(title="Project: Cleaning rainfall records")),
            md("""\
## The data

Daily rainfall from **five weather stations** (Lilongwe, Blantyre, Mzuzu,
Karonga and Nsanje) for the 2024/25 rainy season, **1 December 2024 to
28 February 2025**: 90 days per station.

**These numbers are made up for practice.** They look plausible, but they are
not real observations. Don't quote them.

The file has three columns: `station`, `date` and `rainfall_mm`. It is messy
in the ways real station logs are. The cleaning rules:

- **Station names** should be tidy: no spaces at either end, title case
  (`"Lilongwe"`).
- **Dates** are written either as `2025-01-03` (year-month-day) or as
  `03/01/2025` (**day/month/year**, so that one is 3 January).
- **Rainfall** is written as a number (`12.5`), with a comma as the decimal
  point (`12,5`), or with units (`12.5mm` or `12.5 mm`). All of those mean
  12.5 mm.
- `trace` means a tiny amount, too small to measure. Count it as `0.0`.
- An empty value, `N/A` or `-999` means **missing**: nobody recorded it.
  Missing is **not** the same as zero. Store it as `None`."""),
            code(setup),
            md("""\
## Requirement 1: read the file

Read `rainfall-raw.csv` with the `csv` module into a list of dictionaries
called `raw_rows`. Print how many rows there are and the first five."""),
            code("# Your code here\n"),
            md("""\
## Requirement 2: clean the station names

Write `clean_station(text)`. Use it to print the set of distinct station
names before and after cleaning (`set()` keeps one of each value). After
cleaning there should be exactly five."""),
            code("# Your code here\n"),
            md("""\
## Requirement 3: clean the rainfall values

Write `clean_rainfall(text)` that follows the rules above and returns a
float, or `None` for missing values. Then run the check cell."""),
            code("# Your code here\n"),
            code('# Check\nassert clean_rainfall("12.5") == 12.5\nassert clean_rainfall("12,5") == 12.5\nassert clean_rainfall("3.0mm") == 3.0\nassert clean_rainfall("3.0 mm") == 3.0\nassert clean_rainfall("0") == 0.0\nassert clean_rainfall("trace") == 0.0\nassert clean_rainfall("") is None\nassert clean_rainfall("N/A") is None\nassert clean_rainfall("-999") is None\nprint("Correct!")'),
            md("""\
## Requirement 4: parse the dates

Write `parse_date(text)` that returns a `datetime.date` for **both** date
formats. Try one format with `datetime.strptime`, and if that raises a
`ValueError`, try the other."""),
            code("# Your code here\n"),
            code('# Check\nfrom datetime import date\nassert parse_date("2025-01-03") == date(2025, 1, 3)\nassert parse_date("03/01/2025") == date(2025, 1, 3)\nassert parse_date("28/02/2025") == date(2025, 2, 28)\nprint("Correct!")'),
            md("""\
## Requirement 5: build the clean data

Use your three functions to build `clean_rows`: one dictionary per row with
a clean `station`, a `date` (a `datetime.date`) and `rainfall_mm` (a float
or `None`). Print how many rainfall values are missing in total."""),
            code("# Your code here\n"),
            md("""\
## Requirement 6: summarise each station

For each station, work out:

- the **total** rainfall for the season (ignoring missing days),
- the number of **rainy days** (1.0 mm or more),
- the **wettest day**: its date and amount,
- the number of **missing** days,
- the **wettest month** (December, January or February), by total rainfall.

Print one tidy line per station, with rainfall to 1 decimal place. Use the
`statistics` module for anything it makes easier."""),
            code("# Your code here\n"),
            md("""\
## Requirement 7: save your work

Write two files with `csv.DictWriter`:

1. `rainfall-clean.csv`, with columns `station`, `date` (as `2025-01-03`) and
   `rainfall_mm`. Leave missing values empty.
2. `station-summary.csv`, with one row per station and a column for each
   number from requirement 6.

Download both from the Files panel and open them in a spreadsheet."""),
            code("# Your code here\n"),
            md("""\
## Requirement 8: what did you find?

Double-click this cell and write 3 to 5 sentences. Which station was wettest,
and which driest? How much data was missing? Why would treating missing
values as zero have been a mistake?

Write here."""),
            md("""\
## Extra credit

- Find each station's longest **dry spell**: the most days in a row with less
  than 1.0 mm. (Treat a missing day as breaking the spell.)
- Print a text chart of weekly rainfall for one station, such as
  `"#" * round(total / 5)` for each week.
- Make `clean_rainfall` raise a `ValueError` with a helpful message for any
  value it doesn't recognise, instead of guessing."""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom. Remember that files in Colab's Files panel are
deleted when the session ends, so download anything you want to keep."""),
        ],
    )


def rainfall_truth() -> dict:
    """Apply the cleaning rules, for the numbers quoted in the lesson."""
    from datetime import datetime

    rows = list(csv.DictReader(io.StringIO(rainfall_csv())))

    def clean(v):
        t = v.strip().lower()
        if t in ("", "n/a", "-999"):
            return None
        if t == "trace":
            return 0.0
        return float(t.replace("mm", "").strip().replace(",", "."))

    def parse(t):
        try:
            return datetime.strptime(t, "%Y-%m-%d").date()
        except ValueError:
            return datetime.strptime(t, "%d/%m/%Y").date()

    out = {"rows": len(rows), "stations_raw": len({r["station"] for r in rows}), "missing": 0, "by_station": {}}
    for r in rows:
        st = r["station"].strip().title()
        mm = clean(r["rainfall_mm"])
        d = parse(r["date"])
        s = out["by_station"].setdefault(st, {"total": 0.0, "rainy": 0, "missing": 0, "wettest": (None, -1), "months": {}})
        if mm is None:
            s["missing"] += 1
            out["missing"] += 1
            continue
        s["total"] += mm
        s["months"][d.month] = s["months"].get(d.month, 0.0) + mm
        if mm >= 1.0:
            s["rainy"] += 1
        if mm > s["wettest"][1]:
            s["wettest"] = (d, mm)
    return out


def build():
    importing_libraries()
    reading_and_writing_files()
    errors_and_messy_data()
    rainfall_records()
    write_data("rainfall-practice-raw.csv", rainfall_csv())


if __name__ == "__main__":
    import json

    print(json.dumps(rainfall_truth(), indent=1, default=str))
