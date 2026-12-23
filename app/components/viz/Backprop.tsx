import { useEffect, useState, type ReactNode } from "react";

import { Bar, ChartBox, Frame, IH, lin, useChartBox } from "./Charts";

// Diagrams for Machine Learning > Neural Networks from Scratch > Backpropagation
// and Optimisers. The numbers come from the lessons' own worked example: one
// input, one neuron, x = 2, w = 1, b = 0, target y = 3.

/** Short numbers, with a real minus sign. */
const num = (v: number, digits = 2) => {
  const s = String(Number(v.toFixed(digits)));
  return s.startsWith("-") ? "−" + s.slice(1) : s;
};
/* ============================================================ Chain rule flow */

function Arrow({
  x1,
  y1,
  x2,
  y2,
  live = false,
  back = false,
}: {
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  live?: boolean;
  back?: boolean;
}) {
  const ang = Math.atan2(y2 - y1, x2 - x1);
  const h = 8;
  const a = 0.45;
  return (
    <g className={`bp-link ${live ? "is-live" : ""} ${back ? "is-back" : ""}`}>
      <line x1={x1} y1={y1} x2={x2} y2={y2} />
      <polygon
        points={`${x2},${y2} ${x2 - h * Math.cos(ang - a)},${y2 - h * Math.sin(ang - a)} ${x2 - h * Math.cos(ang + a)},${y2 - h * Math.sin(ang + a)}`}
      />
    </g>
  );
}

function Stage({ x, y, w, h, live = false, children }: { x: number; y: number; w: number; h: number; live?: boolean; children?: ReactNode }) {
  return (
    <g className={`bp-box ${live ? "is-live" : ""}`}>
      <rect x={x} y={y} width={w} height={h} rx={10} />
      {children}
    </g>
  );
}

function Chip({ x, y, w, label, value }: { x: number; y: number; w: number; label: string; value: string }) {
  return (
    <g className="bp-chip">
      <rect x={x} y={y} width={w} height={34} rx={17} />
      <text x={x + w / 2} y={y + 22} textAnchor="middle">
        {label} = {value}
      </text>
    </g>
  );
}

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
      <input type="range" min={min} max={max} step={step} value={value} onChange={(e) => set(Number(e.target.value))} />
    </label>
  );
}

export function ChainRuleFlow() {
  const [x, setX] = useState(2);
  const [w, setW] = useState(1);
  const [b, setB] = useState(0);
  const [y, setY] = useState(3);
  const [step, setStep] = useState(0);

  const reset = () => setStep(0);
  const z = w * x + b;
  const a = Math.max(0, z);
  const loss = (a - y) ** 2;
  const dLda = 2 * (a - y);
  const dadz = z > 0 ? 1 : 0;
  const grad = dLda * dadz * x;
  const lr = 0.1;
  const wNew = w - lr * grad;
  const zNew = wNew * x + b;
  const aNew = Math.max(0, zNew);
  const lossNew = (aNew - y) ** 2;

  const status = [
    `Forward pass: z = w·x + b = ${num(z)}, a = ReLU(z) = ${num(a)}, loss = (a − y)² = ${num(loss)}. Now walk the gradient back from the loss.`,
    `dL/da = 2(a − y) = ${num(dLda)}. A bigger output would ${dLda < 0 ? "lower" : "raise"} the loss, so this pushes a ${dLda < 0 ? "up" : "down"}.`,
    `da/dz = ${dadz}, because z = ${num(z)} is ${z > 0 ? "above" : "not above"} 0: ReLU ${z > 0 ? "passes the gradient through" : "blocks it"}.`,
    `dz/dw = x = ${num(x)}: nudging w by 1 moves z by ${num(x)}.`,
    `dL/dw = ${num(dLda)} × ${num(dadz)} × ${num(x)} = ${num(grad)}. With learning rate ${lr}, w becomes ${num(w)} − ${lr} × (${num(grad)}) = ${num(wNew)}. The loss falls from ${num(loss)} to ${num(lossNew)}.`,
  ][step];

  return (
    <figure className="viz wide bp">
      <p className="viz-title">One neuron, forward then backward</p>
      <div className="lf-sliders">
        <Slider label="input x" value={x} min={0} max={3} step={0.5} set={(v) => { setX(v); reset(); }} />
        <Slider label="weight w" value={w} min={-2} max={2} step={0.1} set={(v) => { setW(v); reset(); }} />
        <Slider label="bias b" value={b} min={-1} max={1} step={0.1} set={(v) => { setB(v); reset(); }} />
        <Slider label="target y" value={y} min={0} max={4} step={0.5} set={(v) => { setY(v); reset(); }} />
      </div>
      <svg viewBox="0 0 460 500" role="img" aria-label={`A diagram of one neuron. z equals ${num(z)}, a equals ${num(a)}, loss equals ${num(loss)}. ${status}`} className="bp-svg">
        <Chip x={28} y={30} w={88} label="x" value={num(x)} />
        <Chip x={136} y={30} w={88} label="w" value={num(w)} />
        <Chip x={244} y={30} w={88} label="b" value={num(b)} />

        <Arrow x1={72} y1={64} x2={158} y2={122} />
        <Arrow x1={180} y1={64} x2={226} y2={122} live={step === 3} back={step >= 3} />
        <Arrow x1={288} y1={64} x2={300} y2={122} />
        {step >= 3 && (
          <text x={238} y={98} className="bp-grad">
            dz/dw = x = {num(x)}
          </text>
        )}

        <Stage x={110} y={122} w={240} h={46} live={step >= 0 && step < 2}>
          <text x={230} y={150} textAnchor="middle">
            z = w·x + b = {num(z)}
          </text>
        </Stage>

        <Arrow x1={230} y1={168} x2={230} y2={230} live={step === 2} back={step >= 2} />
        {step >= 2 && (
          <text x={242} y={204} className="bp-grad">
            da/dz = {num(dadz)}
          </text>
        )}

        <Stage x={110} y={230} w={240} h={46} live={step === 2}>
          <text x={230} y={258} textAnchor="middle">
            a = ReLU(z) = {num(a)}
          </text>
        </Stage>

        <Arrow x1={230} y1={276} x2={230} y2={338} live={step === 1} back={step >= 1} />
        {step >= 1 && (
          <text x={242} y={312} className="bp-grad">
            dL/da = {num(dLda)}
          </text>
        )}

        <Stage x={110} y={338} w={240} h={46} live={step === 1 || step === 4}>
          <text x={230} y={366} textAnchor="middle">
            loss = (a − y)² = {num(loss)}
          </text>
        </Stage>

        <Chip x={372} y={344} w={72} label="y" value={num(y)} />
        <Arrow x1={372} y1={361} x2={352} y2={361} />

        {step === 4 && (
          <g className="bp-update">
            <text x={230} y={422} textAnchor="middle">
              dL/dw = {num(dLda)} × {num(dadz)} × {num(x)} = {num(grad)}
            </text>
            <text x={230} y={448} textAnchor="middle">
              w ← {num(w)} − {lr} × ({num(grad)}) = {num(wNew)}
            </text>
            <text x={230} y={474} textAnchor="middle">
              new loss = {num(lossNew)}
            </text>
          </g>
        )}
      </svg>
      <div className="controls">
        <button type="button" className="small-btn primary" onClick={() => setStep((s) => (s >= 4 ? 0 : s + 1))}>
          {step >= 4 ? "Start again" : step === 0 ? "Step backwards" : "Next piece"}
        </button>
        <button type="button" className="small-btn" onClick={reset} disabled={step === 0}>
          Reset
        </button>
        <span className="bp-step">step {step} of 4</span>
      </div>
      <p className="stat-status" aria-live="polite">
        {status}
      </p>
      <figcaption className="viz-caption">
        The gradient is the product of the small effects along the path from the
        weight to the loss. Change any slider and step through again: when
        z drops below 0, ReLU contributes 0 and the weight learns nothing.
      </figcaption>
    </figure>
  );
}

/* ======================================================= Backward pass order */

const CODE = [
  "dense1.forward(X)",
  "activation1.forward(dense1.output)",
  "dense2.forward(activation1.output)",
  "loss = loss_activation.forward(dense2.output, y)",
  "loss_activation.backward(loss_activation.output, y)",
  "dense2.backward(loss_activation.dinputs)",
  "activation1.backward(dense2.dinputs)",
  "dense1.backward(activation1.dinputs)",
  "dense1.weights -= learning_rate * dense1.dweights",
  "dense1.biases  -= learning_rate * dense1.dbiases",
  "dense2.weights -= learning_rate * dense2.dweights",
  "dense2.biases  -= learning_rate * dense2.dbiases",
];

type PipeStage = {
  node: number;
  fwd?: number;
  back?: number;
  code: number[];
  note: string;
};

const STAGES: PipeStage[] = [
  { node: 0, code: [], note: "A batch X enters: one row per sample, one column per feature." },
  { node: 1, fwd: 0, code: [0], note: "dense1 keeps its inputs, because it will need them for the weight gradient." },
  { node: 2, fwd: 1, code: [1], note: "ReLU keeps its inputs too: it must remember which neurons were on." },
  { node: 3, fwd: 2, code: [2], note: "dense2 turns the hidden layer into one score per class." },
  { node: 4, fwd: 3, code: [3], note: "softmax turns the scores into probabilities, and cross-entropy scores them." },
  { node: 4, back: 3, code: [4], note: "The combined backward pass is just prediction − target, divided by the batch size." },
  { node: 3, back: 2, code: [5], note: "dense2 sends three gradients back: its weights, its biases, and its inputs." },
  { node: 2, back: 1, code: [6], note: "ReLU passes the gradient only where its input was above 0, and blocks it elsewhere." },
  { node: 1, back: 0, code: [7], note: "dense1 finishes the chain: dinputs is no longer needed, but dweights and dbiases are." },
  { node: 1, code: [8, 9], note: "With both gradients known, the optimiser nudges dense1's weights and biases against them." },
  { node: 3, code: [10, 11], note: "The same update for dense2. One batch is done; the next forward pass starts again." },
];

const NODES = ["X", "Dense 1", "ReLU", "Dense 2", "Softmax + loss"];

export function BackwardPipeline() {
  const [step, setStep] = useState(0);
  const [playing, setPlaying] = useState(false);
  const stage = STAGES[step];

  useEffect(() => {
    if (!playing) return;
    const id = setInterval(() => {
      setStep((s) => (s >= STAGES.length - 1 ? s : s + 1));
    }, 1200);
    return () => clearInterval(id);
  }, [playing]);

  useEffect(() => {
    if (step >= STAGES.length - 1) setPlaying(false);
  }, [step]);

  const NW = 100;
  const GAP = 32;
  const X0 = 14;
  const NY = 78;
  const NH = 58;
  const left = (i: number) => X0 + i * (NW + GAP);

  return (
    <figure className="viz wide bp">
      <p className="viz-title">The training step, in the right order</p>
      <svg viewBox="0 0 660 220" role="img" aria-label={`Pipeline diagram. ${stage.note}`} className="bp-svg">
        {NODES.map((label, i) => (
          <g key={label} className={`bp-node ${stage.node === i ? "is-live" : ""}`}>
            <rect x={left(i)} y={NY} width={NW} height={NH} rx={10} />
            <text x={left(i) + NW / 2} y={NY + (label.includes("+") ? 26 : 34)} textAnchor="middle">
              {label.includes("+") ? "Softmax" : label}
            </text>
            {label.includes("+") && (
              <text x={left(i) + NW / 2} y={NY + 44} textAnchor="middle">
                + loss
              </text>
            )}
          </g>
        ))}
        {NODES.slice(0, -1).map((_, i) => (
          <g key={i}>
            <Arrow x1={left(i) + NW + 3} y1={NY + 20} x2={left(i + 1) - 3} y2={NY + 20} live={stage.fwd === i} />
            <Arrow x1={left(i + 1) - 3} y1={NY + 40} x2={left(i) + NW + 3} y2={NY + 40} live={stage.back === i} back />
          </g>
        ))}
        <text x={14} y={44} className="bp-legend">
          forward pass →
        </text>
        <text x={14} y={186} className="bp-legend">
          ← backward pass
        </text>
        <text x={14} y={208} className="bp-legend">
          the arrows below carry dvalues back through the same layers
        </text>
      </svg>
      <ol className="bp-code" aria-label="Training step code">
        {CODE.map((line, i) => {
          const at = stage.code.indexOf(i);
          const state = at === -1 ? (stage.code.length && i < Math.max(...stage.code) ? "done" : "") : "active";
          return (
            <li key={i} className={`code-line ${state}`}>
              {line}
            </li>
          );
        })}
      </ol>
      <div className="controls">
        <button
          type="button"
          className="small-btn primary"
          onClick={() => {
            if (!playing && step >= STAGES.length - 1) setStep(0);
            setPlaying((p) => !p);
          }}
        >
          {playing ? "Pause" : step >= STAGES.length - 1 ? "Play again" : "Play"}
        </button>
        <button type="button" className="small-btn" onClick={() => setStep((s) => (s >= STAGES.length - 1 ? 0 : s + 1))}>
          Step
        </button>
        <button type="button" className="small-btn" onClick={() => { setStep(0); setPlaying(false); }}>
          Reset
        </button>
        <span className="bp-step">
          {step + 1} of {STAGES.length}
        </span>
      </div>
      <p className="stat-status" aria-live="polite">
        {stage.note}
      </p>
      <figcaption className="viz-caption">
        Forward calls run left to right and stash what each layer will need.
        Backward calls run right to left, each one handing dvalues to the layer
        before it. The weight update comes last, once every gradient is known.
      </figcaption>
    </figure>
  );
}

/* ================================================= Prediction minus target */

const CLASSES = ["cat", "dog", "bird"];
const PRED = [0.2, 0.6, 0.2];
const TARGET = [0, 1, 0];

export function ErrorSubtraction() {
  const [stage, setStage] = useState(2);
  const box = useChartBox();
  const { IW } = box[1];
  const band = IW / CLASSES.length;
  const y = lin(-0.5, 1, IH, 0);
  const grad = PRED.map((p, i) => p - TARGET[i]);

  return (
    <figure className="viz wide charts bp">
      <p className="viz-title">prediction − target, class by class</p>
      <div className="ng-picks" role="group" aria-label="How much of the calculation to show">
        {["predictions", "and the target", "and the gradient"].map((label, i) => (
          <button key={label} type="button" aria-pressed={stage === i} onClick={() => setStage(i)}>
            {label}
          </button>
        ))}
      </div>
      <ChartBox box={box}>
        <Frame
          x={(i) => band * i + band / 2}
          y={y}
          xTicks={[0, 1, 2]}
          xTickLabel={(i) => CLASSES[i]}
          yTicks={[-0.5, 0, 0.5, 1]}
          xLabel="Class"
          yLabel="Probability, or gradient"
          label={`Grouped bars for three classes. Predictions are ${PRED.join(", ")}; the true class is dog. The gradient, prediction minus target, is ${grad.map((g) => num(g)).join(", ")}.`}
        >
          <line x1={0} x2={IW} y1={y(0)} y2={y(0)} className="chart-axis" />
          {CLASSES.map((c, i) => (
            <g key={c}>
              <g style={{ opacity: 1, transition: "opacity .4s" }}>
                <Bar x={band * i + band * 0.08} w={band * 0.22} y0={y(0)} y1={y(PRED[i])} className="chart-bar s1" title={`${c}: prediction ${PRED[i]}`} />
              </g>
              <g style={{ opacity: stage >= 1 ? 1 : 0, transition: "opacity .4s" }}>
                <Bar x={band * i + band * 0.39} w={band * 0.22} y0={y(0)} y1={y(TARGET[i])} className="chart-bar muted" title={`${c}: target ${TARGET[i]}`} />
              </g>
              <g style={{ opacity: stage >= 2 ? 1 : 0, transition: "opacity .4s" }}>
                <Bar x={band * i + band * 0.7} w={band * 0.22} y0={y(0)} y1={y(grad[i])} className="chart-bar s2" title={`${c}: gradient ${num(grad[i])}`} />
              </g>
            </g>
          ))}
        </Frame>
      </ChartBox>
      <ul className="chart-legend">
        <li><span className="chart-key dot s1" aria-hidden="true" />prediction</li>
        <li><span className="chart-key dot muted" aria-hidden="true" />target (one-hot)</li>
        <li><span className="chart-key dot s2" aria-hidden="true" />gradient = prediction − target</li>
      </ul>
      <p className="stat-status" aria-live="polite">
        {stage === 0 && "The network is fairly sure it is a dog: 0.6, against 0.2 for each of the others."}
        {stage === 1 && "The target is one-hot: 1 for the true class, 0 for every other."}
        {stage === 2 &&
          `Subtract: dog gets ${num(grad[1])}, so training pushes its probability up; cat and bird get +${num(grad[0])}, so they are pushed down. The size of each push is exactly how wrong that class is.`}
      </p>
      <figcaption className="viz-caption">
        Softmax couples every output to every other, and the loss contains a
        logarithm, but the chain rule through both collapses to this single
        subtraction.
      </figcaption>
    </figure>
  );
}
