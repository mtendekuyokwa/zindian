import { useEffect, useState } from "react";

// Diagram for Machine Learning > PyTorch Basics > Training Loops.
// The five calls of one optimiser step, on a loop, with the loss curve the
// loop produces.

const STEPS = [
  {
    code: "optimizer.zero_grad()",
    title: "clear the old gradients",
    note: "PyTorch adds new gradients to whatever is already in .grad, so the first job is to set it back to zero.",
  },
  {
    code: "logits = model(xb)",
    title: "forward pass",
    note: "The batch flows through the layers. Every operation records itself on the autograd graph.",
  },
  {
    code: "loss = loss_fn(logits, yb)",
    title: "measure the error",
    note: "One number for the batch: how far the predictions are from the labels.",
  },
  {
    code: "loss.backward()",
    title: "backward pass",
    note: "Walk the graph in reverse: each parameter's .grad is filled with dL/dparameter.",
  },
  {
    code: "optimizer.step()",
    title: "update the weights",
    note: "The optimiser reads every .grad and moves each parameter against it, by the learning rate.",
  },
  {
    code: "# next batch",
    title: "and round again",
    note: "After the last batch of an epoch: switch to eval, run the validation pass, then start the next epoch.",
  },
];

const angle = (i: number) => (-90 + i * 60) * (Math.PI / 180);
const CX = 210;
const CY = 210;
const R = 140;
const pos = (i: number) => [CX + R * Math.cos(angle(i)), CY + R * Math.sin(angle(i))] as const;

const lossAt = (cycle: number) => 0.06 + 1.05 * Math.exp(-cycle / 3.5);

export function TrainingLoopCycle() {
  const [{ step, cycle, losses }, setState] = useState({ step: 0, cycle: 0, losses: [] as number[] });
  const [playing, setPlaying] = useState(false);

  useEffect(() => {
    if (!playing) return;
    const id = setInterval(() => {
      setState((s) => {
        const next = (s.step + 1) % STEPS.length;
        const wrapped = s.step === STEPS.length - 1;
        const cycle = wrapped ? s.cycle + 1 : s.cycle;
        return {
          step: next,
          cycle,
          losses: wrapped ? [...s.losses, lossAt(cycle)] : s.losses,
        };
      });
    }, 950);
    return () => clearInterval(id);
  }, [playing]);

  const [dx, dy] = pos(step);
  const codeLines = STEPS.map((s) => s.code);

  return (
    <figure className="viz wide tl">
      <p className="viz-title">One batch, five calls, forever</p>
      <div className="tl-wrap">
        <svg viewBox="0 0 420 420" role="img" aria-label={`A loop of six steps. The active step is: ${STEPS[step].title}. ${STEPS[step].note}`}>
          {STEPS.map((s, i) => {
            const [x, y] = pos(i);
            const [nx, ny] = pos((i + 1) % STEPS.length);
            const mid = [(x + nx) / 2, (y + ny) / 2];
            let ex = nx - x;
            let ey = ny - y;
            const len = Math.hypot(ex, ey);
            ex /= len;
            ey /= len;
            const x1 = x + ex * 70;
            const y1 = y + ey * 26;
            const x2 = nx - ex * 70;
            const y2 = ny - ey * 26;
            const ah = 8;
            return (
              <g key={i}>
                <line x1={x1} y1={y1} x2={x2} y2={y2} className={`tl-edge ${i === step ? (playing ? "is-live" : "is-on") : ""}`} />
                <polygon
                  points={`${x2},${y2} ${x2 - ah * Math.cos(Math.atan2(y2 - y1, x2 - x1) - 0.45)},${y2 - ah * Math.sin(Math.atan2(y2 - y1, x2 - x1) - 0.45)} ${x2 - ah * Math.cos(Math.atan2(y2 - y1, x2 - x1) + 0.45)},${y2 - ah * Math.sin(Math.atan2(y2 - y1, x2 - x1) + 0.45)}`}
                  className={`tl-head ${i === step ? "is-live" : ""}`}
                />
                <text x={mid[0]} y={mid[1] + 4} textAnchor="middle" className="tl-edge-label">
                  {i + 1}
                </text>
              </g>
            );
          })}
          {STEPS.map((s, i) => {
            const [x, y] = pos(i);
            return (
              <g key={i} className={`tl-node ${i === step ? "is-live" : ""}`}>
                <rect x={x - 62} y={y - 19} width={124} height={38} rx={9} />
                <text x={x} y={y + 4} textAnchor="middle">
                  {s.title}
                </text>
              </g>
            );
          })}
          <circle cx={0} cy={0} r={6} className="tl-dot" style={{ transform: `translate(${dx}px, ${dy}px)` }} />
        </svg>
        <div className="tl-side">
          <ol className="bp-code">
            {codeLines.map((line, i) => (
              <li key={i} className={`code-line ${i === step ? "active" : ""}`}>
                {line}
              </li>
            ))}
          </ol>
          <p className="tl-meta">
            batch step <strong>{step + 1}</strong> / {STEPS.length} · epoch <strong>{cycle + 1}</strong> · loss{" "}
            <strong>{losses.length ? losses[losses.length - 1].toFixed(2) : "–"}</strong>
          </p>
          <svg viewBox="0 0 260 112" className="tl-loss" role="img" aria-label={`Training loss over ${losses.length} epochs. ${losses.length ? `It has fallen from ${losses[0].toFixed(2)} to ${losses[losses.length - 1].toFixed(2)}.` : "No epoch has finished yet."}`}>
            <line x1={30} y1={92} x2={250} y2={92} className="att-axis" />
            <line x1={30} y1={10} x2={30} y2={92} className="att-axis" />
            <line x1={30} y1={26} x2={250} y2={26} className="chart-grid" />
            <text x={30} y={107} className="tl-loss-label">
              epoch
            </text>
            <text x={4} y={14} className="tl-loss-label">
              loss
            </text>
            <text x={250} y={22} textAnchor="end" className="tl-loss-label">
              1.0
            </text>
            {losses.length > 1 && (
              <polyline
                points={losses
                  .map((l, i) => `${30 + (i / Math.max(1, losses.length - 1)) * 220},${92 - (l / 1.2) * 82}`)
                  .join(" ")}
                className="tl-loss-line"
              />
            )}
            {losses.map((l, i) => (
              <circle
                key={i}
                cx={30 + (i / Math.max(1, losses.length - 1)) * 220}
                cy={92 - (l / 1.2) * 82}
                r={i === losses.length - 1 ? 4 : 2}
                className={i === losses.length - 1 ? "opt-ball" : "tl-loss-dot"}
              />
            ))}
          </svg>
        </div>
      </div>
      <div className="controls">
        <button type="button" className="small-btn primary" onClick={() => setPlaying((p) => !p)}>
          {playing ? "Pause" : "Play"}
        </button>
        <button
          type="button"
          className="small-btn"
          onClick={() =>
            setState((s) => {
              const next = (s.step + 1) % STEPS.length;
              const wrapped = s.step === STEPS.length - 1;
              return { step: next, cycle: wrapped ? s.cycle + 1 : s.cycle, losses: wrapped ? [...s.losses, lossAt(s.cycle)] : s.losses };
            })
          }
        >
          Step
        </button>
        <button type="button" className="small-btn" onClick={() => { setState({ step: 0, cycle: 0, losses: [] }); setPlaying(false); }}>
          Reset
        </button>
      </div>
      <p className="stat-status" aria-live="polite">
        {STEPS[step].note}
      </p>
      <figcaption className="viz-caption">
        The order matters: gradients must be cleared before the backward pass
        adds to them, and the backward pass must finish before the optimiser
        reads them. Swap two calls and the model trains on stale or doubled
        gradients. The loss curve on the right is what one epoch's worth of
        these loops produces.
      </figcaption>
    </figure>
  );
}
