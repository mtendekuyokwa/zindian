import { useState } from "react";

import { pyRepr } from "./py";

/* ---------- reading a traceback, bottom up ---------- */

type Part = "type" | "message" | "where" | "caller" | "header";

// A Colab traceback, simplified slightly (Colab also prints a file path).
const lines: { text: string; part?: Part; arrow?: boolean }[] = [
  { text: "ZeroDivisionError                Traceback (most recent call last)", part: "header" },
  { text: "<ipython-input-5> in <cell line: 4>()", part: "caller" },
  { text: "      2     return sum(numbers) / len(numbers)", part: "caller" },
  { text: "      3", part: "caller" },
  { text: "----> 4 print(average([]))", part: "caller", arrow: true },
  { text: "" },
  { text: "<ipython-input-5> in average(numbers)", part: "where" },
  { text: "      1 def average(numbers):", part: "where" },
  { text: "----> 2     return sum(numbers) / len(numbers)", part: "where", arrow: true },
  { text: "" },
];

const steps: { parts: Part[]; title: string; body: string }[] = [
  {
    parts: ["type"],
    title: "1. Start at the bottom: the error type",
    body: "ZeroDivisionError is the kind of problem: something was divided by zero. The type alone often tells you what went wrong.",
  },
  {
    parts: ["message"],
    title: "2. Then the message",
    body: "After the colon come the details. Here it's short. For a KeyError it would name the missing key; for a TypeError it says which types clashed.",
  },
  {
    parts: ["where"],
    title: "3. Where it broke",
    body: "The block just above is the line that failed: line 2, inside the function average. The arrow ----> points at it.",
  },
  {
    parts: ["caller"],
    title: "4. What led there",
    body: "The block above that is the line that called average: it passed an empty list, so len(numbers) was 0. The real bug is often here, not where Python stopped.",
  },
  {
    parts: ["header"],
    title: "5. Why bottom-up?",
    body: "\"Most recent call last\" means the steps are listed oldest first. The line that actually failed is always nearest the bottom, so start reading there.",
  },
];

export function TracebackAnatomy() {
  const [at, setAt] = useState(0);
  const step = steps[at];
  const on = (p?: Part) => !!p && step.parts.includes(p);

  return (
    <figure className="viz wide tb">
      <p className="viz-title">Read a traceback from the bottom up</p>
      <pre className="tb-pre" aria-label="A traceback">
        <code>
          {lines.map((l, i) => (
            <span key={i} className={`tb-line${on(l.part) ? " is-on" : ""}${l.arrow ? " is-arrow" : ""}`}>
              {l.text || " "}
              {"\n"}
            </span>
          ))}
          <span className="tb-line tb-last">
            <span className={on("type") ? "is-on" : ""}>ZeroDivisionError</span>
            {": "}
            <span className={on("message") ? "is-on" : ""}>division by zero</span>
          </span>
        </code>
      </pre>
      <div className="tb-explain" aria-live="polite">
        <p className="tb-title">{step.title}</p>
        <p>{step.body}</p>
      </div>
      <div className="controls">
        <button type="button" className="small-btn" disabled={at === 0} onClick={() => setAt((a) => Math.max(0, a - 1))}>
          Back
        </button>
        <button
          type="button"
          className="small-btn primary"
          disabled={at === steps.length - 1}
          onClick={() => setAt((a) => Math.min(steps.length - 1, a + 1))}
        >
          Next part
        </button>
      </div>
      <figcaption className="viz-caption">
        Colab's real tracebacks also show a file path, and the layout differs a
        little between versions. The parts, and the order to read them in, are
        the same.
      </figcaption>
    </figure>
  );
}

/* ---------- a cleaning function as a pipeline ---------- */

const RAW = ["12.5", " 12,5 ", "7mm", "4.0 mm", "TRACE", "N/A", "", "-999", "0"];

const code = [
  "def clean_rainfall(text):",
  "    t = text.strip().lower()",
  '    if t in ("", "n/a", "-999"):',
  "        return None",
  '    if t == "trace":',
  "        return 0.0",
  '    t = t.replace("mm", "").strip()',
  '    t = t.replace(",", ".")',
  "    return float(t)",
];

// The code line highlighted at each step (0 = nothing has run yet).
const stepLine = [0, 1, 2, 4, 6, 7, 8];

type State = { kind: "text"; value: string } | { kind: "done"; value: number | null; at: number };

function pyFloat(n: number) {
  return Number.isInteger(n) ? n.toFixed(1) : String(n);
}

function stateAfter(raw: string, step: number): State {
  let t = raw;
  if (step >= 1) t = t.trim().toLowerCase();
  if (step >= 2 && ["", "n/a", "-999"].includes(t)) return { kind: "done", value: null, at: 2 };
  if (step >= 3 && t === "trace") return { kind: "done", value: 0, at: 3 };
  if (step >= 4) t = t.replace("mm", "").trim();
  if (step >= 5) t = t.replace(",", ".");
  if (step >= 6) return { kind: "done", value: Number(t), at: 6 };
  return { kind: "text", value: t };
}

export function CleaningPipeline() {
  const [step, setStep] = useState(0);
  const last = stepLine.length - 1;

  return (
    <figure className="viz wide cp">
      <p className="viz-title">Nine messy values through one cleaning function</p>
      <div className="cp-grid">
        <ol className="cp-code">
          {code.map((l, i) => (
            <li
              key={i}
              className={`code-line${step > 0 && i === stepLine[step] ? " active" : ""}${
                (step === 2 && i === 3) || (step === 3 && i === 5) ? " checked" : ""
              }`}
            >
              {l}
            </li>
          ))}
        </ol>
        <ul className="cp-values" aria-live="polite">
          {RAW.map((raw, i) => {
            const s = stateAfter(raw, step);
            const justDone = s.kind === "done" && s.at === step;
            return (
              <li key={i} className={`cp-val${s.kind === "done" ? " is-done" : ""}${justDone ? " is-new" : ""}`}>
                <code className="cp-raw">{pyRepr(raw)}</code>
                <span className="cp-arrow" aria-hidden="true">
                  →
                </span>
                <code className="cp-now">
                  {s.kind === "text"
                    ? pyRepr(s.value)
                    : s.value === null
                      ? "None"
                      : pyFloat(s.value)}
                </code>
              </li>
            );
          })}
        </ul>
      </div>
      <p className="viz-caption" aria-live="polite">
        {step === 0 && "Each value starts as the text that was typed. Step through the function line by line."}
        {step === 1 && "strip() removes the spaces at both ends, and lower() means \"TRACE\", \"Trace\" and \"trace\" all look the same from now on."}
        {step === 2 && "Three ways of saying \"nobody recorded this\" become None, and the function stops for them."}
        {step === 3 && "\"trace\" means too little to measure, so it becomes 0.0."}
        {step === 4 && "Units are removed, wherever they are and whether or not there's a space."}
        {step === 5 && "A comma used as a decimal point becomes a dot, which is what float() expects."}
        {step === 6 && "Every remaining value is now plain number text, so float() succeeds for all of them."}
      </p>
      <div className="controls">
        <button type="button" className="small-btn" disabled={step === 0} onClick={() => setStep((s) => Math.max(0, s - 1))}>
          Back
        </button>
        <button
          type="button"
          className="small-btn primary"
          disabled={step === last}
          onClick={() => setStep((s) => Math.min(last, s + 1))}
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
