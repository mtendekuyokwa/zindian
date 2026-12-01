import { useState } from "react";

// Step through a short program and watch names get attached to values.
// The key moment: changing `price` afterwards does not change `total`.

type Value = { v: string; type: "int" | "float" | "str" };
type State = Record<string, Value>;

const program: { code: string; apply: (s: State) => State; note: string }[] = [
  {
    code: "price = 450",
    apply: (s) => ({ ...s, price: { v: "450", type: "int" } }),
    note: "Python creates the value 450 and attaches the name price to it. 450 is an int (a whole number).",
  },
  {
    code: "quantity = 3",
    apply: (s) => ({ ...s, quantity: { v: "3", type: "int" } }),
    note: "A second name, a second value.",
  },
  {
    code: "total = price * quantity",
    apply: (s) => ({ ...s, total: { v: "1350", type: "int" } }),
    note: "Python works out the right side first (450 × 3 = 1350), then attaches the name total to the result.",
  },
  {
    code: 'crop = "maize"',
    apply: (s) => ({ ...s, crop: { v: '"maize"', type: "str" } }),
    note: "Text in quotes is a str (string). Strings and numbers are different types.",
  },
  {
    code: "price = 500",
    apply: (s) => ({ ...s, price: { v: "500", type: "int" } }),
    note: "price now points at a new value. Look at total: still 1350. It was calculated once and does not update itself.",
  },
  {
    code: "average = total / quantity",
    apply: (s) => ({ ...s, average: { v: "450.0", type: "float" } }),
    note: "Dividing with / always gives a float (a number with a decimal point), even when it divides exactly.",
  },
];

export function VariableBoxes() {
  const [step, setStep] = useState(0); // number of lines run
  const state = program.slice(0, step).reduce<State>((s, line) => line.apply(s), {});
  const changed = step > 0 ? program[step - 1].code.split(" =")[0] : null;

  return (
    <figure className="viz wide vb">
      <p className="viz-title">Names and values</p>
      <div className="vb-grid">
        <ol className="vb-code" aria-label="Program">
          {program.map((line, i) => (
            <li
              key={line.code}
              className={`code-line${i === step - 1 ? " active" : i < step - 1 ? " done" : ""}`}
            >
              {line.code}
            </li>
          ))}
        </ol>
        <div className="vb-memory" aria-live="polite">
          <p className="mono-label">Memory</p>
          {Object.keys(state).length === 0 ? (
            <p className="vb-empty">Nothing yet. Press “Run next line”.</p>
          ) : (
            <ul>
              {Object.entries(state).map(([name, val]) => (
                <li key={name} className={name === changed ? "is-changed" : ""}>
                  <span className="vb-name">{name}</span>
                  <svg width="28" height="12" viewBox="0 0 28 12" aria-hidden="true">
                    <path d="M1 6h22M18 1l5 5-5 5" fill="none" stroke="currentColor" strokeWidth="1.6" />
                  </svg>
                  <span className="vb-value">{val.v}</span>
                  <span className={`vb-type t-${val.type}`}>{val.type}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
      <p className="viz-caption" aria-live="polite">
        {step === 0 ? "Six lines of Python. Run them one at a time." : program[step - 1].note}
      </p>
      <div className="controls">
        <button type="button" className="small-btn" disabled={step === 0} onClick={() => setStep((s) => Math.max(0, s - 1))}>
          Back
        </button>
        <button
          type="button"
          className="small-btn primary"
          disabled={step === program.length}
          onClick={() => setStep((s) => Math.min(program.length, s + 1))}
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
