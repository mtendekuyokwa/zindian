import { useId, useState } from "react";

import { Bar, ChartBox, Frame, IH, lin, useChartBox } from "./Charts";

// Diagrams for Machine Learning > Neural Networks from Scratch > Activations
// and Loss. Everything here is calculated from the formulas in the lessons:
// there's no data. The pair-of-neurons presets are the steps the book walks
// through in chapter 4 (Neural Networks from Scratch, figures 4.13 to 4.18).

/** Short numbers, with a real minus sign. */
const num = (v: number, digits = 3) => {
  const s = String(Number(v.toFixed(digits)));
  return s.startsWith("-") ? "−" + s.slice(1) : s;
};
const tick = (v: number) => (v < 0 ? `−${-v}` : String(v));

function Slider({
  label,
  value,
  min,
  max,
  step,
  set,
  digits = 1,
}: {
  label: string;
  value: number;
  min: number;
  max: number;
  step: number;
  set: (v: number) => void;
  digits?: number;
}) {
  return (
    <label>
      <span>
        {label} <output>{num(value, digits)}</output>
      </span>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => set(Number(e.target.value))}
      />
    </label>
  );
}

/** An SVG path through (x, f(x)) for xs. */
const pathOf = (
  xs: number[],
  f: (v: number) => number,
  x: (v: number) => number,
  y: (v: number) => number,
) => xs.map((v, i) => `${i ? "L" : "M"}${x(v).toFixed(2)},${y(f(v)).toFixed(2)}`).join("");

const range = (lo: number, hi: number, n: number) =>
  Array.from({ length: n + 1 }, (_, i) => lo + ((hi - lo) * i) / n);

/* ================================================================ Four activation functions */

const FUNCS = {
  step: {
    name: "Step",
    f: (v: number) => (v > 0 ? 1 : 0),
    text: "Step: 1 if the input is above 0, otherwise 0. The output says only on or off, not how close the neuron was to flipping.",
  },
  linear: {
    name: "Linear",
    f: (v: number) => v,
    text: "Linear: the output equals the input. Used on the output layer for regression, where the answer can be any number.",
  },
  sigmoid: {
    name: "Sigmoid",
    f: (v: number) => 1 / (1 + Math.exp(-v)),
    text: "Sigmoid: a smooth S-shape from 0 to 1, passing 0.5 at an input of 0. Once common in hidden layers, now mostly used on outputs.",
  },
  relu: {
    name: "ReLU",
    f: (v: number) => Math.max(0, v),
    text: "ReLU: the input itself if it's above 0, otherwise 0. A straight line with one bend, and the usual choice for hidden layers.",
  },
} as const;
type FuncKey = keyof typeof FUNCS;

export function ActivationPicker() {
  const [key, setKey] = useState<FuncKey>("relu");
  const box = useChartBox();
  const { IW } = box[1];
  const clip = useId();
  const x = lin(-3, 3, 0, IW);
  const y = lin(-2, 3, IH, 0);
  const fn = FUNCS[key];
  const xs = key === "step" ? [-3, 0, 0, 3] : range(-3, 3, 240);
  // Draw the step's jump as a vertical line at 0.
  const d =
    key === "step"
      ? `M${x(-3)},${y(0)}L${x(0)},${y(0)}L${x(0)},${y(1)}L${x(3)},${y(1)}`
      : pathOf(xs, fn.f, x, y);
  return (
    <figure className="viz wide charts ac">
      <p className="viz-title">Four activation functions</p>
      <div className="ng-picks" role="group" aria-label="Activation function">
        {(Object.keys(FUNCS) as FuncKey[]).map((k) => (
          <button
            key={k}
            type="button"
            aria-pressed={key === k}
            onClick={() => setKey(k)}
          >
            {FUNCS[k].name}
          </button>
        ))}
      </div>
      <ChartBox box={box}>
        <Frame
          x={x}
          y={y}
          xTicks={[-3, -2, -1, 0, 1, 2, 3]}
          yTicks={[-2, -1, 0, 1, 2, 3]}
          xLabel="Input"
          yLabel="Output"
          xTickLabel={tick}
          label={`A line chart of the ${fn.name} activation function for inputs from −3 to 3. ${fn.text}`}
        >
          <defs>
            <clipPath id={clip}>
              <rect width={IW} height={IH} />
            </clipPath>
          </defs>
          <line x1={x(0)} x2={x(0)} y1={0} y2={IH} className="chart-axis nk-zero" />
          <line x1={0} x2={IW} y1={y(0)} y2={y(0)} className="chart-axis nk-zero" />
          <path d={d} className="nk-line" clipPath={`url(#${clip})`} />
        </Frame>
      </ChartBox>
      <p className="stat-status" aria-live="polite">
        {fn.text}
      </p>
      <figcaption className="viz-caption">
        Every function except the linear one bends somewhere, and that bend is
        what lets a network do more than one layer could.
      </figcaption>
    </figure>
  );
}

/* ================================================================ A pair of ReLU neurons */

type Pair = { w1: number; b1: number; w2: number; b2: number };

const PRESETS: { label: string; p: Pair }[] = [
  { label: "1. One ReLU neuron", p: { w1: 1, b1: 0, w2: 1, b2: 0 } },
  { label: "2. Bias 0.5", p: { w1: 1, b1: 0.5, w2: 1, b2: 0 } },
  { label: "3. Weight −1", p: { w1: -1, b1: 0.5, w2: 1, b2: 0 } },
  { label: "4. Second bias 1", p: { w1: -1, b1: 0.5, w2: 1, b2: 1 } },
  { label: "5. Second weight −2", p: { w1: -1, b1: 0.5, w2: -2, b2: 1 } },
];

const XLO = -2;
const XHI = 2;

/** Where the pair's output changes with x: both neurons must be active. */
function activeRange({ w1, b1, w2, b2 }: Pair): [number, number] | null {
  if (w1 === 0 || w2 === 0) return null;
  let lo = XLO;
  let hi = XHI;
  // a * x + c > 0, for each neuron's weighted sum.
  for (const [a, c] of [
    [w1, b1],
    [w2 * w1, w2 * b1 + b2],
  ]) {
    if (a > 0) lo = Math.max(lo, -c / a);
    else hi = Math.min(hi, -c / a);
  }
  return hi - lo > 1e-9 ? [lo, hi] : null;
}

export function ReluPair() {
  const [p, setP] = useState<Pair>(PRESETS[4].p);
  const box = useChartBox();
  const { IW } = box[1];
  const clip = useId();
  const x = lin(XLO, XHI, 0, IW);
  const y = lin(-0.5, 3, IH, 0);
  const n1 = (v: number) => Math.max(0, p.w1 * v + p.b1);
  const out = (v: number) => Math.max(0, p.w2 * n1(v) + p.b2);
  const xs = range(XLO, XHI, 400);
  const set = (k: keyof Pair) => (v: number) => setP({ ...p, [k]: v });

  const r = activeRange(p);
  let status: string;
  if (!r) {
    status = `The output is flat: ${num(out(0))} for every x on this chart.`;
  } else {
    const [lo, hi] = r;
    const where =
      lo <= XLO + 1e-9 && hi >= XHI - 1e-9
        ? "for every x on this chart"
        : lo <= XLO + 1e-9
          ? `only for x below ${num(hi, 2)}`
          : hi >= XHI - 1e-9
            ? `only for x above ${num(lo, 2)}`
            : `only for x between ${num(lo, 2)} and ${num(hi, 2)}`;
    status = `The output changes ${where}, where both neurons are active. ${
      where.startsWith("for every") ? "" : "Everywhere else it's flat."
    }`;
  }
  const formula = `output = max(0, ${num(p.w2)} × max(0, ${num(p.w1)} × x ${p.b1 < 0 ? "−" : "+"} ${num(Math.abs(p.b1))}) ${p.b2 < 0 ? "−" : "+"} ${num(Math.abs(p.b2))})`;

  return (
    <figure className="viz wide charts ac">
      <p className="viz-title">Two ReLU neurons in a row</p>
      <div className="ng-picks ac-presets" role="group" aria-label="The book's steps">
        {PRESETS.map(({ label, p: q }) => (
          <button
            key={label}
            type="button"
            aria-pressed={q.w1 === p.w1 && q.b1 === p.b1 && q.w2 === p.w2 && q.b2 === p.b2}
            onClick={() => setP(q)}
          >
            {label}
          </button>
        ))}
      </div>
      <div className="lf-sliders ac-sliders">
        <Slider label="neuron 1 weight" value={p.w1} min={-2} max={2} step={0.1} set={set("w1")} />
        <Slider label="neuron 1 bias" value={p.b1} min={-2} max={2} step={0.1} set={set("b1")} />
        <Slider label="neuron 2 weight" value={p.w2} min={-2} max={2} step={0.1} set={set("w2")} />
        <Slider label="neuron 2 bias" value={p.b2} min={-2} max={2} step={0.1} set={set("b2")} />
      </div>
      <ChartBox box={box}>
        <Frame
          x={x}
          y={y}
          xTicks={[-2, -1, 0, 1, 2]}
          yTicks={[0, 1, 2, 3]}
          xLabel="Input, x"
          yLabel="Output"
          xTickLabel={tick}
          label={`Two lines for inputs from −2 to 2: the first neuron's output after ReLU, and the pair's output. ${formula}. ${status}`}
        >
          <defs>
            <clipPath id={clip}>
              <rect width={IW} height={IH} />
            </clipPath>
          </defs>
          <line x1={x(0)} x2={x(0)} y1={0} y2={IH} className="chart-axis nk-zero" />
          {r && (
            <rect
              x={x(r[0])}
              width={Math.max(0, x(r[1]) - x(r[0]))}
              y={0}
              height={IH}
              className="ac-active"
            />
          )}
          <g clipPath={`url(#${clip})`}>
            <path d={pathOf(xs, n1, x, y)} className="ac-n1" />
            <path d={pathOf(xs, out, x, y)} className="nk-line" />
          </g>
        </Frame>
      </ChartBox>
      <ul className="chart-legend">
        <li>
          <span className="chart-key line ac-key-n1" aria-hidden="true" />
          neuron 1, after ReLU
        </li>
        <li>
          <span className="chart-key line s1" aria-hidden="true" />
          the pair's output
        </li>
        <li>
          <span className="chart-key ac-key-active" aria-hidden="true" />
          where both neurons are active
        </li>
      </ul>
      <p className="ac-formula">
        <code>{formula}</code>
      </p>
      <p className="stat-status" aria-live="polite">
        {status}
      </p>
      <figcaption className="viz-caption">
        Step through the book's five settings. The first neuron's bias moves
        its bend sideways; the second neuron's bias moves the output up or
        down. With a negative second weight, the pair switches on at one point
        and off at another, so it only affects one stretch of inputs. Many
        pairs like this, each covering its own stretch, can build up any curve.
      </figcaption>
    </figure>
  );
}

/* ================================================================ Softmax */

const START = [2, 1, 0.1];

export function SoftmaxExplorer() {
  const [z, setZ] = useState(START);
  const box = useChartBox();
  const { IW } = box[1];
  const exps = z.map((v) => Math.exp(v));
  const total = exps.reduce((a, b) => a + b, 0);
  const probs = exps.map((e) => e / total);
  const best = probs.indexOf(Math.max(...probs));
  const set = (i: number) => (v: number) => setZ(z.map((old, j) => (j === i ? v : old)));
  const canAdd = z.every((v) => v + 1 <= 6);
  const canDouble = z.every((v) => Math.abs(v * 2) <= 6 && v * 2 >= -4);
  const rounded = (vs: number[]) => vs.map((v) => Math.round(v * 10) / 10);

  const band = IW / 3;
  const bw = Math.min(64, band * 0.5);
  const y = lin(0, 1, IH, 0);
  const status = `The network predicts class ${best}, with a confidence of ${(probs[best] * 100).toFixed(1)}%.`;

  return (
    <figure className="viz wide charts ac">
      <p className="viz-title">Softmax turns outputs into probabilities</p>
      <div className="lf-sliders">
        {z.map((v, i) => (
          <Slider key={i} label={`output ${i}`} value={v} min={-4} max={6} step={0.1} set={set(i)} />
        ))}
      </div>
      <div className="ng-picks" role="group" aria-label="Change every output at once">
        <button type="button" disabled={!canAdd} onClick={() => setZ(rounded(z.map((v) => v + 1)))}>
          Add 1 to every output
        </button>
        <button type="button" disabled={!canDouble} onClick={() => setZ(rounded(z.map((v) => v * 2)))}>
          Double every output
        </button>
        <button type="button" onClick={() => setZ(START)}>
          Start again
        </button>
      </div>
      <div className="ac-table-wrap">
        <table className="lc-table ac-table">
          <thead>
            <tr>
              <th scope="col">class</th>
              {z.map((_, i) => (
                <th key={i} scope="col">
                  {i}
                </th>
              ))}
              <th scope="col">sum</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <th scope="row">output</th>
              {z.map((v, i) => (
                <td key={i}>{num(v, 1)}</td>
              ))}
              <td />
            </tr>
            <tr>
              <th scope="row">exponentiated</th>
              {exps.map((v, i) => (
                <td key={i}>{num(v, 3)}</td>
              ))}
              <td>{num(total, 3)}</td>
            </tr>
            <tr>
              <th scope="row">probability</th>
              {probs.map((v, i) => (
                <td key={i}>{v.toFixed(3)}</td>
              ))}
              <td>1</td>
            </tr>
          </tbody>
        </table>
      </div>
      <ChartBox box={box}>
        <Frame
          y={y}
          yTicks={[0, 0.25, 0.5, 0.75, 1]}
          xLabel="Class"
          yLabel="Probability"
          label={`Bar chart of the softmax probabilities for outputs ${z.map((v) => num(v, 1)).join(", ")}: ${probs.map((v, i) => `class ${i} ${v.toFixed(3)}`).join(", ")}. ${status}`}
        >
          {probs.map((v, i) => {
            const cx = band * i + band / 2;
            return (
              <g key={i}>
                <Bar
                  x={cx - bw / 2}
                  w={bw}
                  y0={IH}
                  y1={y(v)}
                  className={i === best ? "ac-bar ac-best" : "ac-bar"}
                  title={`class ${i}: ${v.toFixed(3)}`}
                />
                <text x={cx} y={y(v) - 6} textAnchor="middle" className="chart-tick ac-val">
                  {v.toFixed(3)}
                </text>
                <text x={cx} y={IH + 18} textAnchor="middle" className="chart-tick">
                  {i}
                </text>
              </g>
            );
          })}
        </Frame>
      </ChartBox>
      <p className="stat-status" aria-live="polite">
        {status}
      </p>
      <figcaption className="viz-caption">
        Every probability is between 0 and 1, and they add up to 1. The biggest
        output always gets the biggest probability. Adding the same number to
        every output changes nothing, but doubling them does: the gaps between
        outputs grow, and the network becomes more confident.
      </figcaption>
    </figure>
  );
}

/* ================================================================ Cross-entropy */

export function LossCurve() {
  const [p, setP] = useState(0.7);
  const box = useChartBox();
  const { IW } = box[1];
  const x = lin(0, 1, 0, IW);
  const y = lin(0, 5, IH, 0);
  const ps = range(0.007, 1, 300);
  const loss = -Math.log(p);
  const status =
    p >= 1
      ? "Loss 0: the network is completely sure, and right."
      : `Confidence in the true class ${p.toFixed(2)}: loss = −log(${p.toFixed(2)}) = ${loss.toFixed(3)}.`;
  return (
    <figure className="viz wide charts ac">
      <p className="viz-title">The loss for one sample</p>
      <div className="lf-sliders">
        <Slider
          label="probability given to the true class"
          value={p}
          min={0.01}
          max={1}
          step={0.01}
          set={setP}
          digits={2}
        />
      </div>
      <ChartBox box={box}>
        <Frame
          x={x}
          y={y}
          xTicks={[0, 0.25, 0.5, 0.75, 1]}
          yTicks={[0, 1, 2, 3, 4, 5]}
          xLabel="Probability given to the true class"
          yLabel="Loss, −log(probability)"
          label={`A curve of the loss, minus the log of the probability given to the true class, for probabilities from 0 to 1. It falls steeply from very high values near 0 to 0 at 1. ${status}`}
        >
          <line x1={x(1 / 3)} x2={x(1 / 3)} y1={0} y2={IH} className="ac-third" />
          <text x={x(1 / 3) + 6} y={12} className="chart-tick ac-note">
            even guess, 1/3
          </text>
          <path d={pathOf(ps, (v) => -Math.log(v), x, y)} className="nk-line" />
          <circle cx={x(p)} cy={y(loss)} r={6} className="nk-flip" />
        </Frame>
      </ChartBox>
      <p className="stat-status" aria-live="polite">
        {status}
      </p>
      <figcaption className="viz-caption">
        Only the probability given to the true class matters. The loss is 0 when
        that probability is 1, and grows faster and faster as it falls towards
        0: a confident wrong answer costs far more than an unsure one.
      </figcaption>
    </figure>
  );
}
