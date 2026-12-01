import { useState } from "react";

// Indexing and slicing a list, and looking things up in a dictionary.

const prices = [450, 480, 520, 610, 590];

export function ListExplorer() {
  const [mode, setMode] = useState<"index" | "slice">("index");
  const [idx, setIdx] = useState(0);
  const [start, setStart] = useState(1);
  const [stop, setStop] = useState(3);
  const n = prices.length;

  const pos = idx < 0 ? n + idx : idx;
  const selected = (i: number) =>
    mode === "index" ? i === pos : i >= start && i < stop;
  const sliceResult = prices.slice(start, stop);

  return (
    <figure className="viz wide lx">
      <p className="viz-title">Indexes start at 0</p>
      <div className="seg" role="group" aria-label="Choose a mode">
        <button type="button" aria-pressed={mode === "index"} onClick={() => setMode("index")}>
          One item
        </button>
        <button type="button" aria-pressed={mode === "slice"} onClick={() => setMode("slice")}>
          A slice
        </button>
      </div>

      <div className="lx-row" role="list">
        {prices.map((p, i) => (
          <div key={i} role="listitem" className={`lx-cell${selected(i) ? " is-on" : ""}`}>
            <span className="lx-idx">{i}</span>
            <span className="lx-val">{p}</span>
            <span className="lx-neg">{i - n}</span>
          </div>
        ))}
      </div>

      {mode === "index" ? (
        <div className="controls">
          <label className="lx-pick">
            <span className="mono-label">Index</span>
            <select value={idx} onChange={(e) => setIdx(Number(e.target.value))}>
              {[0, 1, 2, 3, 4, -1, -2, -3, -4, -5].map((v) => (
                <option key={v} value={v}>
                  {v}
                </option>
              ))}
            </select>
          </label>
          <code className="lx-out" aria-live="polite">
            prices[{idx}] → {prices[pos]}
          </code>
        </div>
      ) : (
        <div className="controls">
          <label className="lx-pick">
            <span className="mono-label">Start</span>
            <select
              value={start}
              onChange={(e) => {
                const s = Number(e.target.value);
                setStart(s);
                if (stop < s) setStop(s);
              }}
            >
              {[0, 1, 2, 3, 4, 5].map((v) => (
                <option key={v} value={v}>
                  {v}
                </option>
              ))}
            </select>
          </label>
          <label className="lx-pick">
            <span className="mono-label">Stop</span>
            <select value={stop} onChange={(e) => setStop(Number(e.target.value))}>
              {[0, 1, 2, 3, 4, 5].filter((v) => v >= start).map((v) => (
                <option key={v} value={v}>
                  {v}
                </option>
              ))}
            </select>
          </label>
          <code className="lx-out" aria-live="polite">
            prices[{start}:{stop}] → [{sliceResult.join(", ")}]
          </code>
        </div>
      )}
      <figcaption className="viz-caption">
        {mode === "index"
          ? "The top number is each item's index. Negative indexes (bottom) count from the end, so -1 is always the last item."
          : "A slice includes the start index but stops just before the stop index, so prices[1:3] has 3 − 1 = 2 items."}
      </figcaption>
    </figure>
  );
}

const market = { name: "Lilongwe", crop: "maize", price: 520, unit: "MWK per kg" } as const;
type Key = keyof typeof market;

export function DictLookup() {
  const [key, setKey] = useState<Key>("price");
  const keys = Object.keys(market) as Key[];
  const value = market[key];
  const shown = typeof value === "string" ? `"${value}"` : String(value);

  return (
    <figure className="viz wide dl">
      <p className="viz-title">A dictionary looks values up by name</p>
      <pre className="dl-code">
        <code>
          {"market = {\n"}
          {keys.map((k, i) => {
            const v = market[k];
            const vs = typeof v === "string" ? `"${v}"` : String(v);
            return (
              <span key={k} className={k === key ? "dl-hit" : ""}>
                {`    "${k}": ${vs}${i < keys.length - 1 ? "," : ""}\n`}
              </span>
            );
          })}
          {"}"}
        </code>
      </pre>
      <div className="controls">
        <div className="seg" role="group" aria-label="Choose a key">
          {keys.map((k) => (
            <button key={k} type="button" aria-pressed={k === key} onClick={() => setKey(k)}>
              "{k}"
            </button>
          ))}
        </div>
      </div>
      <p className="lx-out-line" aria-live="polite">
        <code>
          market["{key}"] → {shown}
        </code>
      </p>
      <figcaption className="viz-caption">
        Lists are good when order matters; dictionaries are good when you want to
        find something by its name. Asking for a key that isn't there, like
        market["rice"], raises a KeyError.
      </figcaption>
    </figure>
  );
}
