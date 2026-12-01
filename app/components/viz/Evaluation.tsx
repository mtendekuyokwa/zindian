import { useState } from "react";

import { ChartBox, Frame, IH, lin, useChartBox } from "./Charts";
import { baselineVal, kCurve, logregFolds, valLabels, valProbs } from "./evalData";

// Diagrams for Machine Learning > Classic ML > Evaluating Models.
// All numbers come from scikit-learn 1.6.1 on the made-up grey leaf spot
// survey (see scripts/sklearn_results.py).

const pct = (v: number) => `${(v * 100).toFixed(1)}%`;

/* ================================================================ Overfitting */

export function OverfitCurve() {
  const [i, setI] = useState(0);
  const box = useChartBox();
  const { IW } = box[1];
  const logx = (k: number) => Math.log10(k);
  const x = lin(0, logx(899), 0, IW);
  const y = lin(0.65, 1.0, IH, 0);
  const [k, tr, va] = kCurve[i];
  const line = (col: 1 | 2) => kCurve.map((row) => `${x(logx(row[0]))},${y(row[col])}`).join(" ");
  const bestVal = Math.max(...kCurve.map((r) => r[2]));
  const note =
    k <= 3
      ? "Overfitting: with so few neighbours the model copies the quirks of individual training fields. It's nearly perfect on them, and much worse on new ones."
      : k >= 401
        ? "Underfitting: so many fields vote that every prediction is close to the overall majority, \"healthy\". Training and validation accuracy both sink towards the baseline."
        : va === bestVal
          ? "Near the sweet spot: the model has learned the real pattern without memorising the noise. Training and validation accuracy are close together."
          : "In the middle range, validation accuracy moves up and down a little by chance: with 300 validation fields, one field is a third of a percentage point.";
  return (
    <figure className="viz wide charts ev">
      <p className="viz-title">Training accuracy against validation accuracy</p>
      <div className="ng-picks" role="group" aria-label="Number of neighbours, k">
        {kCurve.map((row, n) => (
          <button key={row[0]} type="button" aria-pressed={n === i} onClick={() => setI(n)}>
            k={row[0]}
          </button>
        ))}
      </div>
      <ChartBox box={box}>
        <Frame
          x={x}
          y={y}
          xTicks={[0, 1, 2, logx(899)]}
          xTickLabel={(v) => String(Math.round(10 ** v))}
          yTicks={[0.7, 0.8, 0.9, 1.0]}
          xLabel="k, the number of neighbours (log scale)"
          yLabel="Accuracy"
          label={`With k = ${k}, training accuracy is ${pct(tr)} and validation accuracy is ${pct(va)}. Always guessing healthy scores ${pct(baselineVal)}.`}
        >
          <line x1={0} x2={IW} y1={y(baselineVal)} y2={y(baselineVal)} className="calc-best" />
          <text x={4} y={y(baselineVal) - 6} className="chart-direct small">
            always "healthy"
          </text>
          <polyline points={line(1)} className="chart-line s2" />
          <polyline points={line(2)} className="chart-line s1" />
          <line x1={x(logx(k))} x2={x(logx(k))} y1={0} y2={IH} className="ev-k" />
          <circle cx={x(logx(k))} cy={y(tr)} r={5} className="chart-dot s2" />
          <circle cx={x(logx(k))} cy={y(va)} r={5} className="chart-dot s1" />
        </Frame>
      </ChartBox>
      <ul className="chart-legend">
        <li>
          <span className="chart-key line s2" aria-hidden="true" />
          training: <strong>{pct(tr)}</strong>
        </li>
        <li>
          <span className="chart-key line s1" aria-hidden="true" />
          validation: <strong>{pct(va)}</strong>
        </li>
      </ul>
      <figcaption className="viz-caption" aria-live="polite">
        {note}
      </figcaption>
    </figure>
  );
}

/* ================================================================ K-fold */

export function KFoldViz() {
  const [fold, setFold] = useState(0);
  const done = fold >= 5;
  const shown = logregFolds.slice(0, Math.min(fold + 1, 5));
  const mean = logregFolds.reduce((a, b) => a + b, 0) / 5;
  const sd = Math.sqrt(logregFolds.reduce((a, b) => a + (b - mean) ** 2, 0) / 5);
  return (
    <figure className="viz wide kf">
      <p className="viz-title">Five folds: every field is used for checking exactly once</p>
      <ul className="chart-legend kf-key">
        <li>
          <span className="kf-swatch is-val" aria-hidden="true" />
          validation fold
        </li>
        <li>
          <span className="kf-swatch" aria-hidden="true" />
          training folds
        </li>
      </ul>
      <div className="kf-rows" aria-live="polite">
        {[0, 1, 2, 3, 4].map((round) => (
          <div key={round} className={`kf-row${round === fold ? " is-on" : ""}${round > fold && !done ? " is-later" : ""}`}>
            <span className="kf-label">Round {round + 1}</span>
            <span className="kf-bar">
              {[0, 1, 2, 3, 4].map((part) => (
                <span key={part} className={`kf-part${part === round ? " is-val" : ""}`}>
                  {part === round ? "validate" : "train"}
                </span>
              ))}
            </span>
            <span className="kf-score">{round <= fold || done ? pct(logregFolds[round]) : ""}</span>
          </div>
        ))}
      </div>
      <p className="stat-status" aria-live="polite">
        {done ? (
          <>
            Mean of the five: <strong>{pct(mean)}</strong>, give or take <strong>{(sd * 100).toFixed(1)}</strong> percentage points (the standard
            deviation).
          </>
        ) : (
          <>
            Round {fold + 1}: train on the other 960 fields, check on these 240. Scores so far: {shown.map(pct).join(", ")}.
          </>
        )}
      </p>
      <div className="controls">
        <button type="button" className="small-btn" disabled={fold === 0} onClick={() => setFold((f) => f - 1)}>
          Back
        </button>
        <button type="button" className="small-btn primary" disabled={done} onClick={() => setFold((f) => f + 1)}>
          {fold < 4 ? "Next round" : "Average them"}
        </button>
        <button type="button" className="small-btn" disabled={fold === 0} onClick={() => setFold(0)}>
          Reset
        </button>
      </div>
      <figcaption className="viz-caption">
        These are real scores: logistic regression on the 1,200 fields with <code>cross_val_score(..., cv=5)</code>. The same model scores anywhere from
        77.5% to 84.6% depending on which fields it's checked on. One validation split would have given you just one of those numbers.
      </figcaption>
    </figure>
  );
}

/* ================================================================ Threshold and confusion matrix */

export function ThresholdMatrix() {
  const [t, setT] = useState(0.5);
  let tp = 0;
  let fp = 0;
  let fn = 0;
  let tn = 0;
  valProbs.forEach((p, i) => {
    const yes = p >= t;
    if (yes && valLabels[i]) tp++;
    else if (yes) fp++;
    else if (valLabels[i]) fn++;
    else tn++;
  });
  const precision = tp + fp ? tp / (tp + fp) : 0;
  const recall = tp / (tp + fn);
  const f1 = precision + recall ? (2 * precision * recall) / (precision + recall) : 0;
  const acc = (tp + tn) / valProbs.length;
  const box = useChartBox();
  const { IW } = box[1];
  const x = lin(0, 1, 0, IW);
  const yPos = (label: number, i: number) => (label ? IH * 0.3 : IH * 0.75) + ((((i * 7919) % 41) / 40 - 0.5) * IH * 0.28);

  return (
    <figure className="viz wide charts tm">
      <p className="viz-title">One threshold, four kinds of answer</p>
      <label className="tm-slider">
        <span>
          threshold <output>{t.toFixed(2)}</output>
        </span>
        <input type="range" min={0.05} max={0.95} step={0.05} value={t} onChange={(e) => setT(Number(e.target.value))} />
      </label>
      <ChartBox box={box}>
        <Frame
          x={x}
          y={lin(0, 1, IH, 0)}
          xTicks={[0, 0.25, 0.5, 0.75, 1]}
          yTicks={[]}
          xLabel="Predicted probability of disease"
          yLabel=""
          label={`300 validation fields placed by their predicted probability, diseased ones in the top row. With a threshold of ${t.toFixed(2)}: ${tp} true positives, ${fp} false positives, ${fn} false negatives, ${tn} true negatives.`}
        >
          <rect x={x(t)} y={0} width={IW - x(t)} height={IH} className="sg-yes" />
          <line x1={x(t)} x2={x(t)} y1={0} y2={IH} className="ev-k" />
          <text x={4} y={IH * 0.3 - IH * 0.2} className="chart-direct small">
            really diseased
          </text>
          <text x={4} y={IH * 0.75 - IH * 0.2} className="chart-direct small">
            really healthy
          </text>
          {valProbs.map((p, i) => (
            <circle key={i} cx={x(p)} cy={yPos(valLabels[i], i)} r={3} className={`chart-point ${valLabels[i] ? "s2" : "s1"}`} />
          ))}
        </Frame>
      </ChartBox>
      <div className="tm-grid" aria-live="polite">
        <table className="tm-matrix">
          <thead>
            <tr>
              <td />
              <th scope="col">predicted healthy</th>
              <th scope="col">predicted diseased</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <th scope="row">really healthy</th>
              <td className="tm-ok">
                <strong>{tn}</strong>
                <span>true negatives</span>
              </td>
              <td className="tm-bad">
                <strong>{fp}</strong>
                <span>false positives</span>
              </td>
            </tr>
            <tr>
              <th scope="row">really diseased</th>
              <td className="tm-bad">
                <strong>{fn}</strong>
                <span>false negatives</span>
              </td>
              <td className="tm-ok">
                <strong>{tp}</strong>
                <span>true positives</span>
              </td>
            </tr>
          </tbody>
        </table>
        <dl className="tm-scores">
          <div>
            <dt>precision</dt>
            <dd>{pct(precision)}</dd>
          </div>
          <div>
            <dt>recall</dt>
            <dd>{pct(recall)}</dd>
          </div>
          <div>
            <dt>F1</dt>
            <dd>{f1.toFixed(3)}</dd>
          </div>
          <div>
            <dt>accuracy</dt>
            <dd>{pct(acc)}</dd>
          </div>
        </dl>
      </div>
      <figcaption className="viz-caption">
        Fields in the shaded area are predicted diseased. Lower the threshold and you catch more of the diseased fields (recall goes up) but raise more false
        alarms (precision goes down). Raise it and the reverse happens. The probabilities never change: only the decision does.
      </figcaption>
    </figure>
  );
}
