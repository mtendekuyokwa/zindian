import { useEffect, useState } from "react";

import { ChartBox, Frame, IH, lin, useChartBox } from "./Charts";

// Diagram for Machine Learning > Neural Networks from Scratch > Optimisers.
// A ball rolls down a made-up loss landscape with gradient descent, so the
// learning rate's failure modes can be watched instead of described.

const START = 2.6;
const DOMAIN = 3.2;
const STEPS = 70;

/** A loss with two valleys and a hill between them. */
const loss = (w: number) => 0.06 * w ** 4 - 0.45 * w ** 2 + 0.2 * w + 2.2;
/** Its slope, read off the drawn curve so the ball always follows the line. */
const slope = (w: number) => (loss(w + 0.001) - loss(w - 0.001)) / 0.002;

const LOSS_MAX = 4.2;

type Run = { w: number; v: number; step: number; trail: number[]; done: boolean; escaped: boolean };

const fresh = (): Run => ({ w: START, v: 0, step: 0, trail: [], done: false, escaped: false });

const LRS = [0.01, 0.1, 0.5, 1.2, 2.0];

const num = (v: number, digits = 2) => {
  const s = String(Number(v.toFixed(digits)));
  return s.startsWith("-") ? "−" + s.slice(1) : s;
};

export function LearningRateLab() {
  const [lr, setLr] = useState(0.1);
  const [momentum, setMomentum] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [run, setRun] = useState<Run>(fresh());
  const box = useChartBox();
  const { IW } = box[1];

  useEffect(() => {
    if (!playing) return;
    const id = setInterval(() => {
      setRun((s) => {
        if (s.done) return s;
        const g = slope(s.w);
        const v = momentum ? 0.9 * s.v - lr * g : -lr * g;
        const w = s.w + (momentum ? v : -lr * g);
        const escaped = Math.abs(w) > DOMAIN + 0.4;
        return {
          w,
          v,
          step: s.step + 1,
          trail: [...s.trail, s.w].slice(-48),
          done: escaped || s.step + 1 >= STEPS,
          escaped,
        };
      });
    }, 140);
    return () => clearInterval(id);
  }, [playing, lr, momentum]);

  useEffect(() => {
    if (run.done) setPlaying(false);
  }, [run.done]);

  const x = lin(-DOMAIN, DOMAIN, 0, IW);
  const y = lin(0, LOSS_MAX, IH, 0);
  const ws = Array.from({ length: 241 }, (_, i) => -DOMAIN + (2 * DOMAIN * i) / 240);
  const path = ws.map((w, i) => `${i ? "L" : "M"}${x(w).toFixed(2)},${y(loss(w)).toFixed(2)}`).join("");
  const shown = Math.max(-DOMAIN, Math.min(DOMAIN, run.w));
  const g = slope(shown);
  const tangent = 0.35;

  const status = run.escaped
    ? `Step ${run.step}: the weight flew past ±${DOMAIN}, so the loss is heading to infinity. The learning rate is too large.`
    : run.done
      ? `After ${run.step} steps: w = ${num(run.w)}, loss = ${num(loss(run.w))}. ${loss(run.w) < 1.2 ? "It settled in the deep valley." : "It settled in a shallow valley: a better one is over the hill."}`
      : `Step ${run.step}: w = ${num(run.w)}, loss = ${num(loss(run.w))}, gradient = ${num(g)}.`;

  return (
    <figure className="viz wide charts bp">
      <p className="viz-title">A ball, a loss landscape, and a learning rate</p>
      <div className="controls" style={{ marginTop: 0 }}>
        <div className="seg" role="group" aria-label="Learning rate">
          {LRS.map((v) => (
            <button
              key={v}
              type="button"
              aria-pressed={lr === v}
              onClick={() => {
                setLr(v);
                setRun(fresh());
                setPlaying(false);
              }}
            >
              {v}
            </button>
          ))}
        </div>
        <button
          type="button"
          className="small-btn"
          aria-pressed={momentum}
          onClick={() => {
            setMomentum((m) => !m);
            setRun(fresh());
            setPlaying(false);
          }}
        >
          momentum {momentum ? "on" : "off"}
        </button>
        <button type="button" className="small-btn primary" onClick={() => setPlaying((p) => !p)}>
          {playing ? "Pause" : "Run"}
        </button>
        <button type="button" className="small-btn" onClick={() => { setRun(fresh()); setPlaying(false); }}>
          Reset
        </button>
      </div>
      <ChartBox box={box}>
        <Frame
          x={x}
          y={y}
          xTicks={[-3, -2, -1, 0, 1, 2, 3]}
          yTicks={[0, 1, 2, 3, 4]}
          xLabel="Weight"
          yLabel="Loss"
          label={`A wavy loss curve with two valleys. The ball starts at weight ${START} and is at weight ${num(run.w)} after ${run.step} steps, with loss ${num(loss(run.w))}.`}
        >
          <path d={path} className="opt-curve" />
          {run.trail.map((w, i) => (
            <circle
              key={i}
              cx={x(Math.max(-DOMAIN, Math.min(DOMAIN, w)))}
              cy={y(loss(Math.max(-DOMAIN, Math.min(DOMAIN, w))))}
              r={2.2}
              className="opt-trail"
              style={{ opacity: 0.1 + (0.5 * (i + 1)) / run.trail.length }}
            />
          ))}
          <line
            x1={x(shown - tangent)}
            y1={y(loss(shown) - g * tangent)}
            x2={x(shown + tangent)}
            y2={y(loss(shown) + g * tangent)}
            className="opt-tangent"
          />
          <circle cx={x(shown)} cy={y(loss(shown))} r={7} className="opt-ball" />
        </Frame>
      </ChartBox>
      <p className="stat-status" aria-live="polite">
        {status}
      </p>
      <figcaption className="viz-caption">
        The ball rolls in the direction of the slope, by an amount set by the
        learning rate. Too small and it crawls; too large and it leaps out of
        the valley. Momentum keeps some of the last step, so it builds speed
        downhill, overshoots the small dips, and zig-zags in narrow ones.
      </figcaption>
    </figure>
  );
}
