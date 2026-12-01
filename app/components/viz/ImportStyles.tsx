import { useState } from "react";

// What each way of importing actually gives you: which names exist in your
// notebook afterwards, and so which lines of code work.

const styles = [
  { code: "import math", names: ["math"] },
  { code: "from math import sqrt", names: ["sqrt"] },
  { code: "import math as m", names: ["m"] },
] as const;

const moduleNames = ["sqrt", "ceil", "floor", "pi"];

const tries = [
  { code: "math.sqrt(16)", needs: "math", result: "4.0" },
  { code: "sqrt(16)", needs: "sqrt", result: "4.0" },
  { code: "m.sqrt(16)", needs: "m", result: "4.0" },
  { code: "math.pi", needs: "math", result: "3.141592653589793" },
];

export function ImportStyles() {
  const [i, setI] = useState(0);
  const style = styles[i];
  const has = (name: string) => (style.names as readonly string[]).includes(name);

  return (
    <figure className="viz wide imp">
      <p className="viz-title">Each kind of import gives your notebook different names</p>
      <div className="seg" role="group" aria-label="Choose an import">
        {styles.map((s, n) => (
          <button key={s.code} type="button" aria-pressed={n === i} onClick={() => setI(n)}>
            <code>{s.code}</code>
          </button>
        ))}
      </div>

      <div className="imp-grid">
        <div className="imp-box">
          <p className="mono-label">The math module</p>
          <ul className="imp-names">
            {moduleNames.map((n) => (
              <li key={n} className={has("sqrt") && n === "sqrt" ? "is-on" : has("math") || has("m") ? "is-reachable" : ""}>
                {n}
              </li>
            ))}
          </ul>
        </div>
        <div className="imp-arrow" aria-hidden="true">
          <svg width="40" height="16" viewBox="0 0 40 16">
            <path d="M2 8h34M30 3l6 5-6 5" fill="none" stroke="currentColor" strokeWidth="1.6" />
          </svg>
        </div>
        <div className="imp-box imp-yours">
          <p className="mono-label">New names in your notebook</p>
          <ul className="imp-names" aria-live="polite">
            {style.names.map((n) => (
              <li key={n} className="is-on">
                {n}
              </li>
            ))}
          </ul>
        </div>
      </div>

      <ol className="imp-tries">
        {tries.map((t) => {
          const ok = has(t.needs);
          return (
            <li key={t.code} className={ok ? "is-ok" : "is-err"}>
              <code>{t.code}</code>
              <span className="imp-result">
                {ok ? `→ ${t.result}` : `NameError: name '${t.needs}' is not defined`}
              </span>
            </li>
          );
        })}
      </ol>
      <figcaption className="viz-caption">
        {i === 0 &&
          "import math gives you one name, math. Everything inside it is reached with a dot: math.sqrt, math.pi."}
        {i === 1 &&
          "from math import sqrt copies just sqrt into your notebook. Shorter to type, but math itself isn't defined, and neither is anything else from it."}
        {i === 2 &&
          "import math as m is the same as import math, under a shorter name. You'll see this all the time: import numpy as np, import pandas as pd."}
      </figcaption>
    </figure>
  );
}
