import { useState } from "react";

/* ---------- if / elif / else with a live input ---------- */

export function IfElseFlow() {
  const [rain, setRain] = useState(18);
  const branch = rain >= 25 ? 0 : rain >= 10 ? 1 : 2;
  const advice = ["Plant now", "Wait a few days", "Too dry to plant"][branch];

  // Which code lines run for each branch (0-based line indexes).
  const lines = [
    "if rainfall_mm >= 25:",
    '    advice = "Plant now"',
    "elif rainfall_mm >= 10:",
    '    advice = "Wait a few days"',
    "else:",
    '    advice = "Too dry to plant"',
  ];
  const checked = branch === 0 ? [0] : branch === 1 ? [0, 2] : [0, 2, 4];
  const ran = branch * 2 + 1;

  return (
    <figure className="viz wide ifflow">
      <p className="viz-title">Python checks each condition in order, and stops at the first true one</p>
      <label className="ifflow-input">
        <span>
          <code>rainfall_mm = {rain}</code>
        </span>
        <input
          type="range"
          min={0}
          max={50}
          value={rain}
          onChange={(e) => setRain(Number(e.target.value))}
          aria-label="Rainfall in millimetres"
        />
      </label>
      <ol className="ifflow-code">
        {lines.map((l, i) => (
          <li
            key={l}
            className={`code-line${i === ran ? " active" : checked.includes(i) ? " checked" : ""}`}
          >
            {l}
            {checked.includes(i) && i < 4 && (
              <span className="ifflow-eval">
                {i === 0
                  ? `${rain} >= 25 is ${rain >= 25 ? "True" : "False"}`
                  : `${rain} >= 10 is ${rain >= 10 ? "True" : "False"}`}
              </span>
            )}
          </li>
        ))}
      </ol>
      <p className="ifflow-result" aria-live="polite">
        advice = <strong>"{advice}"</strong>
      </p>
      <figcaption className="viz-caption">
        Drag the slider. Grey lines were checked; the yellow line is the one that
        ran. Everything below it is skipped. (The planting rule is made up for
        this example.)
      </figcaption>
    </figure>
  );
}

/* ---------- a for loop, one iteration at a time ---------- */

const prices = [450, 480, 520, 610];

export function LoopStepper() {
  // step 0: before loop (total = 0). steps 1..n: after iteration n.
  const [step, setStep] = useState(0);
  const n = prices.length;
  const total = prices.slice(0, step).reduce((a, b) => a + b, 0);
  const current = step > 0 ? prices[step - 1] : null;
  const max = prices.reduce((a, b) => a + b, 0);
  const finished = step === n;

  const activeLine = step === 0 ? 1 : finished ? 4 : 3;
  const code = [
    "prices = [450, 480, 520, 610]",
    "total = 0",
    "for p in prices:",
    "    total = total + p",
    "print(total)",
  ];

  return (
    <figure className="viz wide loop">
      <p className="viz-title">A for loop, one turn at a time</p>
      <div className="loop-grid">
        <ol className="loop-code">
          {code.map((l, i) => (
            <li key={l} className={`code-line${i === activeLine ? " active" : ""}`}>
              {l}
            </li>
          ))}
        </ol>
        <div aria-live="polite">
          <div className="loop-items">
            {prices.map((p, i) => (
              <span
                key={i}
                className={`loop-item${i === step - 1 ? " is-current" : i < step - 1 ? " is-done" : ""}`}
              >
                {p}
              </span>
            ))}
          </div>
          <dl className="loop-vars">
            <div>
              <dt>p</dt>
              <dd>{current ?? "—"}</dd>
            </div>
            <div>
              <dt>total</dt>
              <dd>{total}</dd>
            </div>
          </dl>
          <div className="loop-bar" aria-hidden="true">
            {prices.slice(0, step).map((p, i) => (
              <span
                key={i}
                style={{ width: `${(p / max) * 100}%` }}
                className={i === step - 1 ? "is-current" : ""}
              />
            ))}
          </div>
          {finished && <pre className="nb-out">{total}</pre>}
        </div>
      </div>
      <p className="viz-caption" aria-live="polite">
        {step === 0
          ? "total starts at 0. The loop will run once for each of the 4 prices."
          : finished
            ? `The loop has run 4 times. print shows ${total}.`
            : `Turn ${step}: p is ${current}, so total becomes ${total - current!} + ${current} = ${total}.`}
      </p>
      <div className="controls">
        <button type="button" className="small-btn" disabled={step === 0} onClick={() => setStep((s) => Math.max(0, s - 1))}>
          Back
        </button>
        <button
          type="button"
          className="small-btn primary"
          disabled={finished}
          onClick={() => setStep((s) => Math.min(n, s + 1))}
        >
          Next turn
        </button>
        <button type="button" className="small-btn" disabled={step === 0} onClick={() => setStep(0)}>
          Reset
        </button>
      </div>
    </figure>
  );
}
