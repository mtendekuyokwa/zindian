import { useState } from "react";

// Asking for help: tick the parts of a good question and watch the message
// someone would actually receive get better.

const parts = [
  {
    id: "goal",
    label: "What you're trying to do",
    text: "I'm trying to work out the average maize price for Lilongwe from a list of prices.",
  },
  {
    id: "code",
    label: "Your code, as text (not a photo)",
    text: "```\nprices = [\"450\", \"480\", \"520\"]\naverage = sum(prices) / len(prices)\n```",
  },
  {
    id: "error",
    label: "The exact error message",
    text: "TypeError: unsupported operand type(s) for +: 'int' and 'str'",
  },
  {
    id: "expected",
    label: "What you expected instead",
    text: "I expected 483.33.",
  },
  {
    id: "tried",
    label: "What you've already tried",
    text: "I searched the error and read that it means I'm mixing numbers and text, but I can't see where the text is.",
  },
] as const;

const verdicts = [
  "Nobody can help with this yet. Expect “what's the problem?” and a long wait.",
  "Helpers will have to ask several follow-up questions first.",
  "Getting there. Someone could guess, but might guess wrong.",
  "Good. Most people could help with this.",
  "Very good. This will probably get a useful answer quickly.",
  "Excellent. Someone can spot the fix in seconds: the prices are strings, not numbers.",
];

export function QuestionBuilder() {
  const [on, setOn] = useState<Set<string>>(new Set());
  const toggle = (id: string) =>
    setOn((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });

  const included = parts.filter((p) => on.has(p.id));
  const score = included.length;

  return (
    <figure className="viz wide qb">
      <p className="viz-title">Build a better question</p>
      <div className="qb-grid">
        <fieldset className="qb-parts">
          <legend className="mono-label">Include…</legend>
          {parts.map((p) => (
            <label key={p.id} className="qb-part">
              <input type="checkbox" checked={on.has(p.id)} onChange={() => toggle(p.id)} />
              <span>{p.label}</span>
            </label>
          ))}
        </fieldset>
        <div className="qb-message" aria-live="polite">
          <p className="mono-label">The message people see</p>
          <div className="qb-bubble">
            <p>Hi everyone, my code doesn't work. Can someone help?</p>
            {included.map((p) =>
              p.text.startsWith("```") ? (
                <pre key={p.id}>
                  <code>{p.text.replace(/```\n?/g, "").trim()}</code>
                </pre>
              ) : (
                <p key={p.id}>{p.text}</p>
              ),
            )}
          </div>
          <div className="qb-meter" aria-hidden="true">
            {parts.map((p, i) => (
              <span key={p.id} className={i < score ? "is-on" : ""} />
            ))}
          </div>
          <p className="qb-verdict">{verdicts[score]}</p>
        </div>
      </div>
    </figure>
  );
}
