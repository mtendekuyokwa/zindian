import { useState } from "react";

import { markets, months, prices } from "./numpyData";

// Click an expression to see which cells of the grid it selects.
// Printed results and shapes were checked against NumPy 2.0 and 2.4 (Colab, November 2026).

type Pick = {
  code: string;
  on: (r: number, c: number) => boolean;
  mask?: boolean; // show True/False in every cell instead of prices
  printed: string;
  shape: string;
  note: string;
};

const picks: Pick[] = [
  {
    code: "prices[1]",
    on: (r) => r === 1,
    printed: "[1010 1080  975  830  690  655]",
    shape: "(6,)",
    note: "One index picks a whole row: Blantyre's six months.",
  },
  {
    code: "prices[:, 2]",
    on: (_r, c) => c === 2,
    printed: "[920 975 860 905]",
    shape: "(4,)",
    note: "A colon means \"every row\", so this is column 2, March, for every market.",
  },
  {
    code: "prices[2, 1]",
    on: (r, c) => r === 2 && c === 1,
    printed: "945",
    shape: "() a single value",
    note: "Row first, then column: Mzuzu (row 2) in February (column 1).",
  },
  {
    code: "prices[1:3, 0:2]",
    on: (r, c) => r >= 1 && r < 3 && c < 2,
    printed: "[[1010 1080]\n [ 870  945]]",
    shape: "(2, 2)",
    note: "Slices work in both directions at once: rows 1 and 2, columns 0 and 1. As with lists, the stop is not included.",
  },
  {
    code: "prices[0, -1]",
    on: (r, c) => r === 0 && c === 5,
    printed: "620",
    shape: "() a single value",
    note: "Negative indexes count from the end, just like lists: Lilongwe's last month.",
  },
  {
    code: "prices > 900",
    on: (r, c) => prices[r][c] > 900,
    mask: true,
    printed: "[[ True  True  True False False False]\n [ True  True  True False False False]\n [False  True False False False False]\n [ True  True  True False False False]]",
    shape: "(4, 6) of True/False",
    note: "A comparison gives a mask: an array the same shape, holding True where the condition holds.",
  },
  {
    code: "prices[prices > 900]",
    on: (r, c) => prices[r][c] > 900,
    printed: "[ 955 1025  920 1010 1080  975  945  925 1000  905]",
    shape: "(10,)",
    note: "Putting a mask inside the brackets keeps only the True cells. The result is flat: a 1D array, read row by row.",
  },
];

export function GridSelector() {
  const [i, setI] = useState(0);
  const pick = picks[i];

  return (
    <figure className="viz wide ng">
      <p className="viz-title">Rows, columns, slices and masks</p>
      <div className="ng-picks" role="group" aria-label="Choose an expression">
        {picks.map((p, n) => (
          <button key={p.code} type="button" aria-pressed={n === i} onClick={() => setI(n)}>
            <code>{p.code}</code>
          </button>
        ))}
      </div>
      <div className="ng-scroll">
        <table className="ng-table">
          <thead>
            <tr>
              <th scope="col">
                <span className="sr-only">Market</span>
              </th>
              {months.map((m, c) => (
                <th key={m} scope="col">
                  <span className="ng-idx">{c}</span>
                  {m}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {prices.map((row, r) => (
              <tr key={markets[r]}>
                <th scope="row">
                  <span className="ng-idx">{r}</span>
                  {markets[r]}
                </th>
                {row.map((v, c) => {
                  const on = pick.on(r, c);
                  return (
                    <td key={c} className={on ? "is-on" : ""}>
                      {pick.mask ? (on ? "True" : "False") : v}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="ng-result" aria-live="polite">
        <p>
          <span className="mono-label">print shows</span>
        </p>
        <pre className="nb-out">{pick.printed}</pre>
        <p className="ng-shape">
          <span className="mono-label">shape</span> <code>{pick.shape}</code>
        </p>
      </div>
      <figcaption className="viz-caption">{pick.note}</figcaption>
    </figure>
  );
}
