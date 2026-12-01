import { useState } from "react";

import { markets, months, prices } from "./numpyData";

const fmt = (n: number) => (Number.isInteger(n) ? String(n) : n.toFixed(2).replace(/0$/, ""));

/* ---------- which way does an axis collapse? ---------- */

type Axis = "none" | "0" | "1";
type Op = "mean" | "max";

// Exactly what print() shows for each, checked against NumPy 2.0 and 2.4 (Colab, November 2026).
const printed: Record<Op, Record<Axis, string>> = {
  mean: {
    none: "816.6666666666666",
    "0": "[ 940.  1012.5  915.   772.5  645.   615. ]",
    "1": "[825.         873.33333333 761.66666667 806.66666667]",
  },
  max: {
    none: "1080",
    "0": "[1010 1080  975  830  690  655]",
    "1": "[1025 1080  945 1000]",
  },
};

function reduce(op: Op, xs: number[]) {
  return op === "max" ? Math.max(...xs) : xs.reduce((a, b) => a + b, 0) / xs.length;
}

export function AxisExplorer() {
  const [axis, setAxis] = useState<Axis>("0");
  const [op, setOp] = useState<Op>("mean");

  const colResults = months.map((_, c) => reduce(op, prices.map((row) => row[c])));
  const rowResults = prices.map((row) => reduce(op, row));
  const all = reduce(op, prices.flat());
  const call = `prices.${op}(${axis === "none" ? "" : `axis=${axis}`})`;

  // For max, mark which cell won in each column / row / overall.
  const isWinner = (r: number, c: number) => {
    if (op !== "max") return false;
    const v = prices[r][c];
    if (axis === "0") return v === colResults[c];
    if (axis === "1") return v === rowResults[r];
    return v === all;
  };

  return (
    <figure className="viz wide ax">
      <p className="viz-title">axis=0 collapses the rows; axis=1 collapses the columns</p>
      <div className="controls" style={{ marginTop: 0 }}>
        <div className="seg" role="group" aria-label="Choose a function">
          {(["mean", "max"] as Op[]).map((o) => (
            <button key={o} type="button" aria-pressed={op === o} onClick={() => setOp(o)}>
              <code>.{o}()</code>
            </button>
          ))}
        </div>
        <div className="seg" role="group" aria-label="Choose an axis">
          {(
            [
              ["none", "no axis"],
              ["0", "axis=0"],
              ["1", "axis=1"],
            ] as [Axis, string][]
          ).map(([a, label]) => (
            <button key={a} type="button" aria-pressed={axis === a} onClick={() => setAxis(a)}>
              {label}
            </button>
          ))}
        </div>
      </div>

      <div className="ng-scroll">
        <table className={`ng-table ax-table ax-${axis}`}>
          <thead>
            <tr>
              <th scope="col">
                <span className="sr-only">Market</span>
              </th>
              {months.map((m) => (
                <th key={m} scope="col">
                  {m}
                </th>
              ))}
              {axis === "1" && (
                <th scope="col" className="ax-res-head">
                  → {op}
                </th>
              )}
            </tr>
          </thead>
          <tbody>
            {prices.map((row, r) => (
              <tr key={markets[r]}>
                <th scope="row">{markets[r]}</th>
                {row.map((v, c) => (
                  <td key={c} className={isWinner(r, c) ? "is-on" : ""}>
                    {v}
                  </td>
                ))}
                {axis === "1" && <td className="ax-res">{fmt(rowResults[r])}</td>}
              </tr>
            ))}
            {axis === "0" && (
              <tr className="ax-res-row">
                <th scope="row">↓ {op}</th>
                {colResults.map((v, c) => (
                  <td key={c} className="ax-res">
                    {fmt(v)}
                  </td>
                ))}
              </tr>
            )}
          </tbody>
        </table>
      </div>
      {axis === "none" && (
        <p className="ax-single">
          All 24 values → <strong>{fmt(all)}</strong>
        </p>
      )}
      <div className="ng-result" aria-live="polite">
        <p>
          <span className="mono-label">print({call}) shows</span>
        </p>
        <pre className="nb-out">{printed[op][axis]}</pre>
      </div>
      <figcaption className="viz-caption">
        {axis === "none" && "With no axis, NumPy summarises every value into one number."}
        {axis === "0" &&
          "axis=0 runs down the rows, so the rows disappear and you get one answer per column: here, one per month. Shape (4, 6) becomes (6,)."}
        {axis === "1" &&
          "axis=1 runs across the columns, so the columns disappear and you get one answer per row: here, one per market. Shape (4, 6) becomes (4,)."}
      </figcaption>
    </figure>
  );
}

/* ---------- broadcasting ---------- */

const monthMeans = months.map((_, c) => prices.reduce((s, row) => s + row[c], 0) / prices.length);

type Case = {
  code: string;
  shapes: string;
  value: (r: number, c: number) => number;
  original: (r: number, c: number) => boolean;
  note: string;
};

const cases: Case[] = [
  {
    code: "prices - 100",
    shapes: "(4, 6) and ()  →  (4, 6)",
    value: () => 100,
    original: (r, c) => r === 0 && c === 0,
    note: "A single number is stretched to every cell. That's why arithmetic with a plain number works on any array.",
  },
  {
    code: "prices - month_means",
    shapes: "(4, 6) and (6,)  →  (4, 6)",
    value: (_r, c) => monthMeans[c],
    original: (r) => r === 0,
    note: "month_means has one value per column, so the row is copied down to every market. The result: how far each price is from that month's average.",
  },
  {
    code: "prices - prices[:, 0:1]",
    shapes: "(4, 6) and (4, 1)  →  (4, 6)",
    value: (r) => prices[r][0],
    original: (_r, c) => c === 0,
    note: "prices[:, 0:1] is a column, shape (4, 1): each market's January price. It's copied across to every month. The result: how far each price moved since January.",
  },
];

export function BroadcastViz() {
  const [i, setI] = useState(1);
  const k = cases[i];
  return (
    <figure className="viz wide bc">
      <p className="viz-title">Broadcasting stretches the smaller array to fit</p>
      <div className="ng-picks" role="group" aria-label="Choose what to subtract">
        {cases.map((c, n) => (
          <button key={c.code} type="button" aria-pressed={n === i} onClick={() => setI(n)}>
            <code>{c.code}</code>
          </button>
        ))}
      </div>
      <p className="bc-shapes">
        <span className="mono-label">shapes</span> <code>{k.shapes}</code>
      </p>
      <div className="bc-grids" aria-live="polite">
        <div>
          <p className="mono-label">What is subtracted, after stretching</p>
          <div className="bc-grid">
            {prices.map((row, r) =>
              row.map((_, c) => (
                <span key={`${r}-${c}`} className={`bc-cell${k.original(r, c) ? " is-orig" : " is-copy"}`}>
                  {fmt(k.value(r, c))}
                </span>
              )),
            )}
          </div>
        </div>
        <div>
          <p className="mono-label">Result</p>
          <div className="bc-grid">
            {prices.map((row, r) =>
              row.map((v, c) => (
                <span key={`${r}-${c}`} className="bc-cell">
                  {fmt(v - k.value(r, c))}
                </span>
              )),
            )}
          </div>
        </div>
      </div>
      <figcaption className="viz-caption">
        {k.note} Solid cells are the real values; faded ones are the copies NumPy behaves as if it made (it doesn't actually copy, which is why this is fast).
      </figcaption>
    </figure>
  );
}
