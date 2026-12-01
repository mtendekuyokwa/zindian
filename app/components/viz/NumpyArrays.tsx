import { useState } from "react";

// The same operation on a Python list and on a NumPy array. Outputs are
// exactly what print() shows (checked against NumPy 2.0 and 2.4, Colab in November 2026).

const values = [450, 480, 520];

type Outcome = { cells?: (string | number)[]; faded?: number; printed: string; error?: string };

const ops: { label: string; list: Outcome; array: Outcome; caption: string }[] = [
  {
    label: "* 2",
    list: { cells: [...values, ...values], faded: 3, printed: "[450, 480, 520, 450, 480, 520]" },
    array: { cells: [900, 960, 1040], printed: "[ 900  960 1040]" },
    caption:
      "Multiplying a list repeats it. Multiplying an array multiplies every value. Same symbol, completely different meaning: this is the most common surprise.",
  },
  {
    label: "+ 10",
    list: { printed: "", error: 'TypeError: can only concatenate list (not "int") to list' },
    array: { cells: [460, 490, 530], printed: "[460 490 530]" },
    caption: "+ on a list means joining two lists, so adding a number fails. On an array, 10 is added to every value.",
  },
  {
    label: "> 500",
    list: { printed: "", error: "TypeError: '>' not supported between instances of 'list' and 'int'" },
    array: { cells: ["False", "False", "True"], printed: "[False False  True]" },
    caption:
      "A comparison on an array checks every value and gives back an array of True and False. You'll use these to filter data in the next lesson.",
  },
];

function Side({ title, code, outcome }: { title: string; code: string; outcome: Outcome }) {
  return (
    <div className={`lva-side${outcome.error ? " is-err" : ""}`}>
      <p className="mono-label">{title}</p>
      <code className="lva-code">{code}</code>
      {outcome.error ? (
        <p className="lva-error">{outcome.error}</p>
      ) : (
        <>
          <div className="lva-cells">
            {outcome.cells!.map((c, i) => (
              <span
                key={i}
                className={`lva-cell${outcome.faded !== undefined && i >= outcome.faded ? " is-faded" : ""}${
                  c === "True" ? " is-true" : ""
                }`}
              >
                {c}
              </span>
            ))}
          </div>
          <p className="lva-printed">
            <span className="mono-label">print shows</span> <code>{outcome.printed}</code>
          </p>
        </>
      )}
    </div>
  );
}

export function ListVsArray() {
  const [i, setI] = useState(0);
  const op = ops[i];
  return (
    <figure className="viz wide lva">
      <p className="viz-title">Same operator, different result</p>
      <div className="seg" role="group" aria-label="Choose an operation">
        {ops.map((o, n) => (
          <button key={o.label} type="button" aria-pressed={n === i} onClick={() => setI(n)}>
            <code>{o.label}</code>
          </button>
        ))}
      </div>
      <div className="lva-grid" aria-live="polite">
        <Side title="A Python list" code={`[450, 480, 520] ${op.label}`} outcome={op.list} />
        <Side title="A NumPy array" code={`np.array([450, 480, 520]) ${op.label}`} outcome={op.array} />
      </div>
      <figcaption className="viz-caption">{op.caption}</figcaption>
    </figure>
  );
}
