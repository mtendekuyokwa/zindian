"""Notebooks and practice data for Working with Data > NumPy.

This script runs without NumPy installed: the leaf images are generated in
plain Python and embedded in the project notebook as hex text.
"""

import math
import random
import struct
import zlib

from nbkit import HEADER, ROOT, code, md, write

# The 4 x 6 grid of maize prices (MWK per kg, January to June) used in the
# lessons and notebooks. Made up, in the same pattern as the market prices
# project. Keep in sync with app/components/viz/numpyData.ts.
MARKETS = ["Lilongwe", "Blantyre", "Mzuzu", "Zomba"]
GRID = [
    [955, 1025, 920, 780, 650, 620],
    [1010, 1080, 975, 830, 690, 655],
    [870, 945, 860, 720, 600, 575],
    [925, 1000, 905, 760, 640, 610],
]
GRID_CODE = (
    "import numpy as np\n\n"
    f"markets = {MARKETS!r}\n"
    'months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]\n'
    "prices = np.array([\n"
    + "".join(f"    {row!r},  # {m}\n" for m, row in zip(MARKETS, GRID))
    + "])"
)


# ---------------------------------------------------------------- leaf images
#
# Synthetic 64 x 64 greyscale photos of a leaf on a pale background, with
# dark disease spots. SYNTHETIC: drawn with geometry and random noise, not
# photographed. Brightness ranges never overlap, so fixed thresholds work:
#   background 215-245, leaf 105-170, spots 30-70.

SIZE = 64
BACKGROUND_ABOVE = 200
SPOTS_BELOW = 80

LEAVES = {
    # name: (seed, rotation in degrees, spots as (row, col, radius))
    "leaf_a": (11, 35, [(24, 26, 2.6), (37, 40, 2.2), (30, 33, 1.8)]),
    "leaf_b": (29, -30, [(22, 38, 3.8), (31, 30, 4.4), (40, 24, 3.2), (27, 22, 2.6), (37, 36, 3.4), (45, 19, 2.4), (19, 44, 2.2)]),
}


def _in_leaf(r: float, c: float, angle: float) -> bool:
    y, x = r - 32, c - 32
    t = math.radians(angle)
    u = x * math.cos(t) + y * math.sin(t)
    v = -x * math.sin(t) + y * math.cos(t)
    return (u / 27) ** 2 + (v / 13.5) ** 2 <= 1


def leaf_pixels(name: str) -> list[list[int]]:
    seed, angle, spots = LEAVES[name]
    rng = random.Random(seed)
    img = []
    for r in range(SIZE):
        row = []
        for c in range(SIZE):
            if not _in_leaf(r, c, angle):
                value = rng.randint(215, 245)
            elif any((r - sr) ** 2 + (c - sc) ** 2 <= rad**2 for sr, sc, rad in spots):
                value = rng.randint(30, 70)
            else:
                # A lighter vein along the middle of the leaf.
                y, x = r - 32, c - 32
                t = math.radians(angle)
                v = -x * math.sin(t) + y * math.cos(t)
                value = rng.randint(150, 170) if abs(v) < 1.0 else rng.randint(105, 140)
            row.append(value)
        img.append(row)
    return img


def leaf_hex(name: str) -> str:
    return bytes(v for row in leaf_pixels(name) for v in row).hex()


def write_leaf_png(name: str) -> None:
    """A greyscale PNG of the leaf for the lesson page (no image library needed)."""
    px = leaf_pixels(name)
    raw = b"".join(b"\x00" + bytes(row) for row in px)

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 0, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )
    out = ROOT / "public" / "images" / f"{name.replace('_', '-')}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(png)
    print(f"wrote {out.relative_to(ROOT)}")


def leaf_truth() -> dict:
    out = {}
    for name in LEAVES:
        px = [v for row in leaf_pixels(name) for v in row]
        background = sum(v > BACKGROUND_ABOVE for v in px)
        spots = sum(v < SPOTS_BELOW for v in px)
        leaf = len(px) - background
        out[name] = {
            "min": min(px),
            "max": max(px),
            "mean": round(sum(px) / len(px), 2),
            "background": background,
            "leaf": leaf,
            "spots": spots,
            "percent": round(spots / leaf * 100, 1),
            "centre": leaf_pixels(name)[32][32],
        }
    return out


# ---------------------------------------------------------------- lesson notebooks


def numpy_arrays():
    write(
        "numpy-arrays.ipynb",
        [
            md(HEADER.format(title="Practice: NumPy arrays")),
            code("import numpy as np"),
            md("""\
## Exercise 1: your first array

Make an array called `prices` from the list `[450, 480, 520, 610, 590]`.
Print its `shape`, `size` and `dtype`."""),
            code("# Your code here\n"),
            code('# Check\nassert isinstance(prices, np.ndarray)\nassert prices.shape == (5,)\nassert prices.dtype.kind == "i"  # "i" means a kind of integer\nprint("Correct!")'),
            md("""\
## Exercise 2: making arrays without typing every value

1. `months`: the numbers 1 to 12, using `np.arange`.
2. `totals`: five zeros, using `np.zeros`.
3. `steps`: five evenly spaced numbers from 0 to 1, using `np.linspace`."""),
            code("# Your code here\n"),
            code('# Check\nassert months.tolist() == list(range(1, 13))\nassert totals.tolist() == [0, 0, 0, 0, 0]\nassert steps.tolist() == [0, 0.25, 0.5, 0.75, 1]\nprint("Correct!")'),
            md("""\
## Exercise 3: arithmetic on the whole array

Convert `prices` from kwacha to US dollars, assuming 1 dollar = 1,750 kwacha
(a round number for this exercise, not today's rate). Round to 2 decimal
places with `np.round` and store the result in `prices_usd`. Don't write a
loop."""),
            code("prices = np.array([450, 480, 520, 610, 590])\n# Your code here\n"),
            code('# Check\nassert np.allclose(prices_usd, [0.26, 0.27, 0.30, 0.35, 0.34])\nprint("Correct!")'),
            md("""\
## Exercise 4: change from month to month

Use `np.diff` to store how much the price changed from each month to the
next in `changes`. Then store the biggest single rise in `biggest_rise`."""),
            code("prices = np.array([450, 480, 520, 610, 590])\n# Your code here\n"),
            code('# Check\nassert changes.tolist() == [30, 40, 90, -20]\nassert biggest_rise == 90\nprint("Correct!")'),
            md("""\
## Exercise 5: one type per array

Run the first cell and look at the `dtype`. One value was text, so NumPy
made **every** value text. Then convert `mixed` to integers with `.astype`
and store the result in `fixed`."""),
            code('mixed = np.array([1, 2, "3"])\nprint(mixed, mixed.dtype)'),
            code("# Your code here\n"),
            code('# Check\nassert fixed.dtype.kind == "i"\nassert fixed.sum() == 6\nprint("Correct!")'),
            md("""\
## Exercise 6: how much faster?

Run this cell. It adds up a million numbers twice: once with a Python loop
over a list, once with NumPy. Nothing to write here; just look at the times.
(They vary from run to run and computer to computer.)"""),
            code("""\
import time

numbers = list(range(1_000_000))
array = np.arange(1_000_000)

start = time.perf_counter()
total = 0
for n in numbers:
    total = total + n
loop_time = time.perf_counter() - start

start = time.perf_counter()
total = array.sum()
numpy_time = time.perf_counter() - start

print(f"Loop:  {loop_time * 1000:.1f} ms")
print(f"NumPy: {numpy_time * 1000:.1f} ms")
print(f"NumPy was about {loop_time / numpy_time:.0f} times faster")"""),
        ],
    )


def indexing_and_filtering():
    write(
        "indexing-and-filtering-arrays.ipynb",
        [
            md(HEADER.format(title="Practice: Indexing and filtering arrays")),
            md("Run this cell first. `prices` has one **row per market** and one **column per month**, January to June."),
            code(GRID_CODE + "\n\nprint(prices.shape)"),
            md("""\
## Exercise 1: rows, columns and single values

Store:

- Blantyre's six prices (a whole row) in `blantyre`,
- every market's March price (a whole column) in `march`,
- Mzuzu's February price (one value) in `mzuzu_feb`."""),
            code("# Your code here\n"),
            code('# Check\nassert blantyre.tolist() == [1010, 1080, 975, 830, 690, 655]\nassert march.tolist() == [920, 975, 860, 905]\nassert mzuzu_feb == 945\nprint("Correct!")'),
            md("""\
## Exercise 2: slices in two dimensions

Store January to March (the first three months) for every market in
`first_quarter`, and Lilongwe and Blantyre's April to June prices in
`south_late`."""),
            code("# Your code here\n"),
            code('# Check\nassert first_quarter.shape == (4, 3)\nassert south_late.tolist() == [[780, 650, 620], [830, 690, 655]]\nprint("Correct!")'),
            md("""\
## Exercise 3: a boolean mask

Make a mask, `expensive`, that is `True` where the price is **above 1000**.
Then store how many prices are above 1000 in `count`.

Hint: `True` counts as 1 when you add things up."""),
            code("# Your code here\n"),
            code('# Check\nassert expensive.dtype == bool and expensive.shape == (4, 6)\nassert count == 3\nprint("Correct!")'),
            md("""\
## Exercise 4: filtering

Store every price **below 650** in `cheap`, using the mask inside square
brackets."""),
            code("# Your code here\n"),
            code('# Check\nassert cheap.tolist() == [620, 600, 575, 640, 610]\nprint("Correct!")'),
            md("""\
## Exercise 5: combining conditions

Count the prices from **700 to 900, inclusive**, and store the count in
`middle_count`. Remember: `&` for "and", and brackets around each
condition."""),
            code("# Your code here\n"),
            code('# Check\nassert middle_count == 6\nprint("Correct!")'),
            md("""\
## Exercise 6: the copy trap

This cell tries to set January to 0 in a **separate** copy of Lilongwe's
row, but it changes `prices` too. Run it and see. Then fix it so that
`prices` is left alone."""),
            code("# Your code here\n" + GRID_CODE.split("\n\n", 1)[1] + "\n\nrow = prices[0]\nrow[0] = 0\nprint(prices[0])"),
            code('# Check\nassert row[0] == 0\nassert prices[0, 0] == 955, "prices was changed: make row a copy"\nprint("Correct!")'),
            md("""\
## Exercise 7: what share?

What fraction of Lilongwe's months had a price above 900? Store it in
`share` as a number between 0 and 1.

Hint: the mean of a boolean array is the fraction that are `True`."""),
            code("# Your code here\n"),
            code('# Check\nassert share == 0.5\nprint("Correct!")'),
        ],
    )


def array_maths():
    write(
        "array-maths-and-axes.ipynb",
        [
            md(HEADER.format(title="Practice: Array maths and axes")),
            md("Run this cell first. One row per market, one column per month (January to June)."),
            code(GRID_CODE),
            md("""\
## Exercise 1: summaries of the whole array

Store the average of every price in `overall_mean`, and the highest price
in `highest`. Then use `argmax` to store the **index** of the month in
which Lilongwe's price peaked in `peak_month`."""),
            code("# Your code here\n"),
            code('# Check\nassert round(overall_mean, 2) == 816.67\nassert highest == 1080\nassert peak_month == 1  # February\nprint("Correct!")'),
            md("""\
## Exercise 2: axes

Store each **market's** average price in `market_means` (one number per
row) and each **month's** average price in `month_means` (one number per
column)."""),
            code("# Your code here\n"),
            code('# Check\nassert market_means.shape == (4,) and month_means.shape == (6,)\nassert np.allclose(market_means, [825.0, 873.33, 761.67, 806.67], atol=0.01)\nassert month_means.tolist() == [940.0, 1012.5, 915.0, 772.5, 645.0, 615.0]\nprint("Correct!")'),
            md("""\
## Exercise 3: from index to name

Use `argmin` with `market_means` and the `markets` list to store the name of
the cheapest market in `cheapest`."""),
            code("# Your code here\n"),
            code('# Check\nassert cheapest == "Mzuzu"\nprint("Correct!")'),
            md("""\
## Exercise 4: broadcasting a row

How far was each price from that month's average? Store
`prices - month_means` in `gap`. It should have the same shape as
`prices`."""),
            code("# Your code here\n"),
            code('# Check\nassert gap.shape == (4, 6)\nassert gap[1, 0] == 70  # Blantyre in January: 1010 - 940\nassert np.allclose(gap.sum(axis=0), 0)\nprint("Correct!")'),
            md("""\
## Exercise 5: broadcasting a column

Divide each market's prices by **its own January price**, so every row
starts at 1.0. Store the result in `relative`.

Hint: `prices[:, 0]` has shape `(4,)`, which won't line up with `(4, 6)`.
You need shape `(4, 1)`. Try `prices[:, 0:1]`, or `.reshape(4, 1)`."""),
            code("# Your code here\n"),
            code('# Check\nassert relative.shape == (4, 6)\nassert np.allclose(relative[:, 0], 1)\nassert round(relative[0, 5], 3) == 0.649  # Lilongwe in June: 620 / 955\nprint("Correct!")'),
            md("""\
## Exercise 6: standardising

Machine learning models often work better when each feature is
**standardised**: shifted to have a mean of 0 and scaled to have a
standard deviation of 1. Standardise `rain` and store it in `rain_std`."""),
            code("rain = np.array([12.0, 0.0, 30.5, 8.2, 0.0, 45.1, 3.3])\n# Your code here\n"),
            code('# Check\nassert rain_std.shape == rain.shape\nassert np.isclose(rain_std.mean(), 0)\nassert np.isclose(rain_std.std(), 1)\nprint("Correct!")'),
            md("""\
## Exercise 7: reshape

`monthly_rain` holds twelve monthly totals in order, January to December.
Reshape it into 4 rows of 3 (one row per quarter of the year), then store
each quarter's total in `quarterly`."""),
            code("monthly_rain = np.array([210, 180, 120, 40, 5, 0, 0, 0, 2, 15, 70, 190])\n# Your code here\n"),
            code('# Check\nassert quarterly.tolist() == [510, 45, 2, 275]\nprint("Correct!")'),
        ],
    )


def leaf_images():
    setup = (
        "# Run this cell first. It loads the two leaf images and defines show(),\n"
        "# which draws an image. You don't need to understand this cell.\n"
        "import numpy as np\n"
        "import matplotlib.pyplot as plt\n\n"
        f'LEAF_A = "{leaf_hex("leaf_a")}"\n'
        f'LEAF_B = "{leaf_hex("leaf_b")}"\n\n'
        f"leaf_a = np.frombuffer(bytes.fromhex(LEAF_A), dtype=np.uint8).reshape({SIZE}, {SIZE}).copy()\n"
        f"leaf_b = np.frombuffer(bytes.fromhex(LEAF_B), dtype=np.uint8).reshape({SIZE}, {SIZE}).copy()\n\n\n"
        "def show(*images, titles=None):\n"
        '    """Draw one or more images side by side. 0 is black, 255 is white."""\n'
        "    fig, axes = plt.subplots(1, len(images), figsize=(3.2 * len(images), 3.2), squeeze=False)\n"
        "    for i, (ax, img) in enumerate(zip(axes[0], images)):\n"
        '        is_mask = img.dtype == bool\n'
        '        ax.imshow(img, cmap="gray", vmin=0, vmax=1 if is_mask else 255)\n'
        "        ax.set_title(titles[i] if titles else \"\")\n"
        "        ax.axis(\"off\")\n"
        "    plt.show()\n\n\n"
        'show(leaf_a, leaf_b, titles=["leaf_a", "leaf_b"])'
    )
    write(
        "leaf-images.ipynb",
        [
            md(HEADER.format(title="Project: Leaves as arrays")),
            md(f"""\
## The data

Two small greyscale photos of leaves, `leaf_a` and `leaf_b`. Each is a
NumPy array of {SIZE} rows by {SIZE} columns, one number per pixel, from 0
(black) to 255 (white).

**These images are made up for practice.** They were drawn with code, not
photographed, so that the brightness of each part is predictable:

| Part | Brightness |
| --- | --- |
| Background | above {BACKGROUND_ABOVE} |
| Healthy leaf | between {SPOTS_BELOW} and {BACKGROUND_ABOVE} |
| Disease spots | below {SPOTS_BELOW} |"""),
            code(setup),
            md("""\
## Requirement 1: explore

For `leaf_a`, print its `shape`, `dtype`, smallest and largest values, and
mean brightness."""),
            code("# Your code here\n"),
            md("""\
## Requirement 2: look at the numbers

Print the value of the pixel at row 32, column 32 (the centre). Then print
the whole of row 32. Can you see where the background ends and the leaf
begins, just from the numbers?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 3: crop and flip

Using slicing only:

1. Crop the middle 32 x 32 pixels of `leaf_a` (rows and columns 16 to 47).
2. Flip `leaf_a` left to right. (Hint: a slice with a step of `-1`.)
3. Flip it upside down.

Show all three with `show(...)`."""),
            code("# Your code here\n"),
            md("""\
## Requirement 4: brighten, carefully

1. First print the first five pixels of row 0, `leaf_a[0, :5]`, and then
   `leaf_a[0, :5] + 60`. Look at the answers. The pixels are stored as
   `uint8`, which can only hold 0 to 255, so values past 255 wrap round to
   0 and count up again, without any error or warning. A white pixel turns
   nearly black.
2. Make a brighter copy that adds 60 to every pixel **without** wrapping:
   convert to a bigger type with `.astype(int)`, add 60, use `np.clip` to
   keep values between 0 and 255, then convert back with `.astype(np.uint8)`.
3. Show the original and the brighter version side by side."""),
            code("# Your code here\n"),
            md(f"""\
## Requirement 5: masks

For `leaf_a`, make three boolean masks:

- `background`: pixels brighter than {BACKGROUND_ABOVE},
- `leaf`: every pixel that isn't background (healthy leaf **and** spots),
- `spots`: pixels darker than {SPOTS_BELOW}.

Print how many pixels are in each, and show the three masks."""),
            code("# Your code here\n"),
            md("""\
## Requirement 6: a disease score

Write a function `disease_percent(img)` that returns the percentage of the
leaf's area covered by spots: spot pixels divided by leaf pixels, times 100.
Use it on both leaves and print the results to 1 decimal place. Which leaf
is more diseased, and by how much?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 7: what did you find?

Double-click this cell and write 3 to 5 sentences. What are the disease
scores? Then think ahead: your score uses fixed brightness thresholds. Why
would that fail on real photos taken in a field, with shadows, sunlight and
soil in the background? (Zindi's crop disease challenges are solved with
models that **learn** what disease looks like from thousands of labelled
photos. You'll build models like that later in the course.)

Write here."""),
            md("""\
## Extra credit

- Colour the spots red: build an RGB image with `np.stack([red, green, blue], axis=-1)`,
  where each channel starts as a copy of the leaf, then set red to 255 and
  green and blue to 0 wherever `spots` is true. `plt.imshow` can draw it.
- Find the leaf's **bounding box**: the first and last rows and columns that
  contain any leaf pixels. (Look up `.any(axis=...)` and `np.where`.)
- Shrink `leaf_a` to 32 x 32 by taking every second pixel in each direction."""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def build():
    numpy_arrays()
    indexing_and_filtering()
    array_maths()
    leaf_images()
    for name in LEAVES:
        write_leaf_png(name)


if __name__ == "__main__":
    import json

    print(json.dumps(leaf_truth(), indent=1))
