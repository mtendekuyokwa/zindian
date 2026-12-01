import { useState } from "react";

// Two pictures for "Why AI matters here".

/* ---------- 1. AI ⊃ machine learning ⊃ deep learning ---------- */

const rings = [
  {
    id: "ai",
    label: "Artificial intelligence",
    text: "Any computer system doing something we'd call intelligent: planning a route, playing chess, answering questions. Some AI is hand-written rules; most modern AI is learned.",
    example: "A route planner in a maps app.",
  },
  {
    id: "ml",
    label: "Machine learning",
    text: "AI that learns patterns from examples instead of being given rules. You show it data; it works out the rule. This is what you'll learn to build.",
    example: "Predicting a crop's price next month from past prices and rainfall.",
  },
  {
    id: "dl",
    label: "Deep learning",
    text: "Machine learning with neural networks: many layers of simple maths units. Behind speech recognition, translation and image recognition.",
    example: "Turning spoken Chichewa into written text.",
  },
  {
    id: "genai",
    label: "Generative AI",
    text: "Deep learning models that produce new text, images or audio. Chat assistants are large language models, trained on huge amounts of text.",
    example: "A chat assistant that answers in your language.",
  },
] as const;

export function AIScope() {
  const [sel, setSel] = useState<(typeof rings)[number]["id"]>("ml");
  const current = rings.find((r) => r.id === sel)!;
  // Concentric circles drawn bottom-aligned so each label sits in its band.
  const sizes = [300, 228, 156, 88];

  return (
    <figure className="viz wide aiscope">
      <p className="viz-title">Where machine learning fits</p>
      <div className="aiscope-grid">
        <svg viewBox="0 0 320 320" role="group" aria-label="Nested circles: AI contains machine learning, which contains deep learning, which contains generative AI">
          {rings.map((r, i) => {
            const d = sizes[i];
            const cy = 310 - d / 2;
            const active = r.id === sel;
            return (
              <g
                key={r.id}
                role="button"
                tabIndex={0}
                aria-pressed={active}
                aria-label={r.label}
                onClick={() => setSel(r.id)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    setSel(r.id);
                  }
                }}
                style={{ cursor: "pointer" }}
              >
                <circle
                  cx={160}
                  cy={cy}
                  r={d / 2}
                  style={{
                    fill: active ? "var(--accent)" : i % 2 === 0 ? "var(--sunken)" : "var(--surface)",
                    stroke: active ? "var(--ink)" : "var(--line)",
                    strokeWidth: active ? 2 : 1.5,
                    transition: "fill .2s",
                  }}
                />
                <text
                  x={160}
                  y={310 - d + (i === rings.length - 1 ? d / 2 + 5 : 24)}
                  textAnchor="middle"
                  style={{
                    fontSize: 13,
                    fontWeight: 600,
                    fill: active ? "var(--accent-ink)" : "var(--ink)",
                    pointerEvents: "none",
                  }}
                >
                  {i === rings.length - 1 ? "Gen AI" : r.label}
                </text>
              </g>
            );
          })}
        </svg>
        <div aria-live="polite">
          <p className="aiscope-label">{current.label}</p>
          <p className="aiscope-text">{current.text}</p>
          <p className="aiscope-eg">
            <span className="mono-label">Example</span>
            <br />
            {current.example}
          </p>
          <div className="seg" role="group" aria-label="Choose a term" style={{ marginTop: 16 }}>
            {rings.map((r) => (
              <button key={r.id} type="button" aria-pressed={r.id === sel} onClick={() => setSel(r.id)}>
                {r.id === "genai" ? "Gen AI" : r.label.split(" ")[0]}
              </button>
            ))}
          </div>
        </div>
      </div>
    </figure>
  );
}

/* ---------- 2. Writing rules vs learning rules ---------- */

export function RulesVsLearning() {
  const [mode, setMode] = useState<"rules" | "learn">("rules");
  const rules = mode === "rules";

  return (
    <figure className="viz wide rvl">
      <p className="viz-title">Two ways to spot a scam SMS</p>
      <div className="seg" role="group" aria-label="Choose an approach">
        <button type="button" aria-pressed={rules} onClick={() => setMode("rules")}>
          Write the rules
        </button>
        <button type="button" aria-pressed={!rules} onClick={() => setMode("learn")}>
          Learn the rules
        </button>
      </div>

      <div className="rvl-flow" aria-live="polite">
        <div className="rvl-inputs">
          {rules ? (
            <>
              <div className="rvl-box">
                <span className="mono-label">Rules you write</span>
                <code>if "you have won" in sms: scam</code>
                <code>if "send PIN" in sms: scam</code>
              </div>
              <div className="rvl-box">
                <span className="mono-label">Data</span>
                <span>A new SMS</span>
              </div>
            </>
          ) : (
            <>
              <div className="rvl-box">
                <span className="mono-label">Data</span>
                <span>10,000 old SMS messages</span>
              </div>
              <div className="rvl-box">
                <span className="mono-label">Answers</span>
                <span>Each one labelled “scam” or “fine” by a person</span>
              </div>
            </>
          )}
        </div>
        <div className="rvl-arrow" aria-hidden="true">
          <svg viewBox="0 0 40 24" width="40" height="24">
            <path d="M2 12h32M26 4l8 8-8 8" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </div>
        <div className={`rvl-box rvl-engine${rules ? "" : " is-learn"}`}>
          <span className="mono-label">{rules ? "Program" : "Training"}</span>
          <span>{rules ? "Checks each rule in turn" : "Finds the patterns that separate scams from real messages"}</span>
        </div>
        <div className="rvl-arrow" aria-hidden="true">
          <svg viewBox="0 0 40 24" width="40" height="24">
            <path d="M2 12h32M26 4l8 8-8 8" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </div>
        <div className="rvl-box rvl-out">
          <span className="mono-label">Output</span>
          <span>{rules ? "Answers: scam or fine" : "A model: rules nobody had to write"}</span>
        </div>
      </div>
      <figcaption className="viz-caption">
        {rules
          ? "Scammers change their wording, and every new trick needs a new rule written by hand."
          : "Show the model new labelled examples and it learns the new tricks too. That is machine learning."}
      </figcaption>
    </figure>
  );
}
