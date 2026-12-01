import { useState } from "react";

// A tiny fake notebook. Cells can be run in any order, and the output depends
// on the order you ran them in — not the order they appear on the page.
// This is the most common source of confusion for new notebook users.

type Cell = { id: number; code: string; run: (vars: Record<string, string>) => { vars: Record<string, string>; out?: string } };

const cells: Cell[] = [
  {
    id: 0,
    code: 'crop = "maize"',
    run: (v) => ({ vars: { ...v, crop: "maize" } }),
  },
  {
    id: 1,
    code: "print(crop)",
    run: (v) =>
      "crop" in v
        ? { vars: v, out: v.crop }
        : { vars: v, out: "NameError: name 'crop' is not defined" },
  },
  {
    id: 2,
    code: 'crop = "beans"',
    run: (v) => ({ vars: { ...v, crop: "beans" } }),
  },
];

export function NotebookRunOrder() {
  const [vars, setVars] = useState<Record<string, string>>({});
  const [counts, setCounts] = useState<(number | null)[]>([null, null, null]);
  const [outs, setOuts] = useState<(string | null)[]>([null, null, null]);
  const [counter, setCounter] = useState(0);

  function run(i: number) {
    const result = cells[i].run(vars);
    const n = counter + 1;
    setCounter(n);
    setVars(result.vars);
    setCounts((c) => c.map((x, j) => (j === i ? n : x)));
    setOuts((o) => o.map((x, j) => (j === i ? result.out ?? null : x)));
  }

  function restart() {
    setVars({});
    setCounts([null, null, null]);
    setOuts([null, null, null]);
    setCounter(0);
  }

  return (
    <figure className="viz wide nb">
      <p className="viz-title">Run the cells in different orders</p>
      <div className="nb-cells">
        {cells.map((c, i) => (
          <div key={c.id} className="nb-cell">
            <button
              type="button"
              className="nb-run"
              onClick={() => run(i)}
              aria-label={`Run cell ${i + 1}: ${c.code}`}
            >
              <svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true">
                <path d="M5 3.5v9l7.5-4.5z" fill="currentColor" />
              </svg>
            </button>
            <span className="nb-count" aria-label={counts[i] ? `Run number ${counts[i]}` : "Not run yet"}>
              [{counts[i] ?? " "}]
            </span>
            <div className="nb-body">
              <code className="nb-code">{c.code}</code>
              {outs[i] !== null && (
                <pre className={`nb-out${outs[i]!.startsWith("NameError") ? " is-error" : ""}`}>{outs[i]}</pre>
              )}
            </div>
          </div>
        ))}
      </div>
      <div className="controls">
        <button type="button" className="small-btn" onClick={restart}>
          Restart session
        </button>
        <span className="mono-label" aria-live="polite">
          Memory: {Object.keys(vars).length === 0 ? "empty" : `crop = "${vars.crop}"`}
        </span>
      </div>
      <figcaption className="viz-caption">
        Try: run cell 2 first (error), then 1, then 2 (maize). Now run 3, then 2
        again. Cell 2 prints “beans” even though “maize” is written above it. The
        numbers in brackets show the order cells really ran.
      </figcaption>
    </figure>
  );
}
