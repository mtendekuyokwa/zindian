// Small made-up tables used by the pandas diagrams. Every printed output here
// was produced by pandas 2.2 (the version Colab uses) from these tables.
// January prices match scripts/nb_pandas.py.

export const columns = ["market", "region", "crop", "price"] as const;

export const jan: (string | number)[][] = [
  ["Lilongwe", "Central", "maize", 955],
  ["Lilongwe", "Central", "beans", 2600],
  ["Blantyre", "Southern", "maize", 1010],
  ["Blantyre", "Southern", "beans", 2750],
  ["Mzuzu", "Northern", "maize", 870],
  ["Mzuzu", "Northern", "beans", 2450],
  ["Zomba", "Southern", "maize", 925],
  ["Zomba", "Southern", "beans", 2700],
];

/* ---------- groupby: printed results for each grouping and function ---------- */

export type GroupBy = "crop" | "region" | "market";
export type GroupFn = "mean" | "sum" | "max";

export const groupPrinted: Record<GroupBy, Record<GroupFn, string>> = {
  crop: {
    mean: "crop\nbeans    2625.0\nmaize     940.0\nName: price, dtype: float64",
    sum: "crop\nbeans    10500\nmaize     3760\nName: price, dtype: int64",
    max: "crop\nbeans    2750\nmaize    1010\nName: price, dtype: int64",
  },
  region: {
    mean: "region\nCentral     1777.50\nNorthern    1660.00\nSouthern    1846.25\nName: price, dtype: float64",
    sum: "region\nCentral     3555\nNorthern    3320\nSouthern    7385\nName: price, dtype: int64",
    max: "region\nCentral     2600\nNorthern    2450\nSouthern    2750\nName: price, dtype: int64",
  },
  market: {
    mean: "market\nBlantyre    1880.0\nLilongwe    1777.5\nMzuzu       1660.0\nZomba       1812.5\nName: price, dtype: float64",
    sum: "market\nBlantyre    3760\nLilongwe    3555\nMzuzu       3320\nZomba       3625\nName: price, dtype: int64",
    max: "market\nBlantyre    2750\nLilongwe    2600\nMzuzu       2450\nZomba       2700\nName: price, dtype: int64",
  },
};

/* ---------- merge: maize in January, joined to a table of traders ---------- */

export const mergeLeft: [string, number][] = [
  ["Lilongwe", 955],
  ["Blantyre", 1010],
  ["Mzuzu", 870],
  ["Zomba", 925],
];
export const mergeRight: [string, number][] = [
  ["Lilongwe", 420],
  ["Blantyre", 380],
  ["Mzuzu", 150],
  ["Karonga", 90],
];

export type How = "inner" | "left" | "right" | "outer";

// Rows of the result exactly as pandas prints them: [market, price, traders].
export const mergeResult: Record<How, string[][]> = {
  inner: [
    ["Lilongwe", "955", "420"],
    ["Blantyre", "1010", "380"],
    ["Mzuzu", "870", "150"],
  ],
  left: [
    ["Lilongwe", "955", "420.0"],
    ["Blantyre", "1010", "380.0"],
    ["Mzuzu", "870", "150.0"],
    ["Zomba", "925", "NaN"],
  ],
  right: [
    ["Lilongwe", "955.0", "420"],
    ["Blantyre", "1010.0", "380"],
    ["Mzuzu", "870.0", "150"],
    ["Karonga", "NaN", "90"],
  ],
  outer: [
    ["Blantyre", "1010.0", "380.0"],
    ["Karonga", "NaN", "90.0"],
    ["Lilongwe", "955.0", "420.0"],
    ["Mzuzu", "870.0", "150.0"],
    ["Zomba", "925.0", "NaN"],
  ],
};
