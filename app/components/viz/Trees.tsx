import { useState, type ReactNode } from "react";

import { ChartBox, Frame, IH, lin, niceTicks, useChartBox } from "./Charts";
import { boostGrid, boostPoints, boostStages, depthCurve, forestExamples, linearVal, tree3 } from "./treesData";

// Diagrams for Machine Learning > Classic ML > Trees and Ensembles.
// Everything comes from scikit-learn 1.6.1 on the made-up maize trials
// (see scripts/sklearn_results.py).

type TreeNode = {
  samples: number;
  value: number;
  feature?: string;
  threshold?: number;
  left?: TreeNode;
  right?: TreeNode;
};

type Example = (typeof forestExamples)[number];

const fmt = (v: number) => Math.round(v).toLocaleString("en-GB");

/** A trial's value for one of the model's (possibly one-hot) feature columns. */
function featureValue(e: Example, feature: string): number {
  if (feature === "rain_mm") return e.rain;
  if (feature === "planting_week") return e.week;
  if (feature === "fertiliser_kg_ha") return e.fert;
  const [col, ...rest] = feature.split("_");
  const level = rest.join("_");
  if (col === "soil") return e.soil === level ? 1 : 0;
  if (feature.startsWith("variety_")) return e.variety === feature.slice(8) ? 1 : 0;
  if (feature.startsWith("previous_crop_")) return e.prev === feature.slice(14) ? 1 : 0;
  return 0;
}

const describe = (feature: string, threshold: number, yes: boolean) => {
  const sign = yes ? "≤" : ">";
  return `${feature} ${sign} ${threshold}`;
};

function Branch({
  node,
  depth,
  maxDepth,
  path,
  label,
}: {
  node: TreeNode;
  depth: number;
  maxDepth: number;
  path: Set<TreeNode> | null;
  label: string;
}): ReactNode {
  const isLeaf = !node.feature || depth >= maxDepth;
  const onPath = path?.has(node) ?? false;
  return (
    <li className={`tx-node${onPath ? " is-path" : ""}${path && !onPath ? " is-dim" : ""}`}>
      <div className="tx-box">
        <span className="tx-rule">{label}</span>
        <span className="tx-stats">
          {node.samples} trials, average <strong>{fmt(node.value)}</strong> kg/ha
          {isLeaf && <span className="tx-leaf"> → predict {fmt(node.value)}</span>}
        </span>
      </div>
      {!isLeaf && node.left && node.right && (
        <ul>
          <Branch node={node.left} depth={depth + 1} maxDepth={maxDepth} path={path} label={describe(node.feature!, node.threshold!, true)} />
          <Branch node={node.right} depth={depth + 1} maxDepth={maxDepth} path={path} label={describe(node.feature!, node.threshold!, false)} />
        </ul>
      )}
    </li>
  );
}

export function TreeExplorer() {
  const [depth, setDepth] = useState(2);
  const [ex, setEx] = useState<number | null>(null);
  const root = tree3 as unknown as TreeNode;

  let path: Set<TreeNode> | null = null;
  let leaf: TreeNode | null = null;
  if (ex !== null) {
    const e = forestExamples[ex];
    path = new Set();
    let n: TreeNode | undefined = root;
    let d = 0;
    while (n) {
      path.add(n);
      leaf = n;
      if (!n.feature || d >= depth) break;
      n = featureValue(e, n.feature) <= n.threshold! ? n.left : n.right;
      d++;
    }
  }
  const val = depthCurve[depth - 1][2];
  const e = ex !== null ? forestExamples[ex] : null;

  return (
    <figure className="viz wide tx">
      <p className="viz-title">A decision tree is a set of questions</p>
      <div className="controls" style={{ marginTop: 0 }}>
        <div className="seg" role="group" aria-label="Depth of the tree">
          {[1, 2, 3].map((d) => (
            <button key={d} type="button" aria-pressed={depth === d} onClick={() => setDepth(d)}>
              depth {d}
            </button>
          ))}
        </div>
      </div>
      <div className="controls">
        <span className="tx-follow">Follow a trial:</span>
        <div className="ng-picks" role="group" aria-label="Follow a trial through the tree">
          {forestExamples.map((t, i) => (
            <button key={t.id} type="button" aria-pressed={ex === i} onClick={() => setEx(ex === i ? null : i)}>
              {t.rain} mm, week {t.week}, {t.fert} kg
            </button>
          ))}
        </div>
      </div>
      <ul className="tx-tree" aria-live="polite">
        <Branch node={root} depth={0} maxDepth={depth} path={path} label="all trials" />
      </ul>
      <p className="stat-status" aria-live="polite">
        {e && leaf ? (
          <>
            Trial {e.id} ({e.soil}, {e.variety}, after {e.prev}) lands in a leaf that predicts <strong>{fmt(leaf.value)}</strong> kg/ha. It really yielded{" "}
            <strong>{fmt(e.actual)}</strong>.{" "}
          </>
        ) : null}
        Validation RMSE at depth {depth}: <strong>{fmt(val)}</strong> kg/ha (a straight line: {fmt(linearVal)}).
      </p>
      <figcaption className="viz-caption">
        Each question splits the trials into two groups whose yields are as different as possible, and each leaf predicts the average of its group. The first
        question is about rain, at 650 mm. Notice that on the dry side the tree never asks about fertiliser: in this data, fertiliser only pays off
        when there's enough rain, and the tree found that on its own.
      </figcaption>
    </figure>
  );
}

/* ================================================================ Forest */

export function ForestVotes() {
  const [i, setI] = useState(0);
  const e = forestExamples[i];
  const box = useChartBox();
  const { IW } = box[1];
  const lo = 0;
  const hi = 6500;
  const x = lin(lo, hi, 0, IW);
  const mean = e.trees.reduce((a, b) => a + b, 0) / e.trees.length;
  const treeErrs = e.trees.map((t) => Math.abs(t - e.actual));
  const typical = [...treeErrs].sort((a, b) => a - b)[Math.floor(treeErrs.length / 2)];
  const y = lin(0, 1, IH, 0);
  return (
    <figure className="viz wide charts fv">
      <p className="viz-title">25 trees, one prediction</p>
      <div className="ng-picks" role="group" aria-label="Choose a trial">
        {forestExamples.map((t, n) => (
          <button key={t.id} type="button" aria-pressed={n === i} onClick={() => setI(n)}>
            {t.id}
          </button>
        ))}
      </div>
      <p className="fv-trial">
        {e.rain} mm of rain, planted in week {e.week}, {e.fert} kg of fertiliser, {e.soil} soil, {e.variety} seed, after {e.prev}.
      </p>
      <ChartBox box={box}>
        <Frame
          x={x}
          y={y}
          xTicks={niceTicks(lo, hi, 6)}
          yTicks={[]}
          xLabel="Predicted yield (kg/ha)"
          yLabel=""
          label={`25 trees predict between ${fmt(Math.min(...e.trees))} and ${fmt(Math.max(...e.trees))} kg/ha. Their average is ${fmt(mean)}; the trial really yielded ${fmt(e.actual)}.`}
        >
          {e.trees.map((t, k) => (
            <circle key={k} cx={x(t)} cy={y(0.25 + ((k * 37) % 25) / 25 * 0.5)} r={5} className="chart-point s1">
              <title>{`tree ${k + 1}: ${fmt(t)} kg/ha`}</title>
            </circle>
          ))}
          <line x1={x(mean)} x2={x(mean)} y1={0} y2={IH} className="chart-mark mark-mean" />
          <line x1={x(e.actual)} x2={x(e.actual)} y1={0} y2={IH} className="fv-actual" />
        </Frame>
      </ChartBox>
      <ul className="chart-legend">
        <li>
          <span className="chart-key dot s1" aria-hidden="true" />
          one tree
        </li>
        <li>
          <span className="chart-key line mark-mean" aria-hidden="true" />
          forest (the average): {fmt(mean)}
        </li>
        <li>
          <span className="chart-key line fv-key-actual" aria-hidden="true" />
          actual: {fmt(e.actual)}
        </li>
      </ul>
      <p className="stat-status" aria-live="polite">
        A typical single tree is off by <strong>{fmt(typical)}</strong> kg/ha here; the forest's average is off by{" "}
        <strong>{fmt(Math.abs(mean - e.actual))}</strong>.
      </p>
      <figcaption className="viz-caption">
        Each tree saw a different random sample of the trials, so each makes different mistakes. Averaging them cancels much of that out. The forest is
        usually closer than most of its trees, though not on every trial.
      </figcaption>
    </figure>
  );
}

/* ================================================================ Boosting */

export function BoostingStages() {
  const [s, setS] = useState(0);
  const stage = boostStages[s];
  const box = useChartBox();
  const { IW } = box[1];
  const x = lin(350, 1500, 0, IW);
  const y = lin(0, 6500, IH, 0);
  const curve = boostGrid.map((r, k) => `${x(r)},${y(stage.pred[k])}`).join(" ");
  const best = Math.min(...boostStages.map((b) => b.rmse));
  return (
    <figure className="viz wide charts bs">
      <p className="viz-title">Boosting, one small tree at a time</p>
      <div className="ng-picks" role="group" aria-label="Number of trees">
        {boostStages.map((b, n) => (
          <button key={b.stage} type="button" aria-pressed={n === s} onClick={() => setS(n)}>
            {b.stage} {b.stage === 1 ? "tree" : "trees"}
          </button>
        ))}
      </div>
      <ChartBox box={box}>
        <Frame
          x={x}
          y={y}
          xTicks={[400, 600, 800, 1000, 1200, 1400]}
          yTicks={niceTicks(0, 6500, 5)}
          xLabel="Season rainfall (mm)"
          yLabel="Yield (kg/ha)"
          label={`Trials' yield against rainfall, with the boosted model's prediction after ${stage.stage} trees. Validation RMSE ${stage.rmse}.`}
        >
          {boostPoints.map(([r, v], k) => (
            <circle key={k} cx={x(r)} cy={y(v)} r={2.4} className="chart-point s1 is-faint" />
          ))}
          <polyline points={curve} className="bs-curve" />
        </Frame>
      </ChartBox>
      <p className="stat-status" aria-live="polite">
        After {stage.stage} {stage.stage === 1 ? "tree" : "trees"}: validation RMSE <strong>{stage.rmse}</strong> kg/ha
        {stage.rmse === best ? " (the best of these)" : ""}.
      </p>
      <figcaption className="viz-caption">
        Using rainfall alone, each new tree is tiny, with just two levels of questions, and is fitted to the errors left by all the trees before it, then
        added in at a tenth of its size (the learning rate). With one tree, the model is barely different from the average yield. It slowly finds the hump where yields peak around 1,000 mm, and
        after many trees starts chasing noise: the validation error creeps back up.
      </figcaption>
    </figure>
  );
}
