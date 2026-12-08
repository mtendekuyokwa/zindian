"""Notebooks and practice data for Machine Learning > Unsupervised Learning.

Two made-up datasets:

- a survey of 360 smallholder farms, with five numeric features and four
  hidden types of farm, for clustering and PCA;
- a set of produce deliveries, with a small share of implausible records, for
  anomaly detection.

Every number is invented. The patterns are plausible; the farms, deliveries
and anomalies are not real.

The clustering and anomaly results depend on random starts and library
versions, so the checks use ranges rather than exact numbers. The project
checklist quotes values produced with scikit-learn 1.6.1 (Colab's version,
December 2026).
"""

import csv
import io
import random

from nbkit import HEADER, code, md, write
from nb_pandas import _save_cell

# ---------------------------------------------------------------- farms

FARM_COLUMNS = [
    "farm_id",
    "plot_ha",
    "maize_share",
    "fertiliser_kg_ha",
    "distance_to_market_km",
    "off_farm_income_mwk_month",
]
FARM_FEATURES = FARM_COLUMNS[1:]
FARMS_PER_SEGMENT = 90


def _clip(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def farm_rows(n_per: int = FARMS_PER_SEGMENT, seed: int = 41) -> list[dict]:
    """Four hidden farm types, each with a clear but noisy profile."""
    rng = random.Random(seed)
    rows = []
    n = 0
    for segment in range(4):
        for _ in range(n_per):
            n += 1
            if segment == 0:  # subsistence maize growers
                plot = _clip(rng.gauss(0.75, 0.18), 0.25, 1.4)
                share = _clip(rng.gauss(0.84, 0.05), 0.6, 0.96)
                fert = _clip(rng.gauss(9, 7), 0, 35)
                dist = _clip(rng.gauss(14, 7), 2, 35)
                income = _clip(rng.gauss(45, 35), 0, 160)
            elif segment == 1:  # commercial maize farms
                plot = _clip(rng.gauss(3.9, 0.9), 1.8, 7.0)
                share = _clip(rng.gauss(0.74, 0.07), 0.5, 0.92)
                fert = _clip(rng.gauss(185, 38), 70, 300)
                dist = _clip(rng.gauss(33, 13), 5, 75)
                income = _clip(rng.gauss(120, 60), 0, 320)
            elif segment == 2:  # diversified smallholders
                plot = _clip(rng.gauss(1.25, 0.28), 0.55, 2.2)
                share = _clip(rng.gauss(0.44, 0.07), 0.2, 0.65)
                fert = _clip(rng.gauss(52, 18), 5, 110)
                dist = _clip(rng.gauss(16, 7), 2, 38)
                income = _clip(rng.gauss(410, 120), 90, 800)
            else:  # market gardeners
                plot = _clip(rng.gauss(0.8, 0.2), 0.25, 1.5)
                share = _clip(rng.gauss(0.16, 0.07), 0.0, 0.38)
                fert = _clip(rng.gauss(118, 30), 35, 230)
                dist = _clip(rng.gauss(8, 4), 1, 22)
                income = _clip(rng.gauss(250, 90), 30, 520)
            rows.append({
                "farm_id": f"F{n:03d}",
                "plot_ha": round(plot, 2),
                "maize_share": round(share, 2),
                "fertiliser_kg_ha": round(fert),
                "distance_to_market_km": round(dist, 1),
                "off_farm_income_mwk_month": round(income),
            })
    return rows


def _csv(rows: list[dict], columns: list[str]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def farms_csv() -> str:
    return _csv(farm_rows(), FARM_COLUMNS)


# ---------------------------------------------------------------- deliveries

DELIVERY_COLUMNS = [
    "delivery_id",
    "bags",
    "moisture_pct",
    "price_mwk_per_kg",
    "distance_km",
    "waiting_hours",
]
DELIVERY_FEATURES = DELIVERY_COLUMNS[1:]


def delivery_rows(n: int = 400, seed: int = 72, anomaly_rate: float = 0.05) -> tuple[list[dict], list[str]]:
    """Normal deliveries, plus a few planted recording errors and oddities."""
    rng = random.Random(seed)
    rows = []
    planted = []
    n_anomalies = round(n * anomaly_rate)
    anomaly_indices = set(rng.sample(range(n), n_anomalies))
    for i in range(n):
        delivery_id = f"D{i + 1:04d}"
        if i in anomaly_indices:
            kind = rng.choice(["bags", "moisture", "price", "distance", "waiting"])
            bags = _clip(rng.gauss(125, 24), 60, 210)
            moisture = _clip(rng.gauss(12.6, 1.1), 9, 16)
            price = _clip(rng.gauss(380 - 8 * (moisture - 12.5), 28), 260, 500)
            dist = _clip(rng.gauss(32, 11), 3, 75)
            wait = _clip(rng.gauss(4.2, 1.3), 0.5, 9)
            if kind == "bags":
                bags = rng.choice([rng.randint(430, 700), rng.randint(0, 8)])
            elif kind == "moisture":
                moisture = rng.choice([round(rng.uniform(24, 36), 1), round(rng.uniform(2, 5), 1)])
            elif kind == "price":
                price = rng.choice([round(rng.uniform(850, 1600)), round(rng.uniform(40, 120))])
            elif kind == "distance":
                dist = rng.choice([round(rng.uniform(140, 320), 1), round(rng.uniform(0.1, 1.0), 1)])
            else:
                wait = rng.choice([round(rng.uniform(18, 40), 1), round(rng.uniform(0.0, 0.2), 1)])
            planted.append(delivery_id)
        else:
            bags = _clip(rng.gauss(125, 24), 60, 210)
            moisture = _clip(rng.gauss(12.6, 1.1), 9, 16)
            price = _clip(rng.gauss(380 - 8 * (moisture - 12.5), 28), 260, 500)
            dist = _clip(rng.gauss(32, 11), 3, 75)
            wait = _clip(rng.gauss(4.2, 1.3), 0.5, 9)
        rows.append({
            "delivery_id": delivery_id,
            "bags": int(round(bags)),
            "moisture_pct": round(moisture, 1),
            "price_mwk_per_kg": int(round(price)),
            "distance_km": round(dist, 1),
            "waiting_hours": round(wait, 1),
        })
    return rows, planted


def deliveries_csv(with_labels: bool = False, n: int = 400, seed: int = 72) -> tuple[str, list[str]]:
    rows, planted = delivery_rows(n=n, seed=seed)
    if with_labels:
        columns = DELIVERY_COLUMNS + ["is_anomaly"]
        for row in rows:
            row["is_anomaly"] = int(row["delivery_id"] in set(planted))
    else:
        columns = DELIVERY_COLUMNS
    return _csv(rows, columns), planted


# ---------------------------------------------------------------- shared cells

FARM_NOTE = """\
The practice data is a made-up survey of **360 smallholder farms** in Malawi.
The farms fall into four broad types, but you are not told which type each
farm is: that is the point. **Every number is invented.**

| Column | Meaning |
| --- | --- |
| `farm_id` | Which farm |
| `plot_ha` | Land farmed, in hectares |
| `maize_share` | Share of that land planted with maize (0 to 1) |
| `fertiliser_kg_ha` | Fertiliser applied, in kg per hectare |
| `distance_to_market_km` | Distance to the nearest market |
| `off_farm_income_mwk_month` | Off-farm income, in kwacha per month |"""

DELIVERY_NOTE = """\
The practice data is a set of **produce deliveries** recorded by a made-up
buyer. Each row is one delivery. **Every number is invented.**

| Column | Meaning |
| --- | --- |
| `delivery_id` | Which delivery |
| `bags` | Number of 50 kg bags delivered |
| `moisture_pct` | Grain moisture, in % |
| `price_mwk_per_kg` | Price paid, in kwacha per kg |
| `distance_km` | Distance travelled from the farm |
| `waiting_hours` | Hours spent waiting to unload |"""


def _farm_setup(extra_imports: str = "") -> str:
    return _save_cell({"farm-segments.csv": farms_csv()}, "It saves the practice file.") + (
        "\nimport numpy as np\nimport matplotlib.pyplot as plt\n"
        + extra_imports
        + '\nfarms = pd.read_csv("farm-segments.csv")\n'
        + f"features = {FARM_FEATURES!r}\nfarms.head(3)"
    )


def _delivery_setup(extra_imports: str = "", labels: bool = True) -> str:
    text, _ = deliveries_csv(with_labels=labels)
    note = "It saves the practice file."
    if labels:
        note += " The `is_anomaly` column is the answer: don't use it as a feature."
    return _save_cell({"deliveries.csv": text}, note) + (
        "\nimport numpy as np\nimport matplotlib.pyplot as plt\nimport pandas as pd\n"
        + extra_imports
        + '\ndeliveries = pd.read_csv("deliveries.csv")\ndeliveries.head(3)'
    )


# ---------------------------------------------------------------- notebooks


def kmeans_nb():
    write(
        "k-means.ipynb",
        [
            md(HEADER.format(title="Practice: K-means")),
            md(FARM_NOTE),
            code(_farm_setup("from sklearn.preprocessing import StandardScaler\nfrom sklearn.cluster import KMeans\nfrom sklearn.metrics import silhouette_score\n")),
            md("""\
## Exercise 1: look, then scale

Print the shape of `farms`, the number of missing values in each column, and
`farms[features].describe().round(1)`. Which features have the largest
numbers?

Then make a `StandardScaler`, fit it to `farms[features]`, and transform the
same rows into `X`. Check that each column of `X` has mean about 0 and
standard deviation about 1."""),
            code("# Your code here\n"),
            code('# Check\nassert X.shape == (360, 5)\nassert np.allclose(X.mean(axis=0), 0, atol=1e-9)\nassert np.allclose(X.std(axis=0), 1, atol=1e-9)\nprint("Correct!")'),
            md("""\
## Exercise 2: fit four clusters

Fit `KMeans(n_clusters=4, n_init=10, random_state=0)` to `X`, storing the
fitted model in `model` and the labels in `labels`. Print `model.inertia_`,
the number of farms in each cluster, and the silhouette score.

The labels are numbers from 0 to 3. They are arbitrary: cluster 2 is not
"better" than cluster 0."""),
            code("# Your code here\n"),
            code('# Check\nassert len(set(labels)) == 4\nassert model.inertia_ < 450\nassert np.bincount(labels).min() > 60\nassert silhouette_score(X, labels) > 0.45\nprint("Correct!", round(model.inertia_, 1), round(silhouette_score(X, labels), 3))'),
            md("""\
## Exercise 3: what scaling changes

Fit a second `KMeans` with the same settings to the **unscaled**
`farms[features]`, store its labels in `raw_labels`, and compare the cluster
sizes and silhouette scores. Which features dominate when the units are left
alone? Explain in a comment."""),
            code("# Your code here\n"),
            code('# Check\nassert len(set(raw_labels)) == 4\nassert len(raw_labels) == len(labels)\nprint("Scaled silhouette:", round(silhouette_score(X, labels), 3))\nprint("Raw silhouette:   ", round(silhouette_score(farms[features], raw_labels), 3))'),
            md("""\
## Exercise 4: profile the clusters

Make a table `profile` with one row per cluster and the mean of each feature:
`farms.assign(cluster=labels).groupby("cluster")[features].mean().round(1)`.
Sort it by `plot_ha` and print it.

Then turn the centres back into the original units:
`pd.DataFrame(scaler.inverse_transform(model.cluster_centers_), columns=features)`.
Do the centres tell the same story as the profile table?"""),
            code("# Your code here\n"),
            code('# Check\nassert profile.shape == (4, 5)\nassert profile["plot_ha"].max() > 3\nassert profile["maize_share"].min() < 0.3\nprint("Correct!")\nprofile'),
            md("""\
## Exercise 5: name the segments

Look at the profile table and give each cluster a short name, such as
"commercial maize", "subsistence maize", "diversified" or "market garden".
Write the names in a dictionary `names`, mapping the cluster number to its
name. Add the labels to `farms` as `farms["cluster"] = labels`, then add a
`segment` column using `farms["cluster"].map(names)`.

There is no single correct set of names; the test is whether someone else
could read your table and agree."""),
            code("# Your code here\n"),
            code('# Check\nassert set(names) == {0, 1, 2, 3}\nassert all(isinstance(v, str) and v for v in names.values())\nassert farms["segment"].notna().all()\nprint("Correct!", sorted(names.values()))'),
        ],
    )


def choosing_k_nb():
    write(
        "choosing-k.ipynb",
        [
            md(HEADER.format(title="Practice: Choosing the number of clusters")),
            md(FARM_NOTE),
            code(_farm_setup("from sklearn.preprocessing import StandardScaler\nfrom sklearn.cluster import KMeans\nfrom sklearn.metrics import silhouette_score, silhouette_samples, adjusted_rand_score\n")),
            md("""\
## Exercise 1: inertia for each k

Scale the features into `X` as in the last lesson. For every `k` from 1 to
8, fit `KMeans(n_clusters=k, n_init=10, random_state=0)` and store
`model.inertia_` in a list `inertias`. Print the list.

Inertia always falls as k grows. Why can't you just choose the smallest
inertia?"""),
            code("# Your code here\n"),
            code('# Check\nassert len(inertias) == 8\nassert all(inertias[i] > inertias[i + 1] for i in range(7))\nprint("Correct!", [round(v, 1) for v in inertias])'),
            md("""\
## Exercise 2: draw the elbow

Plot `k` on the x-axis and `inertias` on the y-axis. Mark the point where
the curve bends most sharply. There is no formula for the elbow: you are
looking for the point after which extra clusters buy little extra tightness."""),
            code("# Your code here\n"),
            md("""\
## Exercise 3: silhouette for each k

For every `k` from 2 to 8, fit k-means and store
`silhouette_score(X, labels)` in `scores`. Print a table of k and score, then
plot it. Which k has the highest score?

The silhouette score compares each point's distance to its own cluster with
its distance to the nearest other cluster. It is between -1 and 1; higher is
better."""),
            code("# Your code here\n"),
            code('# Check\nassert len(scores) == 7\nassert all(-1 <= s <= 1 for s in scores)\nassert int(np.argmax(scores)) + 2 == 4\nassert max(scores) > 0.5\nprint("Correct!", list(range(2, 9))[int(np.argmax(scores))], round(max(scores), 3))'),
            md("""\
## Exercise 4: a silhouette plot

For `k=4`, fit k-means again and store its labels in `labels`, then use
`silhouette_samples(X, labels)` to get one score per farm.
Draw a horizontal bar for each farm, grouped by cluster and sorted within
each group, with a vertical line at the overall mean. Clusters that dip below
zero contain farms that may fit a neighbouring cluster better."""),
            code("# Your code here\n"),
            code('# Check\nsamples = silhouette_samples(X, labels)\nassert len(samples) == 360\nassert abs(samples.mean() - silhouette_score(X, labels)) < 1e-9\nprint("Correct!", round(samples.mean(), 3))'),
            md("""\
## Exercise 5: is the answer stable?

Fit k-means with `k=4` three times, using `random_state=0`, `1` and `2`.
Store the labels in a list `runs`. Compare each pair with
`adjusted_rand_score`, which is 1 when two labellings agree perfectly and
about 0 when they are unrelated.

Well-separated clusters should give the same grouping every time, even
though the cluster numbers may change."""),
            code("# Your code here\n"),
            code('# Check\nassert len(runs) == 3\nassert adjusted_rand_score(runs[0], runs[1]) > 0.8\nassert adjusted_rand_score(runs[0], runs[2]) > 0.8\nprint("Correct! The grouping is stable across starts.")'),
        ],
    )


def hierarchical_nb():
    write(
        "hierarchical-and-density.ipynb",
        [
            md(HEADER.format(title="Practice: Hierarchical and density-based clustering")),
            md(FARM_NOTE + """

This notebook also uses `make_moons`, two small made-up interlocking
crescents."""),
            code(_farm_setup("from sklearn.preprocessing import StandardScaler\nfrom sklearn.cluster import AgglomerativeClustering, DBSCAN, KMeans\nfrom sklearn.datasets import make_moons\nfrom sklearn.metrics import adjusted_rand_score, silhouette_score\nfrom scipy.cluster.hierarchy import dendrogram, linkage\n")),
            md("""\
## Exercise 1: agglomerative clustering

Scale the farm features into `X`. Fit
`AgglomerativeClustering(n_clusters=4, linkage="ward")` and store the labels
in `hc_labels`. Fit k-means with `k=4` too, store its labels in `labels`, and
compare the two labellings with `adjusted_rand_score`.

Do they find the same four groups? They need not agree exactly: the methods
optimise different things."""),
            code("# Your code here\n"),
            code('# Check\nassert len(set(hc_labels)) == 4\nassert adjusted_rand_score(hc_labels, labels) > 0.8\nprint("Correct!", round(adjusted_rand_score(hc_labels, labels), 3))'),
            md("""\
## Exercise 2: draw a dendrogram

Take the first 60 farms, `X[:60]`, and compute
`Z = linkage(X[:60], method="ward")`. Draw it with
`dendrogram(Z, truncate_mode="lastp", p=20, leaf_rotation=90)`.

The height at which two branches join is the distance between the groups
being merged. A long vertical jump suggests a natural cut."""),
            code("# Your code here\n"),
            md("""\
## Exercise 3: two crescents

Make `X_moons, y_moons = make_moons(n_samples=300, noise=0.06, random_state=0)`
and scale it. Fit k-means with two clusters, then DBSCAN with
`eps=0.3, min_samples=5`.

Store the k-means labels in `km_moons` and the DBSCAN labels in
`db_moons`. Compare each with the true two crescents using
`adjusted_rand_score`. Which method follows the curved shapes?"""),
            code("# Your code here\n"),
            code('# Check\nassert len(set(db_moons)) - (1 if -1 in db_moons else 0) == 2\nassert list(db_moons).count(-1) < 20\nassert adjusted_rand_score(y_moons, db_moons) > 0.9\nassert adjusted_rand_score(y_moons, db_moons) > adjusted_rand_score(y_moons, km_moons)\nprint("Correct!", round(adjusted_rand_score(y_moons, km_moons), 3), round(adjusted_rand_score(y_moons, db_moons), 3))'),
            md("""\
## Exercise 4: DBSCAN on the farms

Fit DBSCAN to the scaled farm data with a few values of `eps`, such as 0.7,
0.9, 1.2 and 1.5, keeping `min_samples=8`. For each, record the number of
clusters (not counting noise) and the number of noise points in
`dbscan_results`.

What happens to the number of clusters and the noise as `eps` grows? Is
there a setting that finds four useful groups?"""),
            code("# Your code here\n"),
            code('# Check\nassert len(dbscan_results) == 4\nassert all(len(row) == 3 for row in dbscan_results)\nprint("Correct! Lower eps usually means more noise.")'),
        ],
    )


def clustering_project_nb():
    write(
        "clustering.ipynb",
        [
            md(HEADER.format(title="Project: Market segmentation")),
            md(FARM_NOTE + """

## The task

A farmers' cooperative wants to design services for its members. It has the
survey but no segment labels. Your job is to find a small number of useful
segments, describe them, and recommend one service for each.

There is no leaderboard and no single right answer. A good answer is one
that another person can reproduce and act on."""),
            code(_farm_setup("from sklearn.preprocessing import StandardScaler\nfrom sklearn.cluster import KMeans\nfrom sklearn.metrics import silhouette_score, adjusted_rand_score\n")),
            md("""\
## Requirement 1: explore and prepare

Load the data, check its shape and missing values, and summarise each
feature. Then scale the five features into `X`, keeping the scaler in
`scaler`.

Write two or three sentences about which features vary most and which are
skewed."""),
            code("# Your code here\n"),
            md("""\
## Requirement 2: choose k

Fit k-means for `k` from 1 to 8. For each, record the inertia and the
silhouette score. Plot both and choose a value of `k`. Write down why you
chose it, using both the charts and what you know about the cooperative's
needs."""),
            code("# Your code here\n"),
            md("""\
## Requirement 3: fit and profile

Fit your chosen model with `random_state=0` and `n_init=10`. Store the
labels and add them to `farms`. Build a table of mean feature values per
cluster, and a table of cluster sizes. Give every cluster a short name."""),
            code("# Your code here\n"),
            md("""\
## Requirement 4: check stability

Run the same k-means on 80% of the farms, several times with different
random seeds, and compare each run with your full-data labels using
`adjusted_rand_score`. Keep the sampled row indices in `idx`, and compare
`labels[idx]` with the subset run. Also try a different model:
agglomerative clustering or DBSCAN with a sensible `eps`. Which segments
survive?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 5: recommend

For each segment, write one concrete service the cooperative could offer,
and one thing you would want to know before launching it. Use the segment
profile, not just the name."""),
            code("# Your code here\n"),
            md("""\
## Requirement 6: reflect

Double-click this cell and write 4 to 6 sentences. Which k did you choose
and why? Which clusters are most and least convincing? What would you
collect or measure next time to make the segments more useful?

Write here."""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def pca_nb():
    write(
        "pca.ipynb",
        [
            md(HEADER.format(title="Practice: Principal component analysis")),
            md(FARM_NOTE),
            code(_farm_setup("from sklearn.preprocessing import StandardScaler\nfrom sklearn.decomposition import PCA\nfrom sklearn.cluster import KMeans\n")),
            md("""\
## Exercise 1: all the components

Scale the five features into `X`. Fit `PCA()` to `X`, store the fitted object
in `pca`, and the transformed rows in `scores`. Print
`pca.explained_variance_ratio_` and its cumulative sum.

How much of the total variance do the first two components keep?"""),
            code("# Your code here\n"),
            code('# Check\nassert scores.shape == (360, 5)\nassert abs(pca.explained_variance_ratio_.sum() - 1) < 1e-9\nassert pca.explained_variance_ratio_[0] > 0.4\nassert pca.explained_variance_ratio_[:2].sum() > 0.7\nprint("Correct!", pca.explained_variance_ratio_[:2].sum().round(3))'),
            md("""\
## Exercise 2: the scree plot

Plot the explained variance ratio for each component as bars, and the
cumulative sum as a line on the same chart. Add a horizontal line at 0.8.
How many components do you need to pass 80%?"""),
            code("# Your code here\n"),
            md("""\
## Exercise 3: read the loadings

Make a table `loadings` with one row per original feature and one column per
component, from `pca.components_.T`. Look at the first two columns.

Which features push a farm to the right on PC1? Which features pull in
opposite directions on PC2? A loading near zero means the feature barely
contributes to that component."""),
            code("# Your code here\n"),
            code('# Check\nassert loadings.shape == (5, 5)\nassert abs(loadings.loc["plot_ha", "PC1"]) > 0.4\nassert abs(loadings.loc["maize_share", "PC2"]) > 0.4\nprint("Correct!")\nloadings[["PC1", "PC2"]].round(2)'),
            md("""\
## Exercise 4: draw the farms

Make a scatter plot of `scores[:, 0]` against `scores[:, 1]`. Colour each
point by its k-means cluster (fit `KMeans(n_clusters=4, n_init=10,
random_state=0)` first and store the labels in `labels`). Label the axes
"PC1" and "PC2".

Do the four clusters separate in this two-dimensional picture?"""),
            code("# Your code here\n"),
            code('# Check\nassert len(set(labels)) == 4\nassert scores[:, :2].shape == (360, 2)\nprint("Correct!")'),
            md("""\
## Exercise 5: what do you lose?

Fit `PCA(n_components=2)` and reconstruct the scaled data with
`inverse_transform(transform(X))`. Store the mean squared reconstruction
error in `error_2`. Do the same with four components and store it in
`error_4`.

How much worse is the two-component reconstruction? Which farms are worst
represented?"""),
            code("# Your code here\n"),
            code('# Check\nassert error_4 < error_2\nassert error_2 < 1.0\nprint("Correct!", round(error_2, 3), round(error_4, 3))'),
        ],
    )


def tsne_nb():
    write(
        "tsne-and-umap.ipynb",
        [
            md(HEADER.format(title="Practice: Visualising with t-SNE and UMAP")),
            md(FARM_NOTE + """

UMAP is not always installed in Colab. The last exercise shows how to add
it; the rest of the notebook uses scikit-learn's t-SNE."""),
            code(_farm_setup("from sklearn.preprocessing import StandardScaler\nfrom sklearn.cluster import KMeans\nfrom sklearn.decomposition import PCA\nfrom sklearn.manifold import TSNE, trustworthiness\n")),
            md("""\
## Exercise 1: a t-SNE map

Scale the features into `X`, then fit four k-means clusters and store the
labels. Fit `TSNE(n_components=2, perplexity=30, random_state=0,
init="pca")` to `X` and store the two-dimensional result in `embedding`.
Print its shape.

t-SNE is slow on large data, but 360 rows is quick."""),
            code("# Your code here\n"),
            code('# Check\nassert embedding.shape == (360, 2)\nassert len(set(labels)) == 4\nassert trustworthiness(X, embedding, n_neighbors=10) > 0.8\nprint("Correct!", round(trustworthiness(X, embedding, n_neighbors=10), 3))'),
            md("""\
## Exercise 2: draw it

Make a scatter plot of the two t-SNE coordinates, coloured by the k-means
cluster. Add a title that says which perplexity you used. Do the clusters
look separated? Are any points stranded?"""),
            code("# Your code here\n"),
            md("""\
## Exercise 3: perplexity changes the picture

Fit t-SNE again with perplexity 5 and with perplexity 50, storing the
embeddings in `embedding_5` and `embedding_50`. Draw all three maps side by
side. Write two or three sentences about what changes and what stays the
same.

Perplexity is roughly the number of neighbours each point tries to keep
close. Small values focus on tiny local groups; large values pull in more
of the global shape."""),
            code("# Your code here\n"),
            code('# Check\nassert embedding_5.shape == (360, 2)\nassert embedding_50.shape == (360, 2)\nassert not np.allclose(embedding, embedding_50)\nprint("Correct! Different perplexities give different maps.")'),
            md("""\
## Exercise 4: t-SNE beside PCA

Fit `PCA(n_components=2)` to `X`, then draw the PCA scores and the t-SNE
map side by side, coloured the same way. Which one separates the clusters
more clearly? Which one shows the distances between clusters more honestly?"""),
            code("# Your code here\n"),
            md("""\
## Exercise 5: optional UMAP

If you want to try UMAP, run `!pip install umap-learn -q` in a cell, then:

```python
import umap
reducer = umap.UMAP(n_neighbors=15, min_dist=0.1, random_state=0)
umap_embedding = reducer.fit_transform(X)
```

Draw the result beside the t-SNE map. UMAP is often faster and keeps more of
the global structure, but the same warning applies: it is a picture for
exploration, not a measurement."""),
            code("# Your code here\n"),
        ],
    )


def anomaly_nb():
    write(
        "anomaly-detection.ipynb",
        [
            md(HEADER.format(title="Practice: Finding unusual rows")),
            md(DELIVERY_NOTE + """

The file for this lesson has an extra `is_anomaly` column, so you can check
how well each method does. Drop it before fitting: a real anomaly detector
does not get the answers."""),
            code(_delivery_setup("from sklearn.ensemble import IsolationForest\nfrom sklearn.neighbors import LocalOutlierFactor\nfrom sklearn.metrics import precision_score, recall_score\n")),
            md("""\
## Exercise 1: what does normal look like?

Drop `is_anomaly` into a separate Series `truth` (keep it for the checks),
then print the shape of `deliveries`, the number of planted anomalies, and
`deliveries[features].describe().round(1)`.

Which columns have values that look impossible, not just unusual?"""),
            code("features = [c for c in deliveries.columns if c not in ('delivery_id', 'is_anomaly')]\n# Your code here\n"),
            code('# Check\nassert deliveries.shape[0] == 400\nassert int(truth.sum()) == 20\nprint("Correct!")'),
            md("""\
## Exercise 2: a robust z-score

For each feature, work out the median and the median absolute deviation
(MAD). The robust z-score is

`abs(x - median) / (1.4826 * MAD)`

Flag a row if any feature's score is above 3.5. Store the boolean flags in
`z_flags`. Count them, and count how many of the planted anomalies they
catch.

A plain mean and standard deviation are dragged around by the very
outliers you are looking for, which is why we use the median and MAD."""),
            code("# Your code here\n"),
            code('# Check\nassert len(z_flags) == 400\nassert 10 <= int(z_flags.sum()) <= 40\ncaught_z = int((z_flags & truth.astype(bool)).sum())\nassert caught_z >= 12\nprint("Correct!", int(z_flags.sum()), "flagged,", caught_z, "planted caught")'),
            md("""\
## Exercise 3: Isolation Forest

Fit `IsolationForest(n_estimators=300, contamination=0.05, random_state=0)`
to the feature columns. Store the model in `iso`, the anomaly scores in
`scores`, and the flags (`-1` means anomalous) in `iso_flags`.

Count the flags, and how many planted anomalies they catch. Look at the rows
with the lowest scores."""),
            code("# Your code here\n"),
            code('# Check\nassert int((iso_flags == -1).sum()) == 20\ncaught_iso = int(((iso_flags == -1) & truth.astype(bool)).sum())\nassert caught_iso >= 16\nassert np.corrcoef(scores, truth)[0, 1] < 0\nprint("Correct!", caught_iso, "of 20 planted anomalies")'),
            md("""\
## Exercise 4: Local Outlier Factor

Fit `LocalOutlierFactor(n_neighbors=20, contamination=0.05)` and store its
predictions in `lof_flags`. LOF compares each point's local density with its
neighbours' density, so it can catch an odd row hiding inside an otherwise
normal-looking group.

Compare its flags and its catch count with the Isolation Forest's."""),
            code("# Your code here\n"),
            code('# Check\nassert int((lof_flags == -1).sum()) == 20\ncaught_lof = int(((lof_flags == -1) & truth.astype(bool)).sum())\nassert caught_lof >= 10\nprint("Correct!", caught_lof, "of 20 planted anomalies")'),
            md("""\
## Exercise 5: precision and recall

For the Isolation Forest flags, compute precision and recall against
`truth`. Precision is the share of flagged rows that are truly anomalous;
recall is the share of true anomalies that were flagged. Which matters more
if a person can only review 20 deliveries a day?"""),
            code("from sklearn.metrics import precision_score, recall_score\n# Your code here\n"),
            code('# Check\nassert 0.7 <= precision_score(truth, iso_flags == -1) <= 1.0\nassert 0.7 <= recall_score(truth, iso_flags == -1) <= 1.0\nprint("Correct!", round(precision_score(truth, iso_flags == -1), 3), round(recall_score(truth, iso_flags == -1), 3))'),
            md("""\
## Exercise 6: inspect, don't delete

Make a table of the ten rows with the lowest Isolation Forest scores. For
each, write down which feature looks wrong and what you would do: correct a
typing error, ask the buyer to check, or ignore it. A flag is a question,
not a verdict."""),
            code("# Your code here\n"),
        ],
    )


def suspicious_project_nb():
    text, planted = deliveries_csv(with_labels=False, n=600, seed=2026)
    planted_text = ",".join(planted)
    setup = _save_cell({"deliveries.csv": text}, "It saves the practice file and defines score(), the hidden answer key.") + (
        "\nimport numpy as np\nimport pandas as pd\n\n"
        "# The planted anomalies. Only this check knows them: don't peek.\n"
        f'_PLANTED = "{planted_text}"\n\n\n'
        "def score(flagged_ids):\n"
        '    """Compare a list of delivery_id values with the planted anomalies."""\n'
        "    flagged = set(flagged_ids)\n"
        "    planted = set(_PLANTED.split(','))\n"
        '    caught = len(flagged & planted)\n'
        '    false_alarms = len(flagged - planted)\n'
        '    missed = len(planted - flagged)\n'
        '    print(f"Caught {caught} of {len(planted)}; {false_alarms} false alarms; {missed} missed")\n'
        "    return caught, false_alarms, missed\n\n\n"
        'deliveries = pd.read_csv("deliveries.csv")\n'
        'print(len(deliveries), "deliveries loaded")'
    )
    write(
        "suspicious-records.ipynb",
        [
            md(HEADER.format(title="Project: Flag suspicious records")),
            md(DELIVERY_NOTE + """

## The task

A buyer has 600 delivery records. A small number contain recording errors or
unusual events: a bag count that cannot be right, grain that is far too wet,
a price from another year, an impossible distance. Nobody has labelled them.

Build a review list of about 30 deliveries. For each one, explain what looks
wrong and what the buyer should do. You will compare your list with the
planted anomalies at the very end, using `score()`."""),
            code(setup),
            md("""\
## Requirement 1: explore

Check the shape, missing values and summary statistics. Draw a histogram of
each feature. Which values are impossible rather than merely rare? Write a
short note.

Keep the `delivery_id` column out of the feature table: it identifies a row,
it is not a measurement."""),
            code("# Your code here\n"),
            md("""\
## Requirement 2: a robust z-score screen

For each feature, compute the median and the median absolute deviation. Flag
a delivery if any feature has a robust z-score above 3.5. Store a boolean
Series `z_flags` and count the flagged rows.

Try thresholds 3 and 4 as well. What changes?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 3: an Isolation Forest

Fit `IsolationForest(n_estimators=300, contamination=0.05, random_state=0)`.
Store the scores and the flags. Join the flags back to `deliveries` and count
them.

Then fit a second Isolation Forest with `contamination=0.03` and with
`contamination=0.08`. How does the size of the review list change?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 4: a local method

Fit `LocalOutlierFactor(n_neighbors=20, contamination=0.05)` and store its
flags. Compare the deliveries it flags with the Isolation Forest's: how many
appear in both lists? Which rows does only one method catch?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 5: build the review list

Choose about 30 deliveries to review. They can come from one method or from
a combination. Make a table with `delivery_id`, the method that flagged it,
the feature or features that look wrong, and a suggested action.

Use `score(list_of_ids)` only after you have built the list. It tells you how
many planted anomalies you caught, how many false alarms you raised, and how
many you missed."""),
            code("# Your code here\n"),
            md("""\
## Requirement 6: explain the misses

Look at the planted anomalies you missed. Why were they hard? Were they
normal in every single feature, or did the methods disagree? What would you
need—another column, a labelled example, a call to the buyer—to catch them?"""),
            code("# Your code here\n"),
            md("""\
## Requirement 7: recommend

Double-click this cell and write 4 to 6 sentences to the buyer. How many
records should they review, which method produced the list, what kinds of
problems it finds, and what it will miss. Be honest about the false alarms.

Write here."""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def build():
    kmeans_nb()
    choosing_k_nb()
    hierarchical_nb()
    clustering_project_nb()
    pca_nb()
    tsne_nb()
    anomaly_nb()
    suspicious_project_nb()


if __name__ == "__main__":
    build()
