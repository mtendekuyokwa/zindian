import { useState } from "react";

import { ChartBox, Frame, IH, lin, niceTicks, useChartBox } from "./Charts";
import { farms } from "./farmData";
import { disease, humFit, humidity, sizeFit } from "./modelData";

// Diagrams for Machine Learning > Classic ML > Your First Models.
// Fitted values come from scikit-learn 1.6.1 (see scripts/nb_first_models.py).

/* ================================================================ Workflow */

// Real rows from the made-up clean farm survey. Predictions use the linear
// model fitted on all farms: 164.6 + 1.228 × rain + 988.3 × fertiliser + 493.3 × hybrid.
const TRAIN_ROWS = [
  ["F0001", 980, "False", "False", 1812.5],
  ["F0004", 980, "False", "True", 1382.4],
  ["F0005", 980, "True", "True", 4116.7],
  ["F0212", 420, "False", "False", 682.2],
] as const;
const TEST_ROWS = [
  ["F0011", 980, "True", "True", 2850],
  ["F0213", 420, "True", "False", 1669],
] as const;

const STEPS = [
  {
    title: "Two files",
    code: 'train = pd.read_csv("Train.csv")\ntest = pd.read_csv("Test.csv")',
    note: "The training file has the answers, yield_kg_ha. The test file has the same features, but no answers: those are what you predict.",
  },
  {
    title: "Features and target",
    code: 'features = ["rain_mm", "fertiliser", "hybrid"]\nX = train[features]\ny = train["yield_kg_ha"]',
    note: "Split the training data into X, the features the model may use, and y, the target it should learn to predict.",
  },
  {
    title: "Fit",
    code: "model = LinearRegression()\nmodel.fit(X, y)",
    note: "fit is where the learning happens: the model finds the weights that best turn X into y. For a linear model, these are the same weights you found with lstsq and gradient descent.",
  },
  {
    title: "Predict",
    code: "predictions = model.predict(test[features])",
    note: "predict applies those weights to rows the model has never seen. It never looks at an answer, because there isn't one.",
  },
  {
    title: "Submit",
    code: 'submission = pd.DataFrame({"farm_id": test["farm_id"],\n                           "yield_kg_ha": predictions})\nsubmission.to_csv("submission.csv", index=False)',
    note: "On Zindi, you upload this file. The site compares it with the hidden answers and puts your score on the leaderboard.",
  },
];

export function ModelWorkflow() {
  const [i, setI] = useState(0);
  const s = STEPS[i];
  const xy = i >= 1;
  const fitted = i >= 2;
  const predicted = i >= 3;
  const submitted = i >= 4;
  return (
    <figure className="viz wide mw">
      <p className="viz-title">From training data to a submission</p>
      <ol className="mw-steps" aria-label="Steps">
        {STEPS.map((st, n) => (
          <li key={st.title}>
            <button type="button" aria-pressed={n === i} onClick={() => setI(n)}>
              <span className="sac-num">{n + 1}</span> {st.title}
            </button>
          </li>
        ))}
      </ol>
      <div className="mw-files">
        <div className="mw-file">
          <p className="mono-label">Train.csv</p>
          <div className="ng-scroll">
            <table className="mw-table">
              <thead>
                <tr>
                  <th scope="col">farm_id</th>
                  <th scope="col" className={xy ? "is-x" : ""}>rain_mm</th>
                  <th scope="col" className={xy ? "is-x" : ""}>fertiliser</th>
                  <th scope="col" className={xy ? "is-x" : ""}>hybrid</th>
                  <th scope="col" className={xy ? "is-y" : ""}>yield_kg_ha</th>
                </tr>
              </thead>
              <tbody>
                {TRAIN_ROWS.map((r) => (
                  <tr key={r[0]}>
                    <td>{r[0]}</td>
                    <td className={xy ? "is-x" : ""}>{r[1]}</td>
                    <td className={xy ? "is-x" : ""}>{r[2]}</td>
                    <td className={xy ? "is-x" : ""}>{r[3]}</td>
                    <td className={xy ? "is-y" : ""}>{r[4]}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
        <div className={`mw-model${fitted ? " is-on" : ""}`} aria-live="polite">
          <p className="mono-label">model</p>
          {fitted ? (
            <p className="mw-eq">
              164.6 + 1.228 × rain_mm
              <br />+ 988.3 × fertiliser
              <br />+ 493.3 × hybrid
            </p>
          ) : (
            <p className="mw-eq is-empty">not fitted yet</p>
          )}
        </div>
        <div className="mw-file">
          <p className="mono-label">{submitted ? "submission.csv" : "Test.csv"}</p>
          <div className="ng-scroll">
            <table className="mw-table">
              <thead>
                <tr>
                  <th scope="col">farm_id</th>
                  {!submitted && (
                    <>
                      <th scope="col" className={xy ? "is-x" : ""}>rain_mm</th>
                      <th scope="col" className={xy ? "is-x" : ""}>fertiliser</th>
                      <th scope="col" className={xy ? "is-x" : ""}>hybrid</th>
                    </>
                  )}
                  <th scope="col" className={predicted ? "is-pred" : ""}>yield_kg_ha</th>
                </tr>
              </thead>
              <tbody>
                {TEST_ROWS.map((r) => (
                  <tr key={r[0]}>
                    <td>{r[0]}</td>
                    {!submitted && (
                      <>
                        <td className={xy ? "is-x" : ""}>{r[1]}</td>
                        <td className={xy ? "is-x" : ""}>{r[2]}</td>
                        <td className={xy ? "is-x" : ""}>{r[3]}</td>
                      </>
                    )}
                    <td className={predicted ? "is-pred" : "mw-unknown"}>{predicted ? r[4] : "?"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
      <pre className="nb-out mw-code">{s.code}</pre>
      <figcaption className="viz-caption" aria-live="polite">
        {s.note}
      </figcaption>
    </figure>
  );
}

/* ================================================================ Line fitting */

const plots = farms.map((f) => f[2]);
const kgs = farms.map((f) => f[3]);

export function LineFitter() {
  const [slope, setSlope] = useState(1000);
  const [intercept, setIntercept] = useState(500);
  const box = useChartBox();
  const { IW } = box[1];
  const x = lin(0, 1.7, 0, IW);
  const y = lin(0, 6000, IH, 0);
  const preds = plots.map((p) => intercept + slope * p);
  const mse = preds.reduce((s, p, i) => s + (p - kgs[i]) ** 2, 0) / preds.length;
  const best = plots.map((p) => sizeFit.intercept + sizeFit.slope * p);
  const bestMse = best.reduce((s, p, i) => s + (p - kgs[i]) ** 2, 0) / best.length;
  const isBest = Math.abs(slope - sizeFit.slope) < 0.05 && Math.abs(intercept - sizeFit.intercept) < 0.05;
  return (
    <figure className="viz wide charts lf">
      <p className="viz-title">Fit a line by hand</p>
      <div className="lf-sliders">
        <label>
          <span>
            slope <output>{slope.toFixed(1)}</output> kg per hectare
          </span>
          <input type="range" min={0} max={3000} step={10} value={slope} onChange={(e) => setSlope(Number(e.target.value))} />
        </label>
        <label>
          <span>
            intercept <output>{intercept.toFixed(1)}</output> kg
          </span>
          <input type="range" min={-1000} max={1500} step={10} value={intercept} onChange={(e) => setIntercept(Number(e.target.value))} />
        </label>
      </div>
      <ChartBox box={box}>
        <Frame
          x={x}
          y={y}
          xTicks={niceTicks(0, 1.7)}
          yTicks={niceTicks(0, 6000)}
          xLabel="Size of maize plot (hectares)"
          yLabel="Maize harvested (kg)"
          label={`Scatter plot of 462 farms with the line maize_kg = ${intercept.toFixed(1)} + ${slope.toFixed(1)} × plot_ha. Its root mean squared error is ${Math.round(Math.sqrt(mse))} kg.`}
        >
          {plots.map((p, i) => (
            <line key={`r${i}`} x1={x(p)} x2={x(p)} y1={y(kgs[i])} y2={y(preds[i])} className="lf-resid" />
          ))}
          {plots.map((p, i) => (
            <circle key={i} cx={x(p)} cy={y(kgs[i])} r={2.6} className="chart-point s1" />
          ))}
          <line x1={x(0)} y1={y(intercept)} x2={x(1.7)} y2={y(intercept + slope * 1.7)} className="lf-line" />
        </Frame>
      </ChartBox>
      <p className="stat-status" aria-live="polite">
        Root mean squared error: <strong>{Math.round(Math.sqrt(mse)).toLocaleString("en-GB")} kg</strong>
        {isBest ? " (the best possible straight line)" : `. The best possible line gets ${Math.round(Math.sqrt(bestMse)).toLocaleString("en-GB")} kg.`}
      </p>
      <div className="controls">
        <button
          type="button"
          className="small-btn primary"
          disabled={isBest}
          onClick={() => {
            setSlope(sizeFit.slope);
            setIntercept(sizeFit.intercept);
          }}
        >
          Show scikit-learn's line
        </button>
      </div>
      <figcaption className="viz-caption">
        The thin lines are the errors, from each farm to the line. <code>LinearRegression</code> chooses the slope and intercept that make the mean of their
        squares as small as possible: here, {sizeFit.slope} kg per hectare and {sizeFit.intercept} kg.
      </figcaption>
    </figure>
  );
}

/* ================================================================ Sigmoid */

const sigmoid = (z: number) => 1 / (1 + Math.exp(-z));
// A fixed jitter so the dots at 0 and 1 don't sit on top of each other.
const jit = humidity.map((_, i) => (((i * 7919) % 97) / 96 - 0.5) * 0.09);

export function SigmoidFitter() {
  const [w, setW] = useState(0.05);
  const [b, setB] = useState(-4);
  const [threshold, setThreshold] = useState(0.5);
  const box = useChartBox();
  const { IW } = box[1];
  const x = lin(53, 97, 0, IW);
  const y = lin(-0.1, 1.1, IH, 0);
  const probs = humidity.map((h) => sigmoid(w * h + b));
  const correct = probs.filter((p, i) => (p >= threshold ? 1 : 0) === disease[i]).length;
  const acc = correct / probs.length;
  const curve = Array.from({ length: 89 }, (_, i) => 53 + i * 0.5)
    .map((h) => `${x(h)},${y(sigmoid(w * h + b))}`)
    .join(" ");
  // The humidity at which the probability crosses the threshold.
  const cross = (Math.log(threshold / (1 - threshold)) - b) / w;
  const isBest = Math.abs(w - humFit.weight) < 1e-6 && Math.abs(b - humFit.bias) < 1e-6;

  return (
    <figure className="viz wide charts sg">
      <p className="viz-title">From a score to a probability</p>
      <div className="lf-sliders">
        <label>
          <span>
            weight <output>{w.toFixed(3)}</output>
          </span>
          <input type="range" min={0} max={0.3} step={0.005} value={w} onChange={(e) => setW(Number(e.target.value))} />
        </label>
        <label>
          <span>
            bias <output>{b.toFixed(2)}</output>
          </span>
          <input type="range" min={-25} max={0} step={0.25} value={b} onChange={(e) => setB(Number(e.target.value))} />
        </label>
        <label>
          <span>
            threshold <output>{threshold.toFixed(2)}</output>
          </span>
          <input type="range" min={0.05} max={0.95} step={0.05} value={threshold} onChange={(e) => setThreshold(Number(e.target.value))} />
        </label>
      </div>
      <ChartBox box={box}>
        <Frame
          x={x}
          y={y}
          xTicks={[55, 65, 75, 85, 95]}
          yTicks={[0, 0.5, 1]}
          xLabel="Humidity over the last two weeks (%)"
          yLabel="Probability of disease"
          label={`1,200 fields, diseased ones at the top and healthy ones at the bottom, with the curve sigmoid(${w.toFixed(3)} × humidity ${b.toFixed(2)}). With a threshold of ${threshold}, ${(acc * 100).toFixed(1)}% are classified correctly.`}
        >
          {cross > 53 && cross < 97 && (
            <rect x={x(cross)} y={0} width={IW - x(cross)} height={IH} className="sg-yes" />
          )}
          <line x1={0} x2={IW} y1={y(threshold)} y2={y(threshold)} className="calc-best" />
          {humidity.map((h, i) => (
            <circle
              key={i}
              cx={x(h + jit[i] * 8)}
              cy={y(disease[i] + jit[(i + 5) % jit.length])}
              r={2.4}
              className={`chart-point ${disease[i] ? "s2" : "s1"}`}
            />
          ))}
          <polyline points={curve} className="stat-curve" />
        </Frame>
      </ChartBox>
      <ul className="chart-legend">
        <li>
          <span className="chart-key dot s2" aria-hidden="true" />
          diseased (1)
        </li>
        <li>
          <span className="chart-key dot s1" aria-hidden="true" />
          healthy (0)
        </li>
        <li>
          <span className="chart-key line sg-key" aria-hidden="true" />
          predicted probability
        </li>
      </ul>
      <p className="stat-status" aria-live="polite">
        Fields predicted diseased: humidity above {cross > 97 ? "97 (none)" : cross < 53 ? "53 (all)" : `${cross.toFixed(1)}%`}. Correct:{" "}
        <strong>{(acc * 100).toFixed(1)}%</strong> of 1,200.
      </p>
      <div className="controls">
        <button
          type="button"
          className="small-btn primary"
          disabled={isBest && threshold === 0.5}
          onClick={() => {
            setW(humFit.weight);
            setB(humFit.bias);
            setThreshold(0.5);
          }}
        >
          Show scikit-learn's curve
        </button>
      </div>
      <figcaption className="viz-caption">
        The weight and bias make a score, weight × humidity + bias, exactly like linear regression. The sigmoid squashes the score into a probability between
        0 and 1. The threshold turns the probability into a yes or no: the shaded part of the chart is where the model says "diseased".
      </figcaption>
    </figure>
  );
}

