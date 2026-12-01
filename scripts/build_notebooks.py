"""Generate the course's Colab notebooks and practice data.

Run from the repository root:

    python3 scripts/build_notebooks.py

Writes public/notebooks/*.ipynb and public/data/malawi-market-prices-practice.csv.
Edit the notebook text here, not in the .ipynb files, so changes are
reviewable and the notebooks stay valid JSON.
"""

import csv
import io
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NB_DIR = ROOT / "public" / "notebooks"
DATA_DIR = ROOT / "public" / "data"


# ---------------------------------------------------------------- helpers


def _lines(text: str) -> list[str]:
    text = text.strip("\n")
    parts = text.split("\n")
    return [p + "\n" for p in parts[:-1]] + [parts[-1]]


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": _lines(text)}


def code(text: str = "") -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": _lines(text) if text else [],
    }


def notebook(cells: list[dict]) -> dict:
    return {
        "cells": cells,
        "metadata": {
            "colab": {"provenance": []},
            "kernelspec": {"display_name": "Python 3", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 0,
    }


def write(name: str, cells: list[dict]) -> None:
    NB_DIR.mkdir(parents=True, exist_ok=True)
    path = NB_DIR / name
    path.write_text(json.dumps(notebook(cells), indent=1, ensure_ascii=False) + "\n")
    print(f"wrote {path.relative_to(ROOT)}")


HEADER = """\
# {title}

**Zindi Malawi: Getting Started in ML**

Before you start: make sure this notebook is saved in your Google Drive
(if you see a **Copy to Drive** button at the top, click it).
Run cells with **Shift + Enter**.
"""


# ---------------------------------------------------------------- practice data
#
# Synthetic, made-up prices for practice. They follow a believable pattern
# (prices rise in the lean season before harvest and fall after it) but they
# are NOT real market data. Real data: WFP food prices for Malawi on HDX.

MARKETS = ["Lilongwe", "Blantyre", "Mzuzu", "Zomba", "Mangochi"]
CROPS = {"maize": 780, "rice": 2600, "beans": 3100}  # base MWK per kg
MARKET_FACTOR = {"Lilongwe": 1.00, "Blantyre": 1.06, "Mzuzu": 0.93, "Zomba": 0.98, "Mangochi": 1.03}
# Lean season (Nov-Feb) high, harvest (Apr-Jun) low. Maize swings the most.
SEASON = [1.22, 1.30, 1.18, 0.95, 0.82, 0.80, 0.86, 0.92, 0.98, 1.05, 1.12, 1.18]
SWING = {"maize": 1.0, "rice": 0.35, "beans": 0.5}
MISSING = {("Mzuzu", "rice", 3), ("Mangochi", "maize", 7), ("Zomba", "beans", 11), ("Mzuzu", "maize", 2)}


def practice_rows() -> list[dict]:
    rng = random.Random(2025)
    rows = []
    for market in MARKETS:
        for crop, base in CROPS.items():
            for m in range(12):
                season = 1 + (SEASON[m] - 1) * SWING[crop]
                noise = rng.uniform(0.97, 1.03)
                price = round(base * MARKET_FACTOR[market] * season * noise / 5) * 5
                missing = (market, crop, m + 1) in MISSING
                rows.append(
                    {
                        "market": market,
                        "crop": crop,
                        "month": f"2025-{m + 1:02d}",
                        "price_mwk_per_kg": "" if missing else str(price),
                    }
                )
    return rows


def practice_csv() -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=["market", "crop", "month", "price_mwk_per_kg"], lineterminator="\n")
    w.writeheader()
    w.writerows(practice_rows())
    return buf.getvalue()


# ---------------------------------------------------------------- notebooks


def learning_setup():
    write(
        "learning-setup.ipynb",
        [
            md(HEADER.format(title="Project: Your learning setup")),
            md("""\
## 1. Run your first cell

Click the code cell below, then press **Shift + Enter** (or click the play
button on its left). The output appears underneath."""),
            code('print("Hello from Colab! My learning setup is working.")'),
            md("""\
## 2. Check your Python version

This shows which version of Python Colab is running. Any 3.x version is fine."""),
            code("import sys\nprint(sys.version)"),
            md("""\
## 3. Your learning plan

Double-click this text cell to edit it. Replace each line that starts with
*Write here* with your answer, then press **Shift + Enter** to show it nicely.

**Why I'm doing this course:**
Write here.

**When I'll study (days, times, how long):**
Write here.

**Where I'll study, and my plan for days with no electricity or data:**
Write here.

**Who I'll tell about my plan:**
Write here."""),
            md("""\
## 4. Done?

- Move this notebook into a Google Drive folder called **Zindi Malawi ML**.
- Go back to the project page and work through the checklist."""),
        ],
    )


def your_first_notebook():
    write(
        "your-first-notebook.ipynb",
        [
            md(HEADER.format(title="Practice: Your first notebook")),
            md("""\
## Exercise 1: run a cell

Run the cell below. Then change the text inside the quotes to greet someone
in your own language, and run it again."""),
            code('print("Moni!")'),
            md("""\
## Exercise 2: arithmetic

Python can be used as a calculator. Run this cell, then add a line of your own
that works out 1250 multiplied by 4."""),
            code("print(2 + 3)\nprint(10 - 4)"),
            md("""\
## Exercise 3: run order

The three cells below are the same as the diagram in the lesson.

1. Run cell **B** first. Read the error. What does the last line say?
2. Run **A**, then **B**. What prints?
3. Run **C**, then **B** again. What prints now, and why?

Look at the numbers in the square brackets beside each cell as you go."""),
            code('# Cell A\ncrop = "maize"'),
            code("# Cell B\nprint(crop)"),
            code('# Cell C\ncrop = "beans"'),
            md("""\
Write your answers to the three questions here (double-click to edit):

1.
2.
3."""),
            md("""\
## Exercise 4: a text cell of your own

Add a new **text** cell below this one (hover between cells and click
**+ Text**). In it, write:

- a heading (start the line with `## `),
- a bullet list of three things you want to build with machine learning,
- one word in **bold** (wrap it in `**double stars**`)."""),
            md("""\
## Exercise 5: restart and run all

Choose **Runtime → Restart session and run all**. Cell B now prints
`beans`: the cells ran top to bottom, and C ran last. This is the reliable
way to check a notebook works."""),
        ],
    )


def variables_and_types():
    write(
        "variables-and-types.ipynb",
        [
            md(HEADER.format(title="Practice: Variables, types and operators")),
            md("""\
Each exercise has an empty cell for your code, and some have a **check cell**
after it. Run the check cell: if nothing happens, you got it right. If you
see an `AssertionError`, read the message and try again."""),
            md("""\
## Exercise 1: variables

A trader buys 40 kg of beans at 3100 kwacha per kg.
Create variables `kg` and `price_per_kg`, then a variable `cost` that
multiplies them. Print `cost`."""),
            code("# Your code here\n"),
            code('# Check\nassert cost == 124000, "cost should be kg times price_per_kg"\nprint("Correct!")'),
            md("""\
## Exercise 2: types

Before running it, predict the type of each value. Then run the cell to check."""),
            code('print(type(3100))\nprint(type(3100.0))\nprint(type("3100"))\nprint(type(3100 > 3000))'),
            md("""\
## Exercise 3: operators

There are 50 bags of maize. A lorry carries 12 bags per trip.

- How many **full** trips can it make? Store it in `full_trips`.
- How many bags are left over after those trips? Store it in `left_over`.

Hint: `//` and `%`."""),
            code("# Your code here\n"),
            code('# Check\nassert full_trips == 4, "50 // 12 gives the number of full trips"\nassert left_over == 2, "50 % 12 gives the remainder"\nprint("Correct!")'),
            md("""\
## Exercise 4: converting types

Data often arrives as text. Convert `price_text` to a number, add 30 to it,
and store the result in `new_price`."""),
            code('price_text = "520"\n# Your code here\n'),
            code('# Check\nassert new_price == 550, "convert price_text with int() before adding"\nprint("Correct!")'),
            md("""\
## Exercise 5: the same mistake on purpose

Run the cell below and read the error. Then fix the code so it prints 550."""),
            code('price_text = "520"\nprint(price_text + 30)'),
            md("""\
## Exercise 6: f-strings

Using the variables below, print exactly:

`Lilongwe maize: 483.33 kwacha per kg`"""),
            code('market = "Lilongwe"\ncrop = "maize"\naverage = 1450 / 3\n# Your code here\n'),
        ],
    )


def control_flow():
    write(
        "control-flow.ipynb",
        [
            md(HEADER.format(title="Practice: Making decisions and repeating work")),
            md("""\
## Exercise 1: if, elif, else

Write code that sets `label` based on `price`:

- `"high"` if the price is 600 or more,
- `"normal"` if it's 400 or more,
- `"low"` otherwise.

Test it by changing `price` to 650, 450 and 300."""),
            code("price = 450\n# Your code here\n\nprint(label)"),
            md("""\
## Exercise 2: combining conditions

A market report should say `"Lean season warning"` when the month is
`"January"` **or** `"February"`, **and** the price is above 700.
Write the `if` statement."""),
            code('month = "February"\nprice = 760\n# Your code here\n'),
            md("""\
## Exercise 3: range

Use a `for` loop and `range()` to print the months 1 to 12, one per line,
like `Month 1`, `Month 2`, and so on."""),
            code("# Your code here\n"),
            md("""\
## Exercise 4: an accumulator

Use a loop (not `sum()`) to add up these prices into a variable `total`."""),
            code("prices = [610, 590, 575, 540, 505]\n# Your code here\n\nprint(total)"),
            code('# Check\nassert total == 2820, "start total at 0 and add each price inside the loop"\nprint("Correct!")'),
            md("""\
## Exercise 5: counting with a condition

Count how many of the prices are **below 560** and store it in `cheap_months`."""),
            code("prices = [610, 590, 575, 540, 505]\n# Your code here\n"),
            code('# Check\nassert cheap_months == 2, "540 and 505 are below 560"\nprint("Correct!")'),
            md("""\
## Exercise 6: finding the biggest value

Without using `max()`, find the highest price with a loop and store it in
`highest`.

Hint: start `highest` at the first price, then compare each price with it."""),
            code("prices = [480, 520, 610, 455, 590]\n# Your code here\n"),
            code('# Check\nassert highest == 610\nprint("Correct!")'),
        ],
    )


def lists_dicts_functions():
    write(
        "lists-dicts-functions.ipynb",
        [
            md(HEADER.format(title="Practice: Lists, dictionaries and functions")),
            md("""\
## Exercise 1: indexing and slicing

Using `prices`, store:

- the first price in `first`,
- the last price in `last` (use a negative index),
- the 2nd, 3rd and 4th prices, as a list, in `middle`."""),
            code("prices = [450, 480, 520, 610, 590, 575]\n# Your code here\n"),
            code('# Check\nassert first == 450\nassert last == 575\nassert middle == [480, 520, 610]\nprint("Correct!")'),
            md("""\
## Exercise 2: changing a list

Add the price 560 to the end of `prices`, then change the first price to
455. Print the list and its length."""),
            code("prices = [450, 480, 520]\n# Your code here\n"),
            md("""\
## Exercise 3: built-ins

Store the average of `prices` in `average`, and the difference between the
highest and lowest price in `price_range`."""),
            code("prices = [450, 480, 520, 610, 590]\n# Your code here\n"),
            code('# Check\nassert average == 530.0\nassert price_range == 160\nprint("Correct!")'),
            md("""\
## Exercise 4: dictionaries

1. Print the price for Mzuzu.
2. Add Zomba with a price of 505.
3. Loop over the dictionary and print each market and its price on one line,
   like `Lilongwe: 520`."""),
            code('maize_price = {"Lilongwe": 520, "Blantyre": 545, "Mzuzu": 480}\n# Your code here\n'),
            md("""\
## Exercise 5: your first function

Write a function `price_change(old, new)` that **returns** the percentage
change from `old` to `new`. For example, from 500 to 550 is a change of 10.0."""),
            code("# Your code here\n"),
            code('# Check\nassert price_change(500, 550) == 10.0\nassert price_change(600, 450) == -25.0\nprint("Correct!")'),
            md("""\
## Exercise 6: putting it together

`prices_by_market` holds three months of maize prices per market. Using your
own `average` function (write it, don't use a library), print each market's
average price to 2 decimal places, like `Lilongwe: 483.33`."""),
            code('prices_by_market = {\n    "Lilongwe": [450, 480, 520],\n    "Blantyre": [470, 505, 545],\n    "Mzuzu": [430, 455, 500],\n}\n\n# Your code here\n'),
        ],
    )


def malawi_market_prices():
    data = practice_csv()
    loader = (
        "# Run this cell first. It loads the practice data into a list called rows.\n"
        "# You don't need to understand this cell yet: reading files is covered in a later section.\n"
        "import csv\nimport io\n\n"
        f"DATA = '''{data}'''\n\n"
        "rows = list(csv.DictReader(io.StringIO(DATA)))\n"
        'print(len(rows), "rows loaded")\n'
        "print(rows[0])"
    )
    write(
        "malawi-market-prices.ipynb",
        [
            md(HEADER.format(title="Project: Malawi market prices")),
            md(
                "## The data\n\n"
                "Monthly prices for **maize, rice and beans** in **Lilongwe, Blantyre, Mzuzu,\n"
                "Zomba and Mangochi** for 2025, in kwacha per kg.\n\n"
                "**These numbers are made up for practice.** They follow a believable pattern,\n"
                "but they are not real market prices. Don't quote them.\n\n"
                "Each row is a dictionary like this:\n\n"
                f"```python\n{json.dumps(practice_rows()[0])}\n```\n\n"
                "Notice that the price is a **string**, and that a few months have no price\n"
                'recorded at all (an empty string `""`).'
            ),
            code(loader),
            md("""\
## Requirement 1: clean the data

Make a new list, `clean_rows`, containing only rows that have a price, with
the price converted to an `int`. Print how many rows you kept and how many
you skipped."""),
            code("# Your code here\n"),
            md("""\
## Requirement 2: an average function

Write a function `average(numbers)` that returns the average of a list of
numbers. Don't use any library."""),
            code("# Your code here\n"),
            md("""\
## Requirement 3: maize by market

For **maize**, work out each market's average price over the year. Print the
markets from cheapest to most expensive, with prices to 2 decimal places."""),
            code("# Your code here\n"),
            md("""\
## Requirement 4: Lilongwe's best and worst months

For **maize in Lilongwe**, find the month with the highest price and the
month with the lowest price. Print both months and prices."""),
            code("# Your code here\n"),
            md("""\
## Requirement 5: the seasonal swing

For **each crop**, work out the average price across all markets for each
month. Then find how much more expensive the dearest month is than the
cheapest month, as a percentage. Which crop's price swings the most during
the year?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 6: what did you find?

Double-click this cell and write 3 to 5 sentences for a farmer or trader.
What patterns did you find? When is the best time to buy maize? To sell it?

Write here."""),
            md("""\
## Extra credit

- Which market's maize price changed the most between January and December? Did it go up or down?
- Print a simple bar chart of Lilongwe's maize price per month using text,
  for example `"#" * (price // 50)`.
- Write a function `summary(crop, market)` that prints the average, cheapest
  month and dearest month for any crop and market."""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def main():
    learning_setup()
    your_first_notebook()
    variables_and_types()
    control_flow()
    lists_dicts_functions()
    malawi_market_prices()

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = DATA_DIR / "malawi-market-prices-practice.csv"
    csv_path.write_text(practice_csv())
    print(f"wrote {csv_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
