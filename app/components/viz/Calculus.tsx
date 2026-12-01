import { useState } from "react";

import { ChartBox, Frame, IH, lin, niceTicks, useChartBox } from "./Charts";
import { toyBest, toyRates, toyX, toyY } from "./gradientData";

// Diagrams for Maths Intuition for ML > Derivatives and Gradients.

const round = (v: number, d = 4) => {
  const r = Math.round(v * 10 ** d) / 10 ** d;
  return Object.is(r, -0) ? 0 : r;
};

/* ================================================================ Slopes */

const fx = (x: number) => x * x;
const X_CHOICES = [-2, -1, 0, 0.5, 1, 1.5, 2];
const H_CHOICES = [1, 0.5, 0.1, 0.01];

export function TangentExplorer() {
  const [x0, setX0] = useState(1);
  const [h, setH] = useState(1);
  const box = useChartBox();
  const { IW } = box[1];
  const x = lin(-3, 3, 0, IW);
  const y = lin(-1, 9, IH, 0);
  const est = (fx(x0 + h) - fx(x0)) / h;
  const exact = 2 * x0;
  const curve = Array.from({ length: 121 }, (_, i) => -3 + i * 0.05)
    .map((v) => `${x(v)},${y(fx(v))}`)
    .join(" ");
  // A line through (x0, f(x0)) with a given slope, drawn across the whole chart and clipped.
  const line = (m: number) => {
    const a = -3;
    const b = 3;
    return { x1: x(a), y1: y(fx(x0) + m * (a - x0)), x2: x(b), y2: y(fx(x0) + m * (b - x0)) };
  };
  return (
    <figure className="viz wide charts calc">
      <p className="viz-title">The slope of a curve at a point</p>
      <div className="controls" style={{ marginTop: 0 }}>
        <div className="seg" role="group" aria-label="Choose x">
          {X_CHOICES.map((v) => (
            <button key={v} type="button" aria-pressed={x0 === v} onClick={() => setX0(v)}>
              x={v}
            </button>
          ))}
        </div>
        <div className="seg" role="group" aria-label="Choose the step h">
          {H_CHOICES.map((v) => (
            <button key={v} type="button" aria-pressed={h === v} onClick={() => setH(v)}>
              h={v}
            </button>
          ))}
        </div>
      </div>
      <ChartBox box={box}>
        <Frame
          x={x}
          y={y}
          xTicks={[-3, -2, -1, 0, 1, 2, 3]}
          yTicks={niceTicks(0, 9, 5)}
          xLabel="x"
          yLabel="f(x) = x²"
          label={`The curve x squared, with the line through x = ${x0} and x = ${x0 + h}. Its slope is ${round(est)}; the true slope at ${x0} is ${exact}.`}
        >
          <defs>
            <clipPath id="calc-clip">
              <rect x={0} y={0} width={IW} height={IH} />
            </clipPath>
          </defs>
          <g clipPath="url(#calc-clip)">
            <polyline points={curve} className="chart-line s1" />
            <line {...line(exact)} className="calc-tangent" />
            <line {...line(est)} className="calc-secant" />
          </g>
          <circle cx={x(x0)} cy={y(fx(x0))} r={5} className="calc-pt" />
          <circle cx={x(x0 + h)} cy={y(fx(x0 + h))} r={5} className="calc-pt2" />
        </Frame>
      </ChartBox>
      <ul className="chart-legend">
        <li>
          <span className="chart-key line calc-key-secant" aria-hidden="true" />
          line through two points: slope <strong>{round(est)}</strong>
        </li>
        <li>
          <span className="chart-key line calc-key-tangent" aria-hidden="true" />
          tangent: slope <strong>{exact}</strong>
        </li>
      </ul>
      <pre className="nb-out calc-out" aria-live="polite">
        (f({x0} + {h}) - f({x0})) / {h} = ({round(fx(x0 + h))} - {round(fx(x0))}) / {h} = {round(est)}
      </pre>
      <figcaption className="viz-caption">
        {h >= 0.5
          ? "With a big step, the line cuts across the curve, and its slope is only a rough guess at how steep the curve is at x."
          : "As the step shrinks, the line through the two points turns into the tangent: the line that just touches the curve at x. Its slope is the derivative, here 2 × x."}
      </figcaption>
    </figure>
  );
}

/* ================================================================ Chain rule */

// One neuron's squared error: x=2, w=1.5, b=0.5, y=5.
type Node = { id: string; label: string; value: string; grad: string; formula: string };
const NODES: Node[] = [
  { id: "w", label: "w", value: "1.5", grad: "-6", formula: "∂L/∂w = ∂L/∂z × x = -3 × 2 = -6" },
  { id: "b", label: "b", value: "0.5", grad: "-3", formula: "∂L/∂b = ∂L/∂p × 1 = -3" },
  { id: "z", label: "z = w × x", value: "3", grad: "-3", formula: "∂L/∂z = ∂L/∂p × 1 = -3" },
  { id: "p", label: "p = z + b", value: "3.5", grad: "-3", formula: "∂L/∂p = ∂L/∂e × 1 = -3" },
  { id: "e", label: "e = p - y", value: "-1.5", grad: "-3", formula: "∂L/∂e = 2 × e = 2 × -1.5 = -3" },
  { id: "L", label: "L = e²", value: "2.25", grad: "1", formula: "∂L/∂L = 1: where the backward pass starts" },
];

type CStep = { show: string[]; grads: string[]; focus: string; note: string };
const CSTEPS: CStep[] = [
  { show: ["w", "b"], grads: [], focus: "w", note: "One neuron: input x = 2, weight w = 1.5, bias b = 0.5. The right answer is y = 5. Step forward to make the prediction and the loss." },
  { show: ["w", "b", "z"], grads: [], focus: "z", note: "Forward: multiply the input by the weight. z = 1.5 × 2 = 3." },
  { show: ["w", "b", "z", "p"], grads: [], focus: "p", note: "Forward: add the bias. The prediction is p = 3.5." },
  { show: ["w", "b", "z", "p", "e"], grads: [], focus: "e", note: "Forward: the error is the prediction minus the right answer: 3.5 - 5 = -1.5. The prediction is too low." },
  { show: ["w", "b", "z", "p", "e", "L"], grads: [], focus: "L", note: "Forward: square the error to get the loss, L = 2.25. Now go backwards to find how each number affects L." },
  { show: ["w", "b", "z", "p", "e", "L"], grads: ["L"], focus: "L", note: "Backward: start at the loss. Changing L changes L by the same amount, so its derivative is 1." },
  { show: ["w", "b", "z", "p", "e", "L"], grads: ["L", "e"], focus: "e", note: "Backward: the derivative of e² is 2e = -3. Negative means: make e bigger and the loss gets smaller." },
  { show: ["w", "b", "z", "p", "e", "L"], grads: ["L", "e", "p"], focus: "p", note: "Backward, chain rule: e = p - y changes one for one with p, so multiply by 1. Still -3." },
  { show: ["w", "b", "z", "p", "e", "L"], grads: ["L", "e", "p", "b", "z"], focus: "b", note: "Backward: p = z + b, so both z and b get -3 × 1 = -3." },
  { show: ["w", "b", "z", "p", "e", "L"], grads: ["L", "e", "p", "b", "z", "w"], focus: "w", note: "Backward: z = w × x, so a change in w is multiplied by x = 2. ∂L/∂w = -3 × 2 = -6. Both gradients are negative, so raising w and b lowers the loss." },
];

export function ChainRuleGraph() {
  const [i, setI] = useState(0);
  const s = CSTEPS[i];
  const last = CSTEPS.length - 1;
  const focus = NODES.find((n) => n.id === s.focus)!;
  return (
    <figure className="viz wide chain">
      <p className="viz-title">Forward to the loss, backward to the gradients</p>
      <ol className="chain-nodes" aria-live="polite">
        {NODES.map((n) => {
          const shown = s.show.includes(n.id);
          const g = s.grads.includes(n.id);
          return (
            <li key={n.id} className={`chain-node${n.id === s.focus ? " is-focus" : ""}${shown ? "" : " is-hidden"}`}>
              <span className="chain-label">{n.label}</span>
              <span className="chain-value">{shown ? n.value : "?"}</span>
              <span className={`chain-grad${g ? " is-on" : ""}`}>
                ∂L/∂{n.id} = {g ? n.grad : "?"}
              </span>
            </li>
          );
        })}
      </ol>
      {s.grads.includes(focus.id) && <p className="chain-formula">{focus.formula}</p>}
      <p className="viz-caption" aria-live="polite">
        {s.note}
      </p>
      <div className="controls">
        <button type="button" className="small-btn" disabled={i === 0} onClick={() => setI(i - 1)}>
          Back
        </button>
        <button type="button" className="small-btn primary" disabled={i === last} onClick={() => setI(i + 1)}>
          {i < 4 ? "Forward" : "Backward"}
        </button>
        <button type="button" className="small-btn" disabled={i === 0} onClick={() => setI(0)}>
          Reset
        </button>
      </div>
    </figure>
  );
}

/* ================================================================ Gradient descent */

const loss = (w: number) => toyX.reduce((s, x, k) => s + (w * x - toyY[k]) ** 2, 0) / toyX.length;
const grad = (w: number) => toyX.reduce((s, x, k) => s + 2 * (w * x - toyY[k]) * x, 0) / toyX.length;
const W_MIN = -1;
const W_MAX = 5;

const RATE_NOTES = [
  "A learning rate of 0.005 is too small: every step is safe, but it takes many to get anywhere.",
  "A learning rate of 0.05 is about right: big steps while the slope is steep, smaller ones as the bottom flattens out.",
  "A learning rate of 0.12 overshoots: each step jumps past the bottom to the other side. It still gets there, zigzagging.",
  "A learning rate of 0.14 is too big: every jump lands higher up than the last, and the loss explodes instead of shrinking.",
];

export function DescentPlayground() {
  const [rate, setRate] = useState(1);
  const [path, setPath] = useState<number[]>([0]);
  const box = useChartBox();
  const { IW } = box[1];
  const r = toyRates[rate];
  const x = lin(W_MIN, W_MAX, 0, IW);
  const y = lin(0, 60, IH, 0);
  const curve = Array.from({ length: 121 }, (_, i) => W_MIN + (i * (W_MAX - W_MIN)) / 120)
    .map((v) => `${x(v)},${y(Math.min(loss(v), 70))}`)
    .join(" ");
  const w = path[path.length - 1];
  const step = (n: number) => {
    const out = [...path];
    for (let k = 0; k < n; k++) {
      const cur = out[out.length - 1];
      if (!Number.isFinite(cur) || Math.abs(cur) > 1e6) break;
      out.push(cur - r * grad(cur));
    }
    setPath(out);
  };
  const off = w < W_MIN || w > W_MAX;
  const visible = path.filter((v) => v >= W_MIN && v <= W_MAX && loss(v) <= 60);

  return (
    <figure className="viz wide charts calc">
      <p className="viz-title">Rolling downhill on the loss</p>
      <div className="controls" style={{ marginTop: 0 }}>
        <div className="seg" role="group" aria-label="Learning rate">
          {toyRates.map((v, k) => (
            <button
              key={v}
              type="button"
              aria-pressed={k === rate}
              onClick={() => {
                setRate(k);
                setPath([0]);
              }}
            >
              rate {v}
            </button>
          ))}
        </div>
      </div>
      <ChartBox box={box}>
        <Frame
          x={x}
          y={y}
          xTicks={[-1, 0, 1, 2, 3, 4, 5]}
          yTicks={niceTicks(0, 60, 4)}
          xLabel="Weight w"
          yLabel="Loss (mean squared error)"
          label={`The loss for each weight is a U-shaped curve with its lowest point at w = ${toyBest}. Gradient descent with learning rate ${r} has taken ${path.length - 1} steps and is at w = ${round(w, 3)}.`}
        >
          <defs>
            <clipPath id="gd-clip">
              <rect x={0} y={0} width={IW} height={IH} />
            </clipPath>
          </defs>
          <g clipPath="url(#gd-clip)">
            <polyline points={curve} className="chart-line s1" />
            <line x1={x(toyBest)} x2={x(toyBest)} y1={0} y2={IH} className="calc-best" />
            {visible.slice(1).map((v, k) => {
              const prev = visible[k];
              return <line key={k} x1={x(prev)} y1={y(loss(prev))} x2={x(v)} y2={y(loss(v))} className="gd-jump" />;
            })}
            {visible.map((v, k) => (
              <circle key={k} cx={x(v)} cy={y(loss(v))} r={k === visible.length - 1 ? 6 : 4} className={k === visible.length - 1 ? "gd-now" : "gd-past"} />
            ))}
          </g>
        </Frame>
      </ChartBox>
      <p className="gd-status" aria-live="polite">
        Step {path.length - 1}: w = <code>{off ? (Math.abs(w) > 1e6 ? "far off the chart" : round(w, 3)) : round(w, 3)}</code>, loss ={" "}
        <code>{Math.abs(w) > 1e6 ? "enormous" : round(loss(w), 3)}</code>
        {off && Math.abs(w) <= 1e6 && " (off the chart)"}
      </p>
      <div className="controls">
        <button type="button" className="small-btn primary" onClick={() => step(1)} disabled={Math.abs(w) > 1e6}>
          Take a step
        </button>
        <button type="button" className="small-btn" onClick={() => step(10)} disabled={Math.abs(w) > 1e6}>
          10 steps
        </button>
        <button type="button" className="small-btn" disabled={path.length === 1} onClick={() => setPath([0])}>
          Reset
        </button>
      </div>
      <figcaption className="viz-caption">
        Each step moves w against the slope: <code>w = w - rate × gradient</code>. {RATE_NOTES[rate]} The dashed line marks the best weight, w = {toyBest}.
      </figcaption>
    </figure>
  );
}
