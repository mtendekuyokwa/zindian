import { useMemo, useRef, useState } from "react";

import { Bar, ChartBox, Frame, IH, lin, niceTicks, useChartBox } from "./Charts";
import { farms } from "./farmData";

// Diagrams for Maths Intuition for ML > Probability and Statistics.
// Simulations use a small seeded random number generator, so they behave
// the same way on every visit (but don't match NumPy's numbers).

function mulberry32(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const yields = farms.map((f) => f[6]);
const mean = (xs: number[]) => xs.reduce((a, b) => a + b, 0) / xs.length;
const sd = (xs: number[]) => {
  const m = mean(xs);
  return Math.sqrt(xs.reduce((a, b) => a + (b - m) ** 2, 0) / xs.length);
};
const fmt = (v: number, d = 0) => v.toLocaleString("en-GB", { minimumFractionDigits: d, maximumFractionDigits: d });

/* ================================================================ Lesson 1 */

export function LongRunFrequency() {
  const rng = useRef(mulberry32(1));
  const [flips, setFlips] = useState<boolean[]>([]);
  const box = useChartBox();
  const { IW } = box[1];
  const flip = (n: number) => {
    const next = [...flips];
    for (let i = 0; i < n && next.length < 5000; i++) next.push(rng.current() < 0.5);
    setFlips(next);
  };
  const reset = () => {
    rng.current = mulberry32(1);
    setFlips([]);
  };
  const heads = flips.filter(Boolean).length;
  // Running share of heads, sampled so the line has at most ~400 points.
  const pts: [number, number][] = [];
  let h = 0;
  const every = Math.max(1, Math.floor(flips.length / 400));
  flips.forEach((f, i) => {
    if (f) h++;
    if (i % every === 0 || i === flips.length - 1) pts.push([i + 1, h / (i + 1)]);
  });
  const nMax = Math.max(10, flips.length);
  const x = lin(1, nMax, 0, IW);
  const y = lin(0, 1, IH, 0);
  const last = flips.slice(-20);

  return (
    <figure className="viz wide charts stat">
      <p className="viz-title">The share of heads settles down</p>
      <div className="controls" style={{ marginTop: 0 }}>
        {[1, 10, 100, 1000].map((n) => (
          <button key={n} type="button" className={`small-btn${n === 1 ? " primary" : ""}`} disabled={flips.length >= 5000} onClick={() => flip(n)}>
            Flip {n === 1 ? "once" : `${fmt(n)} times`}
          </button>
        ))}
        <button type="button" className="small-btn" disabled={flips.length === 0} onClick={reset}>
          Reset
        </button>
      </div>
      <ChartBox box={box}>
        <Frame
          x={x}
          y={y}
          xTicks={niceTicks(0, nMax, 5).filter((t) => t >= 1 && Number.isInteger(t))}
          yTicks={[0, 0.25, 0.5, 0.75, 1]}
          xLabel="Number of flips"
          yLabel="Share of heads so far"
          label={`After ${flips.length} flips, ${heads} were heads: a share of ${flips.length ? (heads / flips.length).toFixed(3) : "none yet"}.`}
        >
          <line x1={0} x2={IW} y1={y(0.5)} y2={y(0.5)} className="calc-best" />
          {pts.length > 1 && <polyline points={pts.map(([n, s]) => `${x(n)},${y(s)}`).join(" ")} className="chart-line s1" />}
          {pts.length === 1 && <circle cx={x(pts[0][0])} cy={y(pts[0][1])} r={4} className="chart-dot s1" />}
        </Frame>
      </ChartBox>
      <p className="stat-status" aria-live="polite">
        {flips.length === 0 ? (
          "No flips yet."
        ) : (
          <>
            {fmt(flips.length)} flips, {fmt(heads)} heads: share <strong>{(heads / flips.length).toFixed(3)}</strong>. Last flips:{" "}
            <span className="stat-coins">{last.map((f) => (f ? "H" : "T")).join(" ")}</span>
          </>
        )}
      </p>
      <figcaption className="viz-caption">
        After a few flips, the share of heads jumps around: three heads in a row is common. After thousands, it settles close to 0.5. That long-run share is
        what a probability of 0.5 means.
      </figcaption>
    </figure>
  );
}

/* ================================================================ Lesson 2 */

export function NormalExplorer() {
  const [band, setBand] = useState<1 | 2>(1);
  const box = useChartBox();
  const { IW } = box[1];
  const m = mean(yields);
  const s = sd(yields);
  const bins = 30;
  const lo = 500;
  const hi = 4300;
  const width = (hi - lo) / bins;
  const counts = new Array(bins).fill(0);
  for (const v of yields) counts[Math.min(bins - 1, Math.floor((v - lo) / width))]++;
  const dens = counts.map((c) => c / (yields.length * width));
  const pdf = (v: number) => Math.exp(-0.5 * ((v - m) / s) ** 2) / (s * Math.sqrt(2 * Math.PI));
  const yMax = Math.max(...dens, pdf(m)) * 1.1;
  const x = lin(lo, hi, 0, IW);
  const y = lin(0, yMax, IH, 0);
  const inside = yields.filter((v) => Math.abs(v - m) <= band * s).length / yields.length;
  const expected = band === 1 ? 68.3 : 95.4;
  const curve = Array.from({ length: 151 }, (_, i) => lo + (i * (hi - lo)) / 150)
    .map((v) => `${x(v)},${y(pdf(v))}`)
    .join(" ");

  return (
    <figure className="viz wide charts stat">
      <p className="viz-title">Farm yields against a normal curve</p>
      <div className="controls" style={{ marginTop: 0 }}>
        <div className="seg" role="group" aria-label="How many standard deviations">
          <button type="button" aria-pressed={band === 1} onClick={() => setBand(1)}>
            within 1 sd
          </button>
          <button type="button" aria-pressed={band === 2} onClick={() => setBand(2)}>
            within 2 sd
          </button>
        </div>
      </div>
      <ChartBox box={box}>
        <Frame
          x={x}
          y={y}
          xTicks={[1000, 2000, 3000, 4000]}
          yTicks={[]}
          xLabel="Maize yield (kg per hectare)"
          yLabel="Share of farms (density)"
          label={`Histogram of 462 yields with a normal curve of the same mean, ${Math.round(m)}, and standard deviation, ${Math.round(s)}. ${(inside * 100).toFixed(1)}% of farms are within ${band} standard deviation${band > 1 ? "s" : ""} of the mean; a normal curve would have ${expected}%.`}
        >
          <rect x={x(Math.max(lo, m - band * s))} y={0} width={x(Math.min(hi, m + band * s)) - x(Math.max(lo, m - band * s))} height={IH} className="stat-band" />
          {dens.map((d, i) => (
            <Bar
              key={i}
              x={x(lo + i * width) + 1}
              w={Math.max(0, x(lo + (i + 1) * width) - x(lo + i * width) - 2)}
              y0={IH}
              y1={y(d)}
              className="chart-bar s1"
              title={`${Math.round(lo + i * width)} to ${Math.round(lo + (i + 1) * width)} kg/ha: ${counts[i]} farms`}
            />
          ))}
          <polyline points={curve} className="stat-curve" />
          <line x1={x(m)} x2={x(m)} y1={0} y2={IH} className="chart-mark mark-mean" />
        </Frame>
      </ChartBox>
      <ul className="chart-legend">
        <li>
          <span className="chart-key dot s1" aria-hidden="true" />
          farms
        </li>
        <li>
          <span className="chart-key line stat-key-curve" aria-hidden="true" />
          normal curve, mean {fmt(m)}, sd {fmt(s)}
        </li>
      </ul>
      <p className="stat-status" aria-live="polite">
        Within {band} standard deviation{band > 1 ? "s" : ""} of the mean: <strong>{(inside * 100).toFixed(1)}%</strong> of the farms. A normal curve would
        have {expected}%.
      </p>
      <figcaption className="viz-caption">
        The curve is a fair summary of the middle, but the farms have a longer tail to the right and fewer very low yields than the curve expects. A normal
        curve is a model of the data, and like any model, it's only useful if you check how well it fits.
      </figcaption>
    </figure>
  );
}

/* ================================================================ Lesson 3 */

const SIZES = [5, 30, 120];

export function SamplingSimulator() {
  const [n, setN] = useState(30);
  const [means, setMeans] = useState<number[]>([]);
  const rng = useRef(mulberry32(7));
  const box = useChartBox();
  const { IW } = box[1];
  const popMean = useMemo(() => mean(yields), []);
  const popSd = useMemo(() => sd(yields), []);
  const draw = (k: number) => {
    const out = [...means];
    for (let j = 0; j < k && out.length < 2000; j++) {
      let total = 0;
      for (let i = 0; i < n; i++) total += yields[Math.floor(rng.current() * yields.length)];
      out.push(total / n);
    }
    setMeans(out);
  };
  const choose = (v: number) => {
    setN(v);
    setMeans([]);
    rng.current = mulberry32(7);
  };
  // A fixed range for every sample size, so the narrowing is visible.
  const lo = 700;
  const hi = 3100;
  const bins = 48;
  const width = (hi - lo) / bins;
  const counts = new Array(bins).fill(0);
  for (const v of means) if (v >= lo && v < hi) counts[Math.floor((v - lo) / width)]++;
  const top = Math.max(10, ...counts);
  const x = lin(lo, hi, 0, IW);
  const y = lin(0, Math.ceil(top / 10) * 10, IH, 0);
  const se = popSd / Math.sqrt(n);
  const spread = means.length > 1 ? sd(means) : null;
  const lastMean = means[means.length - 1];

  return (
    <figure className="viz wide charts stat">
      <p className="viz-title">How much does a sample's average vary?</p>
      <div className="controls" style={{ marginTop: 0 }}>
        <div className="seg" role="group" aria-label="Sample size">
          {SIZES.map((v) => (
            <button key={v} type="button" aria-pressed={n === v} onClick={() => choose(v)}>
              {v} farms
            </button>
          ))}
        </div>
      </div>
      <div className="controls">
        <button type="button" className="small-btn primary" disabled={means.length >= 2000} onClick={() => draw(1)}>
          Take one sample
        </button>
        <button type="button" className="small-btn" disabled={means.length >= 2000} onClick={() => draw(100)}>
          Take 100 samples
        </button>
        <button type="button" className="small-btn" disabled={means.length === 0} onClick={() => choose(n)}>
          Reset
        </button>
      </div>
      <ChartBox box={box}>
        <Frame
          x={x}
          y={y}
          xTicks={[1000, 1500, 2000, 2500, 3000]}
          yTicks={niceTicks(0, Math.ceil(top / 10) * 10, 5).filter((t) => Number.isInteger(t))}
          xLabel="Average yield of the sample (kg/ha)"
          yLabel="Number of samples"
          label={`Histogram of ${means.length} sample averages, each from ${n} farms. The population average is ${Math.round(popMean)}.`}
        >
          {counts.map((c, i) => (
            <Bar
              key={i}
              x={x(lo + i * width) + 1}
              w={Math.max(0, x(lo + (i + 1) * width) - x(lo + i * width) - 2)}
              y0={IH}
              y1={y(c)}
              className="chart-bar s2"
              title={`${Math.round(lo + i * width)} to ${Math.round(lo + (i + 1) * width)}: ${c} samples`}
            />
          ))}
          <line x1={x(popMean)} x2={x(popMean)} y1={0} y2={IH} className="chart-mark mark-mean" />
        </Frame>
      </ChartBox>
      <p className="stat-status" aria-live="polite">
        {means.length === 0
          ? `Each sample takes ${n} farms at random and averages their yields.`
          : `${fmt(means.length)} sample${means.length > 1 ? "s" : ""}. Latest average: ${fmt(lastMean)} kg/ha.`}
        {spread !== null && (
          <>
            {" "}
            Spread of the averages (sd): <strong>{fmt(spread, 1)}</strong>. Formula, sd ÷ √{n}: <strong>{fmt(se, 1)}</strong>.
          </>
        )}
      </p>
      <figcaption className="viz-caption">
        The line marks the average of all 462 farms, {fmt(popMean)} kg/ha. Every sample's average misses it a little. With {n} farms, the averages spread out
        by about {fmt(se)} kg/ha: the <strong>standard error</strong>. Four times as many farms halves it.
      </figcaption>
    </figure>
  );
}
