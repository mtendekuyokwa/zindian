import { useState } from "react";

// Diagram for Machine Learning > Deep Learning > Attention and Transformers.
// One query token attends to every token; the bars are the softmax weights and
// the plane shows the weighted sum of the value vectors.

const TOKENS = [
  { text: "the", v: [0.9, 0.1] },
  { text: "cat", v: [0.2, 1.0] },
  { text: "sat", v: [0.7, 0.8] },
  { text: "on", v: [0.1, 0.4] },
  { text: "the", v: [0.9, 0.2] },
  { text: "mat", v: [0.3, 0.9] },
];

const num = (v: number) => {
  const s = String(Number(v.toFixed(2)));
  return s.startsWith("-") ? "−" + s.slice(1) : s;
};

function softmax(xs: number[]) {
  const m = Math.max(...xs);
  const es = xs.map((x) => Math.exp(x - m));
  const sum = es.reduce((a, b) => a + b, 0);
  return es.map((e) => e / sum);
}

const OX = 130;
const OY = 130;
const SCALE = 100;

function VecArrow({ to, weight, cls }: { to: number[]; weight: number; cls: string }) {
  const x2 = OX + to[0] * SCALE * weight;
  const y2 = OY - to[1] * SCALE * weight;
  const ang = Math.atan2(y2 - OY, x2 - OX);
  const h = 7;
  const a = 0.5;
  return (
    <g className={cls} style={{ transition: "opacity .35s" }}>
      <line x1={OX} y1={OY} x2={x2} y2={y2} />
      <polygon
        points={`${x2},${y2} ${x2 - h * Math.cos(ang - a)},${y2 - h * Math.sin(ang - a)} ${x2 - h * Math.cos(ang + a)},${y2 - h * Math.sin(ang + a)}`}
      />
    </g>
  );
}

export function AttentionPooling() {
  const [query, setQuery] = useState(1);
  const [temp, setTemp] = useState(0.6);

  const q = TOKENS[query].v;
  const scores = TOKENS.map((t) => (3 * (q[0] * t.v[0] + q[1] * t.v[1])) / temp);
  const weights = softmax(scores);
  const pooled = [0, 1].map((d) => weights.reduce((acc, w, i) => acc + w * TOKENS[i].v[d], 0));
  const top = weights.indexOf(Math.max(...weights));
  const maxScore = Math.max(...scores.map(Math.abs), 0.001);

  return (
    <figure className="viz wide att">
      <p className="viz-title">Every token attends to every token</p>
      <div className="att-controls">
        <label>
          <span>
            temperature <output>{num(temp)}</output>
          </span>
          <input type="range" min={0.2} max={2.5} step={0.1} value={temp} onChange={(e) => setTemp(Number(e.target.value))} />
        </label>
        <span className="bp-step">click a token to make it the query</span>
      </div>
      <div className="att-top">
        {TOKENS.map((t, i) => (
          <div className="att-col" key={i}>
            <button
              type="button"
              className={`att-token ${i === query ? "is-q" : ""}`}
              aria-pressed={i === query}
              onClick={() => setQuery(i)}
            >
              {t.text}
            </button>
            <div className="att-track" aria-hidden="true">
              <div className="att-bar" style={{ height: `${Math.max(2, weights[i] * 100)}%` }} />
            </div>
            <span className="att-w">{weights[i].toFixed(2)}</span>
            <span className="att-score">{num(scores[i])}</span>
          </div>
        ))}
      </div>
      <p className="att-legend">
        bold: weight after softmax · grey: score (query · key ÷ temperature)
      </p>
      <div className="att-bottom">
        <svg viewBox="0 0 260 260" role="img" aria-label={`Value space. The query is ${TOKENS[query].text}. Each faint arrow is one token's value scaled by its attention weight; the thick arrow is the pooled vector, ${num(pooled[0])} across and ${num(pooled[1])} up.`}>
          <line x1={30} y1={OY} x2={240} y2={OY} className="att-axis" />
          <line x1={OX} y1={30} x2={OX} y2={240} className="att-axis" />
          {TOKENS.map((t, i) => (
            <VecArrow key={i} to={t.v} weight={weights[i]} cls="att-vec" />
          ))}
          <VecArrow to={pooled} weight={1} cls="att-pooled" />
          <circle cx={OX + pooled[0] * SCALE} cy={OY - pooled[1] * SCALE} r={5} className="att-tip" />
          <text x={OX} y={20} textAnchor="middle" className="att-label">
            value space
          </text>
        </svg>
        <div className="att-read">
          <p>
            <strong>{TOKENS[query].text}</strong> is the query. Its weights concentrate on{" "}
            <strong>{TOKENS[top].text}</strong> ({Math.round(weights[top] * 100)}%), which contributes most of the pooled
            vector.
          </p>
          <p className="att-eq">
            pooled = Σ weight × value = ({num(pooled[0])}, {num(pooled[1])})
          </p>
          <p className="att-note">
            Lower the temperature and the biggest weight grows while the rest fade. Raise it and the weights flatten
            towards a plain average.
          </p>
        </div>
      </div>
      <figcaption className="viz-caption">
        The scores are dot products of the query with each key: how much this token's question matches that token's
        offer. Softmax turns the scores into positive weights that sum to 1, and the output is the weighted sum of the
        values. Self-attention does this for every token at once, which is why it needs no loop over the sequence.
        Scores shown are query · key, scaled before the softmax.
      </figcaption>
    </figure>
  );
}
