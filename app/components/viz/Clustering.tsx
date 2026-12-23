import { useEffect, useState } from "react";

import { ChartBox, Frame, IH, lin, useChartBox } from "./Charts";

// Diagram for Machine Learning > Unsupervised Learning > Clustering.
// k-means on a made-up 2-D survey: assign every point, move every centre,
// repeat until nothing changes.

type P = [number, number];

const POINTS: P[] = [
  // a tight group on the left
  [-1.8, 0.9], [-1.5, 0.3], [-1.1, 1.1], [-1.9, 0.2], [-1.2, 0.5],
  [-0.9, 0.8], [-1.6, -0.1], [-1.3, 1.4], [-2.0, 0.8], [-0.8, 0.2],
  // a group upper right
  [1.6, 1.4], [1.0, 0.8], [1.9, 0.6], [0.8, 1.5], [1.4, 1.1],
  [2.1, 1.2], [0.6, 0.7], [1.2, 0.4], [1.8, 1.8], [1.0, 1.9],
  // a group below
  [0.6, -1.0], [-0.1, -1.4], [1.0, -1.3], [0.2, -0.8], [-0.4, -1.1],
  [0.8, -1.8], [-0.2, -1.9], [0.4, -1.6], [1.2, -0.9], [-0.6, -0.7],
];

const START: P[] = [[-1.0, -1.0], [0.5, 0.5], [1.5, -0.5]];
const COLORS = ["var(--c1)", "var(--c2)", "var(--c3)"];

const nearest = (p: P, cs: P[]) =>
  cs.reduce(
    (best, c, i) => {
      const d = (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2;
      return d < best.d ? { i, d } : best;
    },
    { i: 0, d: Infinity },
  ).i;

const inertia = (cs: P[]) =>
  POINTS.reduce((sum, p) => {
    const c = cs[nearest(p, cs)];
    return sum + (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2;
  }, 0);

const num = (v: number) => v.toFixed(2);

type Run = { cs: P[]; assigned: boolean; iter: number; done: boolean };
const fresh = (): Run => ({ cs: START, assigned: false, iter: 0, done: false });

export function KMeansLoop() {
  const [run, setRun] = useState<Run>(fresh);
  const [playing, setPlaying] = useState(false);
  const box = useChartBox();
  const { IW } = box[1];
  const x = lin(-2.6, 2.6, 0, IW);
  const y = lin(-2.4, 2.4, IH, 0);

  const { cs, assigned, iter, done } = run;
  const labels = POINTS.map((p) => nearest(p, cs));
  const current = inertia(cs);

  const advance = () =>
    setRun((s) => {
      if (s.done) return s;
      if (!s.assigned) return { ...s, assigned: true };
      const next = s.cs.map((_, k) => {
        const own = POINTS.filter((p) => nearest(p, s.cs) === k);
        if (!own.length) return s.cs[k];
        return [
          own.reduce((sum, p) => sum + p[0], 0) / own.length,
          own.reduce((sum, p) => sum + p[1], 0) / own.length,
        ] as P;
      });
      const moved = Math.max(...next.map((c, k) => Math.hypot(c[0] - s.cs[k][0], c[1] - s.cs[k][1])));
      return { cs: next, assigned: false, iter: s.iter + 1, done: moved < 0.02 };
    });

  useEffect(() => {
    if (!playing) return;
    const id = setInterval(advance, 850);
    return () => clearInterval(id);
  }, [playing, run.assigned]);

  useEffect(() => {
    if (done) setPlaying(false);
  }, [done]);

  return (
    <figure className="viz wide charts km">
      <p className="viz-title">Assign, move, repeat</p>
      <ChartBox box={box}>
        <Frame
          x={x}
          y={y}
          xTicks={[-2, -1, 0, 1, 2]}
          yTicks={[-2, -1, 0, 1, 2]}
          xLabel="Feature 1 (standardised)"
          yLabel="Feature 2 (standardised)"
          label={`A scatter of 30 points in three loose groups, with 3 cluster centres. ${assigned ? "Points are coloured by the centre they are closest to." : "The centres have just moved."} Inertia is ${num(current)}.`}
        >
          {assigned &&
            POINTS.map((p, i) => (
              <line
                key={`l${i}`}
                x1={x(p[0])}
                y1={y(p[1])}
                x2={x(cs[labels[i]][0])}
                y2={y(cs[labels[i]][1])}
                className="km-link"
                style={{ stroke: COLORS[labels[i]] }}
              />
            ))}
          {POINTS.map((p, i) => (
            <circle
              key={i}
              cx={x(p[0])}
              cy={y(p[1])}
              r={4.5}
              className="km-point"
              style={{ fill: assigned ? COLORS[labels[i]] : "var(--ink-3)" }}
            >
              <title>{`(${num(p[0])}, ${num(p[1])})`}</title>
            </circle>
          ))}
          {cs.map((c, k) => (
            <g key={k} className="km-centre">
              <circle cx={x(c[0])} cy={y(c[1])} r={9} style={{ stroke: COLORS[k] }} />
              <line x1={x(c[0]) - 13} x2={x(c[0]) + 13} y1={y(c[1])} y2={y(c[1])} style={{ stroke: COLORS[k] }} />
              <line x1={x(c[0])} x2={x(c[0])} y1={y(c[1]) - 13} y2={y(c[1]) + 13} style={{ stroke: COLORS[k] }} />
            </g>
          ))}
        </Frame>
      </ChartBox>
      <div className="controls">
        <button type="button" className="small-btn primary" onClick={() => (done ? setRun(fresh()) : setPlaying((p) => !p))}>
          {done ? "Start again" : playing ? "Pause" : "Play"}
        </button>
        <button type="button" className="small-btn" onClick={advance} disabled={done}>
          {assigned ? "Move the centres" : "Assign the points"}
        </button>
        <button type="button" className="small-btn" onClick={() => { setRun(fresh()); setPlaying(false); }}>
          Reset
        </button>
        <span className="bp-step">
          iteration {iter} · {assigned ? "assigned" : "centres fixed"} · inertia {num(current)}
        </span>
      </div>
      <p className="stat-status" aria-live="polite">
        {done
          ? `Nothing moves any more after ${iter} iterations: every point keeps its centre, and inertia has stopped falling at ${num(current)}.`
          : assigned
            ? "Each point is now coloured by its nearest centre, and the thin lines show that choice. Next, each centre moves to the mean of the points that chose it."
            : "The crosses are the centres. Assign every point to its nearest one, then move each centre to the middle of its points. Inertia, the total squared distance, can only fall."}
      </p>
      <figcaption className="viz-caption">
        The two steps fight for the same thing: assignment minimises inertia
        with the centres fixed, and moving minimises it with the assignment
        fixed. So inertia never goes up, and the loop always stops, though it
        can stop in a poor grouping: the starting centres decide which one.
      </figcaption>
    </figure>
  );
}
