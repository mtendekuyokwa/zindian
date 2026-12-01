import { useState } from "react";

// "What to do when you're stuck", as a path you click through.

const steps = [
  {
    title: "You're stuck",
    body: "An error you don't understand, or code that runs but gives the wrong answer.",
  },
  {
    title: "Research it",
    body: "Read the error message slowly. Search it, with the library name. Check the documentation. Give it 20–30 focused minutes.",
  },
  {
    title: "Take a break",
    body: "Walk, eat, sleep on it. Diffuse mode keeps working on the problem while you rest. Many problems solve themselves the next morning.",
  },
  {
    title: "Ask for help",
    body: "Post in the chapter group or on Zindi. Include your code, the full error and what you've already tried.",
  },
];

export function StuckFlow() {
  const [at, setAt] = useState(0);
  const [solved, setSolved] = useState(false);
  const last = at === steps.length - 1;

  return (
    <figure className="viz wide stuck">
      <p className="viz-title">When you're stuck</p>
      <ol className="stuck-steps">
        {steps.map((s, i) => (
          <li
            key={s.title}
            className={[
              "stuck-step",
              i === at && !solved ? "is-current" : "",
              i < at || (solved && i <= at) ? "is-past" : "",
            ].join(" ")}
            aria-current={i === at && !solved ? "step" : undefined}
          >
            <span className="stuck-n" aria-hidden="true">
              {i + 1}
            </span>
            <span className="stuck-title">{s.title}</span>
            <span className="stuck-body">{s.body}</span>
          </li>
        ))}
      </ol>
      <div className="controls" aria-live="polite">
        {solved ? (
          <>
            <span className="stuck-result">
              Solved at step {at + 1}. Write down what fixed it — future you
              will hit the same problem.
            </span>
            <button
              type="button"
              className="small-btn"
              onClick={() => {
                setAt(0);
                setSolved(false);
              }}
            >
              Start again
            </button>
          </>
        ) : (
          <>
            {at > 0 && (
              <button type="button" className="small-btn primary" onClick={() => setSolved(true)}>
                That fixed it
              </button>
            )}
            {!last ? (
              <button type="button" className="small-btn" onClick={() => setAt((a) => Math.min(steps.length - 1, a + 1))}>
                {at === 0 ? "What do I do first?" : "Still stuck"}
              </button>
            ) : (
              <span className="stuck-result">
                Asking is not failing. Someone helped every person who's good
                at this.
              </span>
            )}
          </>
        )}
      </div>
    </figure>
  );
}
