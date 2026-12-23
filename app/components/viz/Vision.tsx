import { useEffect, useState } from "react";

// Diagram for Machine Learning > Deep Learning > Images and Convolutions.
// A 7x7 made-up leaf image, a 3x3 filter you can swap, and the feature map
// being filled in one position at a time.

const N = 7;
const IMAGE = [
  0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 1, 1, 0, 0,
  0, 0, 1, 1, 1, 1, 0,
  0, 1, 1, 1, 1, 1, 0,
  0, 0, 1, 1, 1, 0, 0,
  0, 0, 0, 1, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0,
];

const KERNELS: { name: string; k: number[] }[] = [
  { name: "vertical edge", k: [1, 0, -1, 1, 0, -1, 1, 0, -1] },
  { name: "horizontal edge", k: [1, 1, 1, 0, 0, 0, -1, -1, -1] },
  { name: "blob", k: [0, -1, 0, -1, 4, -1, 0, -1, 0] },
  { name: "sharpen", k: [0, -1, 0, -1, 5, -1, 0, -1, 0] },
];

const num = (v: number) => {
  const s = String(Number(v.toFixed(1)));
  return s.startsWith("-") ? "−" + s.slice(1) : s;
};

export function ConvolutionExplorer() {
  const [ki, setKi] = useState(0);
  const [padding, setPadding] = useState(0);
  const [stride, setStride] = useState(1);
  const [at, setAt] = useState(0);
  const [playing, setPlaying] = useState(false);

  const kernel = KERNELS[ki].k;
  const outSize = Math.floor((N + 2 * padding - 3) / stride) + 1;
  const total = outSize * outSize;

  useEffect(() => {
    if (!playing) return;
    const id = setInterval(() => {
      setAt((a) => {
        if (a + 1 >= total) {
          setPlaying(false);
          return total - 1;
        }
        return a + 1;
      });
    }, 340);
    return () => clearInterval(id);
  }, [playing, total]);

  const reset = () => {
    setAt(0);
    setPlaying(false);
  };

  const row = Math.floor(at / outSize);
  const col = at % outSize;
  const top = row * stride - padding;
  const left = col * stride - padding;

  let sum = 0;
  for (let kr = 0; kr < 3; kr++) {
    for (let kc = 0; kc < 3; kc++) {
      const r = top + kr;
      const c = left + kc;
      if (r >= 0 && r < N && c >= 0 && c < N) sum += IMAGE[r * N + c] * kernel[kr * 3 + kc];
    }
  }

  const output: number[] = [];
  for (let r = 0; r < outSize; r++) {
    for (let c = 0; c < outSize; c++) {
      let v = 0;
      for (let kr = 0; kr < 3; kr++) {
        for (let kc = 0; kc < 3; kc++) {
          const rr = r * stride - padding + kr;
          const cc = c * stride - padding + kc;
          if (rr >= 0 && rr < N && cc >= 0 && cc < N) v += IMAGE[rr * N + cc] * kernel[kr * 3 + kc];
        }
      }
      output.push(v);
    }
  }
  const maxAbs = Math.max(1, ...output.map((v) => Math.abs(v)));

  const cell = 28;
  const gap = 3;
  const gridW = N * (cell + gap) - gap;
  const inX = 20;
  const inY = 64;
  const outX = 420;
  const outY = 64;
  const kX = 286;
  const kY = 86;
  const kc = 30;

  const fillFor = (v: number, max: number, alpha = 1) =>
    v >= 0
      ? `color-mix(in srgb, var(--series-1) ${Math.round((12 + 88 * Math.min(1, v / max)) * alpha)}%, var(--surface))`
      : `color-mix(in srgb, var(--series-2) ${Math.round((12 + 88 * Math.min(1, -v / max)) * alpha)}%, var(--surface))`;

  return (
    <figure className="viz wide cv">
      <p className="viz-title">Slide a filter over an image</p>
      <div className="controls" style={{ marginTop: 0 }}>
        <div className="seg" role="group" aria-label="Filter">
          {KERNELS.map((k, i) => (
            <button key={k.name} type="button" aria-pressed={ki === i} onClick={() => { setKi(i); reset(); }}>
              {k.name}
            </button>
          ))}
        </div>
        <div className="seg" role="group" aria-label="Padding">
          <button type="button" aria-pressed={padding === 0} onClick={() => { setPadding(0); reset(); }}>
            no padding
          </button>
          <button type="button" aria-pressed={padding === 1} onClick={() => { setPadding(1); reset(); }}>
            padding 1
          </button>
        </div>
        <div className="seg" role="group" aria-label="Stride">
          <button type="button" aria-pressed={stride === 1} onClick={() => { setStride(1); reset(); }}>
            stride 1
          </button>
          <button type="button" aria-pressed={stride === 2} onClick={() => { setStride(2); reset(); }}>
            stride 2
          </button>
        </div>
      </div>
      <svg viewBox={`0 0 660 ${outY + gridW + 40}`} role="img" aria-label={`A 7 by 7 image filtered by a 3 by 3 ${KERNELS[ki].name} filter, with padding ${padding} and stride ${stride}. The filter is at row ${row + 1}, column ${col + 1}, and the patch sums to ${num(sum)}.`}>
        <text x={inX} y={44} className="cv-label">image, 7 × 7</text>
        <text x={kX + 45} y={44} textAnchor="middle" className="cv-label">filter, 3 × 3</text>
        <text x={outX} y={44} className="cv-label">feature map, {outSize} × {outSize}</text>

        {IMAGE.map((v, i) => {
          const r = Math.floor(i / N);
          const c = i % N;
          const inWin = r >= top && r < top + 3 && c >= left && c < left + 3;
          return (
            <g key={i}>
              <rect
                x={inX + c * (cell + gap)}
                y={inY + r * (cell + gap)}
                width={cell}
                height={cell}
                rx={4}
                className={`cv-cell ${inWin ? "is-win" : ""}`}
                style={{ fill: fillFor(v, 1) }}
              />
              <text x={inX + c * (cell + gap) + cell / 2} y={inY + r * (cell + gap) + cell / 2 + 4} textAnchor="middle" className="cv-num">
                {v}
              </text>
            </g>
          );
        })}

        {kernel.map((v, i) => {
          const r = Math.floor(i / 3);
          const c = i % 3;
          return (
            <g key={i}>
              <rect x={kX + c * (kc + 4)} y={kY + r * (kc + 4)} width={kc} height={kc} rx={4} className="cv-kcell" style={{ fill: fillFor(v, 1) }} />
              <text x={kX + c * (kc + 4) + kc / 2} y={kY + r * (kc + 4) + kc / 2 + 4} textAnchor="middle" className="cv-num">
                {v}
              </text>
            </g>
          );
        })}
        <text x={kX + 51} y={kY + 3 * (kc + 4) + 22} textAnchor="middle" className="cv-label">
          dot product → one number
        </text>

        {Array.from({ length: outSize * outSize }, (_, i) => {
          const r = Math.floor(i / outSize);
          const c = i % outSize;
          const done = i < at;
          const now = i === at;
          return (
            <g key={i}>
              <rect
                x={outX + c * (cell + gap)}
                y={outY + r * (cell + gap)}
                width={cell}
                height={cell}
                rx={4}
                className={`cv-cell ${now ? "is-now" : ""}`}
                style={{
                  fill: done || now ? fillFor(output[i], maxAbs) : "var(--sunken)",
                  opacity: done || now ? 1 : 0.45,
                  transition: "fill .3s, opacity .3s",
                }}
              />
              {(done || now) && (
                <text x={outX + c * (cell + gap) + cell / 2} y={outY + r * (cell + gap) + cell / 2 + 4} textAnchor="middle" className="cv-num">
                  {num(output[i])}
                </text>
              )}
            </g>
          );
        })}

        <text x={inX} y={inY + gridW + 30} className="cv-readout">
          row {row + 1}, column {col + 1}: patch · filter = {num(sum)}
        </text>
      </svg>
      <div className="controls">
        <button
          type="button"
          className="small-btn primary"
          onClick={() => {
            if (!playing && at + 1 >= total) setAt(0);
            setPlaying((p) => !p);
          }}
        >
          {playing ? "Pause" : at + 1 >= total ? "Play again" : "Play"}
        </button>
        <button type="button" className="small-btn" onClick={() => setAt((a) => Math.min(total - 1, a + 1))}>
          Step
        </button>
        <button type="button" className="small-btn" onClick={reset}>
          Reset
        </button>
        <span className="bp-step">
          {at + 1} of {total} positions
        </span>
      </div>
      <p className="stat-status" aria-live="polite">
        {`The filter sits over the highlighted 3 × 3 patch, multiplies it cell by cell, and writes the sum (${num(sum)}) into the feature map. The same nine weights are reused at every position, which is why a convolution has so few parameters.`}
      </p>
      <figcaption className="viz-caption">
        Padding adds a ring of zeros so border pixels are seen as often as
        centre ones; stride 2 skips every other position and shrinks the map.
        Change the filter: an edge detector lights up where brightness changes,
        and a blob detector lights up where a dark patch is surrounded by light.
      </figcaption>
    </figure>
  );
}
