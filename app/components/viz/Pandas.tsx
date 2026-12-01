import { Fragment, useState } from "react";

import {
  columns,
  groupPrinted,
  jan,
  mergeLeft,
  mergeResult,
  mergeRight,
  type GroupBy,
  type GroupFn,
  type How,
} from "./pandasData";

// Every "print shows" text below was produced by pandas 2.2 from the same
// table. See pandasData.ts.

/* ======================================================================
   Lesson 1: selecting from a DataFrame
   ====================================================================== */

type Col = (typeof columns)[number];

type Sel = {
  code: string;
  rows: (r: number) => boolean;
  cols: Col[];
  kind: string;
  printed: string;
  note: string;
};

const ALL = () => true;

const selections: Sel[] = [
  {
    code: 'df["price"]',
    rows: ALL,
    cols: ["price"],
    kind: "Series",
    printed: "0     955\n1    2600\n2    1010\n3    2750\n4     870\n5    2450\n6     925\n7    2700\nName: price, dtype: int64",
    note: "One column name gives a Series: one column of values, which keeps the index on its left.",
  },
  {
    code: 'df[["market", "price"]]',
    rows: ALL,
    cols: ["market", "price"],
    kind: "DataFrame",
    printed:
      "     market  price\n0  Lilongwe    955\n1  Lilongwe   2600\n2  Blantyre   1010\n3  Blantyre   2750\n4     Mzuzu    870\n5     Mzuzu   2450\n6     Zomba    925\n7     Zomba   2700",
    note: "A list of column names gives a DataFrame. That's why there are two pairs of brackets: one for selecting, one for the list.",
  },
  {
    code: "df.loc[2]",
    rows: (r) => r === 2,
    cols: [...columns],
    kind: "Series",
    printed: "market    Blantyre\nregion    Southern\ncrop         maize\nprice         1010\nName: 2, dtype: object",
    note: ".loc picks rows by their index label. One row comes back as a Series too, with the column names as its index.",
  },
  {
    code: 'df.loc[2, "price"]',
    rows: (r) => r === 2,
    cols: ["price"],
    kind: "a single value",
    printed: "1010",
    note: "Row label, then column name: one value. Same pattern as NumPy's [row, column], but with labels.",
  },
  {
    code: "df.iloc[0:3]",
    rows: (r) => r < 3,
    cols: [...columns],
    kind: "DataFrame",
    printed:
      "     market    region   crop  price\n0  Lilongwe   Central  maize    955\n1  Lilongwe   Central  beans   2600\n2  Blantyre  Southern  maize   1010",
    note: ".iloc picks by position, counting from 0, exactly like a list. The stop is not included: rows 0, 1 and 2.",
  },
  {
    code: "df.loc[0:2]",
    rows: (r) => r < 3,
    cols: [...columns],
    kind: "DataFrame",
    printed:
      "     market    region   crop  price\n0  Lilongwe   Central  maize    955\n1  Lilongwe   Central  beans   2600\n2  Blantyre  Southern  maize   1010",
    note: "Careful: a .loc slice uses labels, and it includes the stop label. So this gives the same three rows as .iloc[0:3].",
  },
  {
    code: 'df[df["crop"] == "beans"]',
    rows: (r) => jan[r][2] === "beans",
    cols: [...columns],
    kind: "DataFrame",
    printed:
      "     market    region   crop  price\n1  Lilongwe   Central  beans   2600\n3  Blantyre  Southern  beans   2750\n5     Mzuzu  Northern  beans   2450\n7     Zomba  Southern  beans   2700",
    note: "A mask, as in NumPy: the comparison gives True or False for each row, and only the True rows are kept. Their index labels come with them.",
  },
  {
    code: 'df.loc[df["region"] == "Southern", ["market", "price"]]',
    rows: (r) => jan[r][1] === "Southern",
    cols: ["market", "price"],
    kind: "DataFrame",
    printed: "     market  price\n2  Blantyre   1010\n3  Blantyre   2750\n6     Zomba    925\n7     Zomba   2700",
    note: ".loc takes a mask for the rows and a list for the columns, both at once.",
  },
];

export function FrameSelector() {
  const [i, setI] = useState(0);
  const sel = selections[i];

  return (
    <figure className="viz wide ng pd">
      <p className="viz-title">Picking columns, rows and values</p>
      <div className="ng-picks" role="group" aria-label="Choose an expression">
        {selections.map((s, n) => (
          <button key={s.code} type="button" aria-pressed={n === i} onClick={() => setI(n)}>
            <code>{s.code}</code>
          </button>
        ))}
      </div>
      <div className="ng-scroll">
        <table className="ng-table pd-table">
          <thead>
            <tr>
              <th scope="col" className="pd-index-head">
                <span className="pd-tag">index</span>
              </th>
              {columns.map((c) => (
                <th key={c} scope="col" className={sel.cols.includes(c) ? "is-picked" : ""}>
                  {c}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {jan.map((row, r) => {
              const rowOn = sel.rows(r);
              return (
                <tr key={r}>
                  <th scope="row" className={`pd-index${rowOn ? " is-picked" : ""}`}>
                    {r}
                  </th>
                  {columns.map((c, ci) => (
                    <td
                      key={c}
                      className={`${rowOn && sel.cols.includes(c) ? "is-on" : ""}${ci < 3 ? " pd-text" : ""}`}
                    >
                      {row[ci]}
                    </td>
                  ))}
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <div className="ng-result" aria-live="polite">
        <p>
          <span className="mono-label">print shows</span>
        </p>
        <pre className="nb-out">{sel.printed}</pre>
        <p className="ng-shape">
          <span className="mono-label">you get</span> {sel.kind}
        </p>
      </div>
      <figcaption className="viz-caption">{sel.note}</figcaption>
    </figure>
  );
}

/* ======================================================================
   Lesson 2: cleaning a messy table, one line at a time
   ====================================================================== */

// Shown as pandas prints them. In the raw names, "␣" marks a space.
const S0 = ["␣Lilongwe", "MZUZU", "Karonga", "lilongwe", "Nsanje␣", "Blantyre"];
const S1 = ["Lilongwe", "Mzuzu", "Karonga", "Lilongwe", "Nsanje", "Blantyre"];
const D0 = ["2025-01-03", "04/01/2025", "2025-01-05", "2025-01-06", "2025-01-07", "07/01/2025"];
const D1 = ["2025-01-03", "2025-01-04", "2025-01-05", "2025-01-06", "2025-01-07", "2025-01-07"];
const R = [
  ["12,5", "8.0mm", "trace", "NaN", "NaN", "21.3 mm"],
  ["12.5", "8.0mm", "trace", "NaN", "NaN", "21.3 mm"],
  ["12.5", "8.0", "trace", "NaN", "NaN", "21.3"],
  ["12.5", "8.0", "0", "NaN", "NaN", "21.3"],
  ["12.5", "8.0", "0.0", "NaN", "NaN", "21.3"],
];

type CleanStep = {
  lines: string[];
  station: string[];
  date: string[];
  rain: string[];
  dtypes: [string, string, string];
  note: string;
};

const cleanSteps: CleanStep[] = [
  {
    lines: ['df = pd.read_csv("rainfall-raw.csv", na_values=["-999"])'],
    station: S0,
    date: D0,
    rain: R[0],
    dtypes: ["object", "object", "object"],
    note: 'pandas reads empty cells and "N/A" as NaN (missing) by itself, and na_values adds -999. Every column is "object": text. Because of "trace" and "mm", rainfall isn\'t numbers yet.',
  },
  {
    lines: ['df["station"] = df["station"].str.strip().str.title()'],
    station: S1,
    date: D0,
    rain: R[0],
    dtypes: ["object", "object", "object"],
    note: ".str gives a column every string method you know, applied to every value at once. No loop.",
  },
  {
    lines: ['df["rainfall_mm"] = df["rainfall_mm"].str.replace(",", ".")'],
    station: S1,
    date: D0,
    rain: R[1],
    dtypes: ["object", "object", "object"],
    note: "A comma used as a decimal point becomes a dot. The missing values stay missing: string methods skip NaN.",
  },
  {
    lines: ['df["rainfall_mm"] = df["rainfall_mm"].str.replace("mm", "").str.strip()'],
    station: S1,
    date: D0,
    rain: R[2],
    dtypes: ["object", "object", "object"],
    note: "Units go, then the leftover space. Methods chain left to right, each working on the result of the one before.",
  },
  {
    lines: ['df["rainfall_mm"] = df["rainfall_mm"].replace("trace", "0")'],
    station: S1,
    date: D0,
    rain: R[3],
    dtypes: ["object", "object", "object"],
    note: 'Without .str, replace swaps whole values: only a value that is exactly "trace" changes.',
  },
  {
    lines: ['df["rainfall_mm"] = pd.to_numeric(df["rainfall_mm"])'],
    station: S1,
    date: D0,
    rain: R[4],
    dtypes: ["object", "object", "float64"],
    note: "Every value is now number text, so to_numeric succeeds and the column becomes float64. Now .sum() and .mean() work, and they skip NaN.",
  },
  {
    lines: [
      'iso = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")',
      'dmy = pd.to_datetime(df["date"], format="%d/%m/%Y", errors="coerce")',
      'df["date"] = iso.fillna(dmy)',
    ],
    station: S1,
    date: D1,
    rain: R[4],
    dtypes: ["object", "datetime64[ns]", "float64"],
    note: 'Each format is parsed separately. errors="coerce" turns values that don\'t fit into NaT ("not a time") instead of stopping, and fillna fills each gap in iso from dmy.',
  },
];

const allCleanLines = cleanSteps.flatMap((s, i) => s.lines.map((l) => ({ l, step: i })));

export function CleaningSteps() {
  const [step, setStep] = useState(0);
  const cur = cleanSteps[step];
  const prev = step > 0 ? cleanSteps[step - 1] : null;
  const last = cleanSteps.length - 1;
  const changed = (col: "station" | "date" | "rain", r: number) => prev !== null && prev[col][r] !== cur[col][r];

  return (
    <figure className="viz wide pd cs">
      <p className="viz-title">Cleaning a column at a time</p>
      <ol className="cs-code">
        {allCleanLines.map(({ l, step: s }, i) => (
          <li key={i} className={`code-line${s === step ? " active" : s < step ? " done" : ""}`}>
            {l}
          </li>
        ))}
      </ol>
      <div className="ng-scroll">
        <table className="ng-table pd-table">
          <thead>
            <tr>
              <th scope="col" className="pd-index-head">
                <span className="sr-only">index</span>
              </th>
              <th scope="col">station</th>
              <th scope="col">date</th>
              <th scope="col">rainfall_mm</th>
            </tr>
          </thead>
          <tbody>
            {cur.station.map((_, r) => (
              <tr key={r}>
                <th scope="row" className="pd-index">
                  {r}
                </th>
                {(["station", "date", "rain"] as const).map((col) => {
                  const v = cur[col][r];
                  const cls = [
                    col !== "rain" || cur.dtypes[2] === "object" ? "pd-text" : "",
                    changed(col, r) ? "is-on" : "",
                    v === "NaN" ? "pd-nan" : "",
                  ].join(" ");
                  return (
                    <td key={col} className={cls}>
                      {v}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="cs-dtypes" aria-live="polite">
        <span className="mono-label">df.dtypes</span>{" "}
        {(["station", "date", "rainfall_mm"] as const).map((c, i) => (
          <Fragment key={c}>
            <code className={prev && prev.dtypes[i] !== cur.dtypes[i] ? "is-changed" : ""}>
              {c}: {cur.dtypes[i]}
            </code>{" "}
          </Fragment>
        ))}
      </p>
      <p className="viz-caption" aria-live="polite">
        {cur.note}
        {step === 0 && " In this diagram, ␣ marks a space."}
      </p>
      <div className="controls">
        <button type="button" className="small-btn" disabled={step === 0} onClick={() => setStep((s) => Math.max(0, s - 1))}>
          Back
        </button>
        <button
          type="button"
          className="small-btn primary"
          disabled={step === last}
          onClick={() => setStep((s) => Math.min(last, s + 1))}
        >
          Run next line
        </button>
        <button type="button" className="small-btn" disabled={step === 0} onClick={() => setStep(0)}>
          Reset
        </button>
      </div>
    </figure>
  );
}

/* ======================================================================
   Lesson 3: split, apply, combine
   ====================================================================== */

const byIndex: Record<GroupBy, number> = { market: 0, region: 1, crop: 2 };

// As pandas shows a float: 940 becomes 940.0.
function fmtGroup(fn: GroupFn, v: number) {
  if (fn === "mean" && Number.isInteger(v)) return v.toFixed(1);
  return String(v);
}

export function SplitApplyCombine() {
  const [by, setBy] = useState<GroupBy>("crop");
  const [fn, setFn] = useState<GroupFn>("mean");

  const k = byIndex[by];
  const keys = [...new Set(jan.map((r) => String(r[k])))].sort();
  const groups = keys.map((key) => {
    const rows = jan.map((row, i) => ({ row, i })).filter(({ row }) => row[k] === key);
    const prices = rows.map(({ row }) => Number(row[3]));
    const value =
      fn === "sum"
        ? prices.reduce((a, b) => a + b, 0)
        : fn === "max"
          ? Math.max(...prices)
          : prices.reduce((a, b) => a + b, 0) / prices.length;
    return { key, rows, value };
  });

  return (
    <figure className="viz wide pd sac">
      <p className="viz-title">groupby: split, apply, combine</p>
      <div className="controls" style={{ marginTop: 0 }}>
        <div className="seg" role="group" aria-label="Group by">
          {(["crop", "region", "market"] as GroupBy[]).map((b) => (
            <button key={b} type="button" aria-pressed={by === b} onClick={() => setBy(b)}>
              by {b}
            </button>
          ))}
        </div>
        <div className="seg" role="group" aria-label="Choose a function">
          {(["mean", "sum", "max"] as GroupFn[]).map((f) => (
            <button key={f} type="button" aria-pressed={fn === f} onClick={() => setFn(f)}>
              <code>.{f}()</code>
            </button>
          ))}
        </div>
      </div>
      <p className="sac-call">
        <code>
          df.groupby("{by}")["price"].{fn}()
        </code>
      </p>

      <div className="sac-stages">
        <div className="sac-stage">
          <p className="sac-label">
            <span className="sac-num">1</span> Split the rows into groups by <code>{by}</code>
          </p>
          <div className="sac-groups">
            {groups.map((g, gi) => (
              <div key={g.key} className={`sac-group g${gi % 4}`}>
                <p className="sac-key">{g.key}</p>
                <ul>
                  {g.rows.map(({ row, i }) => (
                    <li key={i}>
                      <span className="sac-idx">{i}</span>
                      <span className="sac-desc">
                        {by === "market" ? row[2] : by === "crop" ? row[0] : `${row[0]} ${row[2]}`}
                      </span>
                      <span className="sac-price">{row[3]}</span>
                    </li>
                  ))}
                </ul>
                <p className="sac-apply">
                  <span className="sac-num">2</span> {fn} → <strong>{fmtGroup(fn, g.value)}</strong>
                </p>
              </div>
            ))}
          </div>
        </div>
        <div className="sac-stage">
          <p className="sac-label">
            <span className="sac-num">3</span> Combine: one value per group, labelled by the group
          </p>
          <pre className="nb-out" aria-live="polite">
            {groupPrinted[by][fn]}
          </pre>
        </div>
      </div>
      <figcaption className="viz-caption">
        {fn === "mean" && by === "crop" && "Each crop's four prices are averaged. The groups come back sorted by their label, so beans comes before maize."}
        {fn === "mean" && by !== "crop" && "The mean of a group of whole numbers is usually a decimal, so the result's dtype is float64."}
        {fn === "sum" && "Each group's prices are added up. Whole numbers stay whole, so the result's dtype is int64."}
        {fn === "max" &&
          "The largest price in each group. The result is a Series whose index is the group labels, so you can look one up with .loc."}
      </figcaption>
    </figure>
  );
}

/* ======================================================================
   Lesson 3: merging two tables
   ====================================================================== */

const howNotes: Record<How, string> = {
  inner: "Keeps only the markets that are in both tables. Zomba (no traders) and Karonga (no price) are dropped, silently.",
  left: "Keeps every row of the left table. Zomba has no match, so its traders value is NaN. Because NaN is a float, the whole traders column turns into floats: 420.0.",
  right: "Keeps every row of the right table: the mirror image of left. Karonga has no price, so price becomes NaN and turns into floats.",
  outer: "Keeps every market from either table, filling the gaps with NaN. pandas sorts the result by the key.",
};

export function MergeViz() {
  const [how, setHow] = useState<How>("left");
  const leftKeys = new Set(mergeLeft.map((r) => r[0]));
  const rightKeys = new Set(mergeRight.map((r) => r[0]));
  const both = (m: string) => leftKeys.has(m) && rightKeys.has(m);
  const result = mergeResult[how];

  const sideTable = (title: string, col: string, rows: [string, number][]) => (
    <div className="mg-side">
      <p className="mono-label">{title}</p>
      <table className="ng-table pd-table">
        <thead>
          <tr>
            <th scope="col">market</th>
            <th scope="col">{col}</th>
          </tr>
        </thead>
        <tbody>
          {rows.map(([m, v]) => (
            <tr key={m} className={both(m) ? "mg-match" : "mg-alone"}>
              <td className="pd-text mg-key">{m}</td>
              <td>{v}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );

  return (
    <figure className="viz wide pd mg">
      <p className="viz-title">Joining two tables on a shared column</p>
      <div className="controls" style={{ marginTop: 0 }}>
        <div className="seg" role="group" aria-label="Choose how to merge">
          {(["inner", "left", "right", "outer"] as How[]).map((h) => (
            <button key={h} type="button" aria-pressed={how === h} onClick={() => setHow(h)}>
              how="{h}"
            </button>
          ))}
        </div>
      </div>
      <p className="sac-call">
        <code>maize.merge(info, on="market", how="{how}")</code>
      </p>
      <div className="mg-inputs">
        {sideTable("maize (left)", "price", mergeLeft)}
        {sideTable("info (right)", "traders", mergeRight)}
      </div>
      <div className="mg-result" aria-live="polite">
        <p className="mono-label">result: {result.length} rows</p>
        <div className="ng-scroll" style={{ marginTop: 4 }}>
          <table className="ng-table pd-table">
            <thead>
              <tr>
                <th scope="col" className="pd-index-head">
                  <span className="sr-only">index</span>
                </th>
                <th scope="col">market</th>
                <th scope="col">price</th>
                <th scope="col">traders</th>
              </tr>
            </thead>
            <tbody>
              {result.map((row, i) => (
                <tr key={row[0]}>
                  <th scope="row" className="pd-index">
                    {i}
                  </th>
                  {row.map((v, c) => (
                    <td key={c} className={`${c === 0 ? "pd-text mg-key" : ""}${v === "NaN" ? " pd-nan" : ""}`}>
                      {v}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      <figcaption className="viz-caption">{howNotes[how]}</figcaption>
    </figure>
  );
}
