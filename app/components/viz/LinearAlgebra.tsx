import { useState } from "react";

import { demoFarms, exampleWeights } from "./linalgData";

// Diagrams for Maths Intuition for ML > Vectors and Matrices.
// Every printed result below is what NumPy 2 prints for the same values.

/* ================================================================ Vectors */

type V = [number, number];
const A: V = [3, 1];
const B: V = [1, 2];
const add = (p: V, q: V): V => [p[0] + q[0], p[1] + q[1]];
const sub = (p: V, q: V): V => [p[0] - q[0], p[1] - q[1]];
const scale = (k: number, p: V): V => [k * p[0], k * p[1]];

type Op = "ab" | "sum" | "double" | "diff" | "length";

const OPS: { key: Op; label: string; code: string; printed: string; note: string }[] = [
  {
    key: "ab",
    label: "a and b",
    code: "a = np.array([3, 1])\nb = np.array([1, 2])",
    printed: "",
    note: "A vector with two numbers is an arrow on a flat grid: a goes 3 across and 1 up, b goes 1 across and 2 up. With more numbers there are more directions, too many to draw, but the maths is the same.",
  },
  {
    key: "sum",
    label: "a + b",
    code: "a + b",
    printed: "[4 3]",
    note: "Adding vectors adds their numbers one by one. As arrows: walk along a, then along b from where you stopped. The sum goes straight to the end.",
  },
  {
    key: "double",
    label: "2 * a",
    code: "2 * a",
    printed: "[6 2]",
    note: "Multiplying by a number scales every value. The arrow keeps its direction and becomes twice as long.",
  },
  {
    key: "diff",
    label: "a - b",
    code: "a - b",
    printed: "[ 2 -1]",
    note: "The difference is the arrow from the tip of b to the tip of a. Its length is the distance between the two points, which is how a model can tell how alike two rows are.",
  },
  {
    key: "length",
    label: "length of a",
    code: "np.linalg.norm(a)",
    printed: "3.1622776601683795",
    note: "The length comes from Pythagoras: across 3 and up 1, so √(3² + 1²) = √10, about 3.16.",
  },
];

const G = 34; // pixels per grid unit
const OX = 1.5; // origin, in grid units from the left
const OY = 2.5; // origin, in grid units from the bottom
const GW = 9;
const GH = 6;
const px = (v: V) => [(v[0] + OX) * G, (GH - (v[1] + OY)) * G] as const;

function Arrow({ from = [0, 0], to, cls, label, dashed = false }: { from?: V; to: V; cls: string; label?: string; dashed?: boolean }) {
  const [x1, y1] = px(from);
  const [x2, y2] = px(to);
  const ang = Math.atan2(y2 - y1, x2 - x1);
  const head = 10;
  const hx = x2 - head * Math.cos(ang);
  const hy = y2 - head * Math.sin(ang);
  const lx = (x1 + x2) / 2 - 12 * Math.sin(ang);
  const ly = (y1 + y2) / 2 + 12 * Math.cos(ang);
  return (
    <g className={`vec ${cls}`}>
      <line x1={x1} y1={y1} x2={hx} y2={hy} strokeDasharray={dashed ? "5 4" : undefined} />
      <path
        d={`M${x2},${y2} L${hx - 5 * Math.sin(ang)},${hy + 5 * Math.cos(ang)} L${hx + 5 * Math.sin(ang)},${hy - 5 * Math.cos(ang)} Z`}
      />
      {label && (
        <text x={lx} y={ly} dy="0.32em" textAnchor="middle" className="vec-label">
          {label}
        </text>
      )}
    </g>
  );
}

export function VectorPlayground() {
  const [op, setOp] = useState<Op>("sum");
  const cur = OPS.find((o) => o.key === op)!;
  return (
    <figure className="viz wide la">
      <p className="viz-title">Vectors as arrows</p>
      <div className="ng-picks" role="group" aria-label="Choose an operation">
        {OPS.map((o) => (
          <button key={o.key} type="button" aria-pressed={o.key === op} onClick={() => setOp(o.key)}>
            <code>{o.label}</code>
          </button>
        ))}
      </div>
      <div className="la-grid">
        <svg
          viewBox={`0 0 ${GW * G} ${GH * G}`}
          role="img"
          aria-label={`Grid showing ${cur.label}. ${cur.note}`}
          className="la-svg"
        >
          {Array.from({ length: GW + 1 }, (_, i) => (
            <line key={`v${i}`} x1={i * G} x2={i * G} y1={0} y2={GH * G} className="la-gridline" />
          ))}
          {Array.from({ length: GH + 1 }, (_, i) => (
            <line key={`h${i}`} y1={i * G} y2={i * G} x1={0} x2={GW * G} className="la-gridline" />
          ))}
          <line x1={0} x2={GW * G} y1={px([0, 0])[1]} y2={px([0, 0])[1]} className="la-axis" />
          <line y1={0} y2={GH * G} x1={px([0, 0])[0]} x2={px([0, 0])[0]} className="la-axis" />

          {op === "ab" && (
            <>
              <Arrow to={A} cls="va" label="a" />
              <Arrow to={B} cls="vb" label="b" />
            </>
          )}
          {op === "sum" && (
            <>
              <Arrow to={A} cls="va" label="a" />
              <Arrow from={A} to={add(A, B)} cls="vb" label="b" dashed />
              <Arrow to={add(A, B)} cls="vr" label="a + b" />
            </>
          )}
          {op === "double" && (
            <>
              <Arrow to={scale(2, A)} cls="vr" />
              <Arrow to={A} cls="va" label="a" />
              <text x={px(scale(2, A))[0] - 6} y={px(scale(2, A))[1] - 12} textAnchor="end" className="vec-label">
                2 * a
              </text>
            </>
          )}
          {op === "diff" && (
            <>
              <Arrow to={A} cls="va" label="a" />
              <Arrow to={B} cls="vb" label="b" />
              <Arrow from={B} to={A} cls="vr" label="a - b" dashed />
              <Arrow to={sub(A, B)} cls="vr" />
            </>
          )}
          {op === "length" && (
            <>
              <line x1={px([0, 0])[0]} y1={px([0, 0])[1]} x2={px([3, 0])[0]} y2={px([3, 0])[1]} className="la-leg" />
              <line x1={px([3, 0])[0]} y1={px([3, 0])[1]} x2={px(A)[0]} y2={px(A)[1]} className="la-leg" />
              <text x={px([1.5, 0])[0]} y={px([1.5, 0])[1] + 16} textAnchor="middle" className="vec-label">
                3
              </text>
              <text x={px([3, 0.5])[0] + 10} y={px([3, 0.5])[1]} dy="0.32em" className="vec-label">
                1
              </text>
              <Arrow to={A} cls="va" label="√10" />
            </>
          )}
        </svg>
        <div className="la-side">
          <pre className="nb-out">{cur.code}</pre>
          {cur.printed && (
            <p className="lva-printed">
              <span className="mono-label">print shows</span> <code>{cur.printed}</code>
            </p>
          )}
        </div>
      </div>
      <figcaption className="viz-caption" aria-live="polite">
        {cur.note}
      </figcaption>
    </figure>
  );
}

/* ================================================================ Dot product */

const fmtNum = (v: number) => (Number.isInteger(v) ? v.toLocaleString("en-GB") : v.toLocaleString("en-GB", { maximumFractionDigits: 1 }));

export function DotProductNeuron() {
  const [farm, setFarm] = useState(0);
  const [w, setW] = useState({ ...exampleWeights });
  const f = demoFarms[farm];
  const rows = [
    { name: "rain_mm", value: f.rain, key: "rain" as const, min: 0, max: 2, step: 0.1 },
    { name: "fertiliser", value: f.fertiliser, key: "fertiliser" as const, min: 0, max: 1500, step: 50 },
    { name: "hybrid", value: f.hybrid, key: "hybrid" as const, min: 0, max: 1500, step: 50 },
  ];
  const products = rows.map((r) => r.value * w[r.key]);
  const dot = products.reduce((a, b) => a + b, 0);
  const pred = dot + w.bias;
  const err = pred - f.actual;
  const isDefault = (Object.keys(exampleWeights) as (keyof typeof exampleWeights)[]).every((k) => w[k] === exampleWeights[k]);

  return (
    <figure className="viz wide la dp">
      <p className="viz-title">A prediction is a dot product plus a bias</p>
      <div className="seg" role="group" aria-label="Choose a farm">
        {demoFarms.map((d, i) => (
          <button key={d.id} type="button" aria-pressed={i === farm} onClick={() => setFarm(i)}>
            {d.district} {d.season}
          </button>
        ))}
      </div>
      <div className="ng-scroll">
        <table className="dp-table">
          <thead>
            <tr>
              <th scope="col">feature</th>
              <th scope="col">input</th>
              <th scope="col" aria-hidden="true" />
              <th scope="col">weight</th>
              <th scope="col" aria-hidden="true" />
              <th scope="col">product</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={r.key}>
                <th scope="row">
                  <code>{r.name}</code>
                </th>
                <td className="dp-num">{r.value}</td>
                <td aria-hidden="true">×</td>
                <td>
                  <label className="dp-weight">
                    <span className="sr-only">weight for {r.name}</span>
                    <input
                      type="range"
                      min={r.min}
                      max={r.max}
                      step={r.step}
                      value={w[r.key]}
                      onChange={(e) => setW({ ...w, [r.key]: Number(e.target.value) })}
                    />
                    <output className="dp-num">{w[r.key]}</output>
                  </label>
                </td>
                <td aria-hidden="true">=</td>
                <td className="dp-num dp-prod">{fmtNum(products[i])}</td>
              </tr>
            ))}
            <tr className="dp-sum">
              <th scope="row" colSpan={5}>
                dot product (add the products)
              </th>
              <td className="dp-num">{fmtNum(dot)}</td>
            </tr>
            <tr>
              <th scope="row" colSpan={3}>
                + bias
              </th>
              <td>
                <label className="dp-weight">
                  <span className="sr-only">bias</span>
                  <input type="range" min={0} max={1000} step={50} value={w.bias} onChange={(e) => setW({ ...w, bias: Number(e.target.value) })} />
                  <output className="dp-num">{w.bias}</output>
                </label>
              </td>
              <td />
              <td className="dp-num">{fmtNum(w.bias)}</td>
            </tr>
            <tr className="dp-pred">
              <th scope="row" colSpan={5}>
                prediction (kg/ha)
              </th>
              <td className="dp-num">{fmtNum(pred)}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p className="dp-result" aria-live="polite">
        Actual yield: <strong>{fmtNum(f.actual)}</strong> kg/ha. The prediction is{" "}
        <strong>
          {fmtNum(Math.abs(err))} kg/ha too {err > 0 ? "high" : "low"}
        </strong>
        .
      </p>
      <div className="controls">
        <button type="button" className="small-btn" disabled={isDefault} onClick={() => setW({ ...exampleWeights })}>
          Reset weights
        </button>
      </div>
      <figcaption className="viz-caption">
        This is exactly what one neuron in a neural network does. Move the weights and watch the prediction change. Weights that suit one farm can make
        another worse: finding the weights that suit all of them at once is what <strong>training</strong> a model means.
      </figcaption>
    </figure>
  );
}

/* ================================================================ Matrix product */

const MX = [
  [1, 2, 3],
  [4, 5, 6],
  [7, 8, 9],
  [1, 0, 1],
];
const MW = [
  [1, 2],
  [0, 1],
  [-1, 0],
];
const MR = MX.map((row) => MW[0].map((_, c) => row.reduce((s, v, k) => s + v * MW[k][c], 0)));
const paren = (v: number) => (v < 0 ? `(${v})` : String(v));

export function MatMulStepper() {
  const [cell, setCell] = useState<[number, number]>([0, 0]);
  const [r, c] = cell;
  const terms = MX[r].map((v, k) => `${v} × ${paren(MW[k][c])}`).join(" + ");

  return (
    <figure className="viz wide la mm">
      <p className="viz-title">Each answer is one row times one column</p>
      <p className="mm-shapes">
        <code>X</code> (4, 3) <span aria-hidden="true">@</span>
        <span className="sr-only">matrix-multiplied by</span> <code>W</code> (3, 2) → result (4, 2). Click any cell of the result.
      </p>
      <div className="mm-grid">
        <table className="mm-mat" aria-label="Matrix X, 4 rows by 3 columns">
          <tbody>
            {MX.map((row, i) => (
              <tr key={i}>
                {row.map((v, k) => (
                  <td key={k} className={i === r ? "is-on" : ""}>
                    {v}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
        <span className="mm-op" aria-hidden="true">
          @
        </span>
        <table className="mm-mat" aria-label="Matrix W, 3 rows by 2 columns">
          <tbody>
            {MW.map((row, k) => (
              <tr key={k}>
                {row.map((v, j) => (
                  <td key={j} className={j === c ? "is-on" : ""}>
                    {v}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
        <span className="mm-op" aria-hidden="true">
          =
        </span>
        <table className="mm-mat mm-result" aria-label="The result, 4 rows by 2 columns">
          <tbody>
            {MR.map((row, i) => (
              <tr key={i}>
                {row.map((v, j) => (
                  <td key={j}>
                    <button
                      type="button"
                      aria-pressed={i === r && j === c}
                      aria-label={`Row ${i}, column ${j}: ${v}`}
                      onClick={() => setCell([i, j])}
                    >
                      {v}
                    </button>
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="mm-sum" aria-live="polite">
        Row {r} of <code>X</code> · column {c} of <code>W</code> = {terms} = <strong>{MR[r][c]}</strong>
      </p>
      <figcaption className="viz-caption">
        Every cell of the result is the dot product of a row of <code>X</code> with a column of <code>W</code>. So the column count of <code>X</code> must
        equal the row count of <code>W</code>: 3 and 3 here. Think of each column of <code>W</code> as one neuron's weights, and each row of <code>X</code> as one sample: the result holds every
        neuron's output for every sample.
      </figcaption>
    </figure>
  );
}
