"""Notebooks and practice data for Machine Learning > Networks and Graphs.

Three made-up networks, all generated inside the notebooks:

- a stochastic block graph of 90 nodes in three planted groups of 30, for
  communities, link prediction and the GCN lesson;
- a 60-node supply chain (5 depots, 14 wholesalers, 41 retailers), for
  centrality and node classification;
- a 300-account transaction graph with one dense 15-account fraud ring
  planted in it, for the project.

The graph generators use `random.Random` with fixed seeds, so edge counts
are reproducible across library versions. Community and training metrics are
asserted with ranges.
"""

import random

from nbkit import HEADER, code, md, write

IMPORTS = """\
import itertools
import random

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import networkx as nx
"""

SBM_GEN = '''\
def make_sbm_graph(n_per=30, groups=3, p_in=0.22, p_out=0.012, seed=4):
    """90 nodes in three planted groups; dense inside groups, sparse between."""
    rng = random.Random(seed)
    G = nx.Graph()
    labels = {}
    for g in range(groups):
        for i in range(n_per):
            node = g * n_per + i
            G.add_node(node, group=g)
            labels[node] = g
    for a, b in itertools.combinations(G.nodes(), 2):
        p = p_in if labels[a] == labels[b] else p_out
        if rng.random() < p:
            G.add_edge(a, b)
    return G, labels


G, y_true = make_sbm_graph()
edge_list = pd.DataFrame(sorted(G.edges()), columns=["source", "target"])
print(G.number_of_nodes(), "nodes;", G.number_of_edges(), "edges")
nx.draw_circular(G, node_size=40, node_color=[y_true[n] for n in G.nodes()], cmap="tab10")
plt.title("Planted groups (colours are the hidden truth)")
plt.show()'''

SUPPLY_GEN = '''\
def make_supply_graph(seed=6):
    """5 depots -> 14 wholesalers -> 41 retailers, plus wholesaler links."""
    rng = random.Random(seed)
    G = nx.Graph()
    layers = {0: list(range(5)), 1: list(range(5, 19)), 2: list(range(19, 60))}
    for layer, nodes in layers.items():
        for node in nodes:
            G.add_node(node, layer=layer)
    for node in layers[1]:
        for _ in range(rng.randint(1, 2)):
            G.add_edge(node, rng.choice(layers[0]))
    for node in layers[2]:
        for _ in range(rng.randint(1, 3)):
            G.add_edge(node, rng.choice(layers[1]))
    for a, b in itertools.combinations(layers[1], 2):
        if rng.random() < 0.08:
            G.add_edge(a, b)
    return G, layers


G, layers = make_supply_graph()
print(G.number_of_nodes(), "nodes;", G.number_of_edges(), "edges")
pos = nx.spring_layout(G, seed=0)
nx.draw(G, pos, node_size=60, node_color=[G.nodes[n]["layer"] for n in G.nodes()], cmap="tab10")
plt.title("Supply chain (colours are the hidden layers)")
plt.show()'''

FRAUD_GEN = '''\
def make_fraud_graph(n=300, ring_size=15, seed=12):
    """Random accounts plus one dense ring of 15 connected accounts."""
    rng = random.Random(seed)
    G = nx.gnp_random_graph(n, 0.012, seed=seed)
    ring = list(range(n - ring_size, n))
    for a, b in itertools.combinations(ring, 2):
        if rng.random() < 0.85:
            G.add_edge(a, b)
    for a in ring:
        for _ in range(rng.randint(2, 4)):
            G.add_edge(a, rng.randrange(n - ring_size))
    fraud = np.zeros(n, dtype=int)
    fraud[ring] = 1
    return G, fraud, ring


G, is_fraud, RING = make_fraud_graph()
print(G.number_of_nodes(), "accounts;", G.number_of_edges(), "transactions")
nx.draw_circular(G.subgraph(RING), node_size=60)
plt.title("The planted ring alone (you are not told this in the project)")
plt.show()'''

GROUP_NOTE = """\
The practice data is a made-up network of **90 nodes** (think traders, phone
numbers or market stalls) divided into three hidden groups of 30. Links are
dense inside a group and sparse between groups. **Every link is invented.**"""

SUPPLY_NOTE = """\
The practice data is a made-up **supply chain** of 60 nodes: 5 depots supply
14 wholesalers, who supply 41 retailers. A few wholesalers also trade with
each other. **Every link is invented.**"""

FRAUD_NOTE = """\
The practice data is a made-up **transaction network** of 300 accounts.
Most links are ordinary. Hidden somewhere is one small, unusually dense
group of accounts linked to each other far more than chance allows.
**Every account and link is invented.**"""


def _sbm_setup(extra=""):
    return IMPORTS + "\n\n" + SBM_GEN + extra


def _supply_setup(extra=""):
    return IMPORTS + "\n\n" + SUPPLY_GEN + extra


def _fraud_setup():
    planted = ",".join(str(i) for i in range(285, 300))
    return (
        IMPORTS
        + "\n\n"
        + FRAUD_GEN
        + "\n\n# The planted ring. Only the final score in this notebook knows it: don't peek.\n"
        + f'_RING = "{planted}"\n\n\n'
        + "def score(ids):\n"
        + '    """Compare account ids with the planted ring."""\n'
        + "    flagged = set(int(i) for i in ids)\n"
        + "    ring = set(int(i) for i in _RING.split(','))\n"
        + "    caught = len(flagged & ring)\n"
        + "    print(f\"Caught {caught} of {len(ring)}; {len(flagged - ring)} false alarms; {len(ring - flagged)} missed\")\n"
        + "    return caught, len(flagged - ring), len(ring - flagged)\n"
    )


# ---------------------------------------------------------------- notebooks


def representing_nb():
    write(
        "representing-graphs.ipynb",
        [
            md(HEADER.format(title="Practice: Representing graphs")),
            md(GROUP_NOTE),
            code(_sbm_setup()),
            md("""\
## Exercise 1: nodes, edges, degrees

Print the number of nodes and edges. Compute the degree of every node with
`dict(G.degree())`, then the mean, minimum and maximum degree. Store the
degree dict in `degrees`.

How many links does the average node have?"""),
            code("# Your code here\n"),
            code('# Check\nassert G.number_of_nodes() == 90\nassert G.number_of_edges() == 331\nvals = np.array(list(degrees.values()))\nassert 6 < vals.mean() < 9\nprint("Correct! Mean degree:", round(float(vals.mean()), 2))'),
            md("""\
## Exercise 2: the adjacency matrix

Convert `G` to a NumPy adjacency matrix with `nx.to_numpy_array(G)`. Store
it in `A`. Check three things: it is 90 by 90, it is symmetric, and its
entries sum to twice the number of edges (each undirected edge appears
twice)."""),
            code("# Your code here\n"),
            code('# Check\nassert A.shape == (90, 90)\nassert np.allclose(A, A.T)\nassert A.sum() == 2 * G.number_of_edges()\nprint("Correct! Edge sum:", int(A.sum()))'),
            md("""\
## Exercise 3: turn it into a table

`edge_list` in the setup cell holds source and target columns. Add each
node's hidden group to both ends as `group_source` and `group_target`, then
compute the share of edges whose ends share a group:
`(edge_list.group_source == edge_list.group_target).mean()`. Store the
share in `within_share`.

Most edges should be within-group. What share would you expect if groups
did not exist (about a third)?"""),
            code("# Your code here\n"),
            code('# Check\nassert 0.7 < within_share < 0.95\nprint("Correct! Within-group edge share:", round(float(within_share), 3))'),
            md("""\
## Exercise 4: directed and weighted edges

Real transactions have a direction (money flows A → B) and an amount. Build
a tiny weighted directed graph from this table:

| source | target | amount |
| --- | --- | --- |
| 0 | 1 | 500 |
| 1 | 2 | 300 |
| 0 | 2 | 700 |

Use `nx.DiGraph`, add weighted edges, and print each node's in-degree,
out-degree and total weighted in-strength. Store the graph in `D`."""),
            code("# Your code here\n"),
            code('# Check\nassert D.is_directed()\nassert D.in_degree(2) == 2 and D.out_degree(0) == 2\nstrength = sum(data["weight"] for _, _, data in D.in_edges(2, data=True))\nassert strength == 1000\nprint("Correct! Node 2 receives", strength)'),
            md("""\
## Exercise 5: components

Check whether the graph is connected with `nx.is_connected(G)`, and print
the size of the largest connected component. Isolated nodes or fragments
matter in practice: a fraud ring you cannot reach from the main graph is
invisible to main-graph methods."""),
            code("# Your code here\n"),
            code('# Check\nassert nx.is_connected(G)\ncomps = list(nx.connected_components(G))\nassert max(len(c) for c in comps) == 90\nprint("Correct! One component of 90 nodes")'),
        ],
    )


def centrality_nb():
    write(
        "centrality.ipynb",
        [
            md(HEADER.format(title="Practice: Centrality and influence")),
            md(SUPPLY_NOTE),
            code(_supply_setup()),
            md("""\
## Exercise 1: degree centrality by layer

Compute each node's degree. For layers 0 (depots), 1 (wholesalers) and 2
(retailers), print the mean degree. Store the degree dict in `degrees`.

Wholesalers should stand out: they link upward to depots and downward to
retailers."""),
            code("# Your code here\n"),
            code('# Check\nmeans = {lay: float(np.mean([degrees[n] for n in nodes])) for lay, nodes in layers.items()}\nassert means[1] > means[0] > means[2]\nprint("Correct! Mean degrees:", {k: round(v, 1) for k, v in means.items()})'),
            md("""\
## Exercise 2: betweenness — who sits on the bridges?

Compute `nx.betweenness_centrality(G)` and store it in `betweenness`. List
the ten highest nodes with their layers.

Betweenness counts shortest paths through a node. In a supply chain, the
bridges are the wholesalers."""),
            code("# Your code here\n"),
            code('# Check\ntop10 = sorted(betweenness, key=betweenness.get, reverse=True)[:10]\nn_wholesale = sum(1 for n in top10 if G.nodes[n]["layer"] == 1)\nassert n_wholesale >= 7\nprint("Correct! Wholesalers in top 10:", n_wholesale)'),
            md("""\
## Exercise 3: closeness — who is near everyone?

Compute `nx.closeness_centrality(G)` into `closeness`. Print its top five
nodes and layers, and the correlation between closeness and betweenness
(`np.corrcoef` on values ordered by node).

A depot can be close to everyone through wholesalers without sitting on
many shortest paths itself. The two rankings answering different questions
is the point."""),
            code("# Your code here\n"),
            code('# Check\ntop_close = sorted(closeness, key=closeness.get, reverse=True)[:5]\nnodes_sorted = sorted(G.nodes())\ncorr = np.corrcoef([betweenness[n] for n in nodes_sorted], [closeness[n] for n in nodes_sorted])[0, 1]\nassert np.isfinite(corr)\nprint("Correct! Top closeness layers:", [G.nodes[n]["layer"] for n in top_close], "corr:", round(float(corr), 2))'),
            md("""\
## Exercise 4: eigenvector centrality — important neighbours

Compute `nx.eigenvector_centrality(G, max_iter=1000)` into `eigen`. A node
scores highly if it connects to highly scored nodes. Print the top five.

Compare with betweenness: which wholesalers drop out, and why might that
happen? Two sentences in a comment."""),
            code("# Your code here\n"),
            code('# Check\nassert len(eigen) == 60\nassert all(np.isfinite(list(eigen.values())))\nprint("Correct! Top eigenvector node:", max(eigen, key=eigen.get))'),
        ],
    )


def communities_nb():
    write(
        "communities.ipynb",
        [
            md(HEADER.format(title="Practice: Community detection")),
            md(GROUP_NOTE),
            code(_sbm_setup()),
            md("""\
## Exercise 1: greedy modularity communities

Run `nx.community.greedy_modularity_communities(G)` and store the result in
`communities` (a list of sets). Print how many communities it found and
their sizes.

We planted three groups. Does the algorithm agree?"""),
            code("# Your code here\n"),
            code('# Check\nassert len(communities) == 3\nassert min(len(c) for c in communities) > 20\nprint("Correct! Sizes:", sorted(len(c) for c in communities))'),
            md("""\
## Exercise 2: score against the hidden truth

Turn the communities into a label per node (`pred`, indexed by node id).
The setup cell's `y_true` dict holds the planted group per node. Compute
`normalized_mutual_info_score` and `adjusted_rand_score` from scikit-learn
against it, storing them in `nmi` and `ari`.

Both are 1 for a perfect recovery. Cluster numbers are arbitrary — the
metrics know that, which is why we use them instead of accuracy."""),
            code("# Your code here\n"),
            code('# Check\nfrom sklearn.metrics import normalized_mutual_info_score, adjusted_rand_score\nassert nmi > 0.85 and ari > 0.8\nprint("Correct! NMI:", round(float(nmi), 3), "ARI:", round(float(ari), 3))'),
            md("""\
## Exercise 3: modularity

Compute `nx.community.modularity(G, communities)`. Modularity near 1 means
dense inside, sparse between; near 0 means the grouping is no better than
random. Store it in `modularity` and print it."""),
            code("# Your code here\n"),
            code('# Check\nassert modularity > 0.25\nprint("Correct! Modularity:", round(float(modularity), 3))'),
            md("""\
## Exercise 4: label propagation, and a resolution change

Run `nx.community.label_propagation_communities(G)` and score it
the same way (store `lp_nmi`). It shuffles node order internally, so reruns
can differ slightly. Then run greedy modularity with
`resolution=1.5`, which prefers smaller communities, and print how many it
finds now."""),
            code("# Your code here\n"),
            code('# Check\nlp_communities = list(nx.community.label_propagation_communities(G))\nassert 0.3 < lp_nmi <= 1.0\nfine = list(nx.community.greedy_modularity_communities(G, resolution=1.5))\nassert len(fine) >= 2\nprint("Correct! Label propagation NMI:", round(float(lp_nmi), 3), "fine communities:", len(fine))'),
        ],
    )


def trader_groups_project_nb():
    write(
        "find-trader-groups.ipynb",
        [
            md(HEADER.format(title="Project: Find trader groups")),
            md(GROUP_NOTE + """

## The task

A cooperative suspects its 90 traders fall into a few trading circles, but
nobody has them labelled. The links are in the data; the groups are not.
Recover the groups, describe them, and recommend one service per group. A
`score()` helper at the end compares your grouping with the hidden truth —
use it only after you have committed to a grouping."""),
            code(_sbm_setup()
                 + "\n\nfrom sklearn.metrics import normalized_mutual_info_score\n\n\n"
                 + f"def score(groups):\n"
                 + f'    \"\"\"NMI of a list of node sets against the planted groups.\"\"\"\n'
                 + "    pred = np.zeros(90, dtype=int)\n"
                 + "    for k, grp in enumerate(groups):\n"
                 + "        for n in grp:\n"
                 + "            pred[n] = k\n"
                 + "    truth = np.array([y_true[n] for n in range(90)])\n"
                 + "    value = normalized_mutual_info_score(truth, pred)\n"
                 + '    print(f"Groups: {len(groups)}; NMI: {value:.3f}")\n'
                 + "    return value\n"),
            md("""\
## Requirement 1: explore the network

Print nodes, edges, mean degree and the edge list's within-group share is
not available (groups are hidden) — instead report the degree distribution
and the clustering coefficient (`nx.average_clustering`). Plot the graph
with a spring layout. What structure do you expect to find?"""),
            code("# Your code here\n"),
            code('# Check\nassert G.number_of_nodes() == 90\navg_clust = nx.average_clustering(G)\nassert 0.05 < avg_clust < 0.5\nprint("Correct! Average clustering:", round(float(avg_clust), 3))'),
            md("""\
## Requirement 2: two clustering methods

Run greedy modularity communities and label propagation communities.
Store both in variables `greedy_groups` and `lp_groups`. Call
`score()` on each and note which recovers the planted structure better."""),
            code("# Your code here\n"),
            code('# Check\nassert len(greedy_groups) >= 2 and len(lp_groups) >= 2\nprint("Correct! Greedy:", len(greedy_groups), "groups; label propagation:", len(lp_groups))'),
            md("""\
## Requirement 3: stability check

Remove a random 10% of edges (seeded), re-run greedy modularity on the
thinned graph, and compare with your full-data grouping using
`adjusted_rand_score`. Store the labels comparison in `stability_ari`.

Groups that survive missing edges are groups you can act on."""),
            code("# Your code here\n"),
            code('# Check\nassert 0 < stability_ari <= 1.0\nprint("Correct! Stability ARI:", round(float(stability_ari), 3))'),
            md("""\
## Requirement 4: describe each group

For your chosen grouping, print per group: size, mean degree, and internal
density (`nx.density` on the subgraph). Give each group a short name based
on what the network shows — hub-heavy, tight-knit, peripheral."""),
            code("# Your code here\n"),
            code('# Check\nchosen = greedy_groups\nassert len(chosen) >= 2\nfor grp in chosen:\n    assert len(grp) >= 5\nprint("Correct! Describing", len(chosen), "groups")'),
            md("""\
## Requirement 5: recommend

Double-click this cell and write 4 to 6 sentences to the cooperative: how
many groups, how you found them, how stable they are, your final `score()`
result, and one service per group. Be honest that these are statistical
groups, not confirmed social circles.

Write here."""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def node_classification_nb():
    write(
        "node-classification.ipynb",
        [
            md(HEADER.format(title="Practice: Node features and classification")),
            md(SUPPLY_NOTE),
            code(_supply_setup()),
            md("""\
## Exercise 1: features from graph structure

For every node compute:

- degree;
- clustering coefficient;
- betweenness centrality;
- mean degree of its neighbours.

Build a DataFrame `X` indexed by node with those four columns, and a
target Series `y` with each node's hidden layer (0 depot, 1 wholesaler,
2 retailer). Print `X.shape` and the first rows."""),
            code("# Your code here\n"),
            code('# Check\nassert X.shape == (60, 4)\nassert len(y) == 60\nprint("Correct!", X.shape)'),
            md("""\
## Exercise 2: predict the layer

Split nodes stratified by layer (70% train, `random_state=0`). Fit a
RandomForest (`n_estimators=300, random_state=0`) on all four features and
evaluate on the test nodes. Store the accuracy in `test_acc`."""),
            code("# Your code here\n"),
            code('# Check\nassert test_acc > 0.8\nprint("Correct! Test accuracy:", round(float(test_acc), 3))'),
            md("""\
## Exercise 3: degree alone

Refit the forest using only the degree column. Store the accuracy in
`degree_acc`. How much does the full feature set add?"""),
            code("# Your code here\n"),
            code('# Check\nassert degree_acc > 0.6\nprint("Correct! Degree-only accuracy:", round(float(degree_acc), 3))'),
            md("""\
## Exercise 4: which features matter?

Print the forest's feature importances next to the feature names, from the
full model in Exercise 2 (refit it if needed and keep it in `model`).

Then write three sentences as comments: these features were computed from
the whole graph, including test nodes' links. When is that legitimate
(classifying nodes in a network you already have) and when would it leak
(predicting for nodes that do not exist yet)?"""),
            code("# Your code here\n"),
            code('# Check\nassert hasattr(model, "feature_importances_")\nassert abs(model.feature_importances_.sum() - 1) < 1e-6\nprint("Correct!", dict(zip(X.columns, np.round(model.feature_importances_, 2))))'),
        ],
    )


def link_prediction_nb():
    write(
        "link-prediction.ipynb",
        [
            md(HEADER.format(title="Practice: Link prediction")),
            md(GROUP_NOTE),
            code(_sbm_setup()),
            md("""\
## Exercise 1: hide some edges

List all edges, shuffle them with `random.Random(0)`, and hide the first 33
as `hidden`. Build `H` as a copy of `G` without those edges.

From now on, models only see `H`. The hidden edges are the answers."""),
            code("# Your code here\n"),
            code('# Check\nassert len(hidden) == 33\nassert H.number_of_edges() == G.number_of_edges() - 33\nprint("Correct! Hidden", len(hidden), "of", G.number_of_edges())'),
            md("""\
## Exercise 2: common neighbours and friends of friends

Sample 300 non-edges of `H` with `random.Random(1)` as negatives. Score
hidden and negative pairs by their number of common neighbours in `H`
(`nx.common_neighbors`). Compute the ROC AUC (`roc_auc_score` on labels
1 for hidden, 0 for negatives). Store it in `cn_auc`.

A hidden within-group edge should share many neighbours; a random
cross-group pair almost none."""),
            code("# Your code here\n"),
            code('# Check\nfrom sklearn.metrics import roc_auc_score\nassert cn_auc > 0.6\nprint("Correct! Common-neighbours AUC:", round(float(cn_auc), 3))'),
            md("""\
## Exercise 3: three scoring rules

Score the same pairs with `jaccard_coefficient`, `adamic_adar_index` and
`preferential_attachment` from
`networkx.algorithms.link_prediction`. Store the AUCs in a dict `aucs`.

Preferential attachment (product of degrees) ignores shared neighbours
entirely. Where does each rule land?"""),
            code("# Your code here\n"),
            code('# Check\nassert aucs["adamic_adar"] >= aucs["preferential_attachment"]\nassert aucs["jaccard"] > 0.6\nprint("Correct!", {k: round(float(v), 3) for k, v in aucs.items()})'),
            md("""\
## Exercise 4: precision at 20

Score **every** non-edge of `H` with Adamic–Adar, rank them, and take the
top 20. Count how many are hidden edges; store the count in `hits_at_20`.

In a real network these top 20 are "suggested links" — and the precision
tells you how much to trust suggestions."""),
            code("# Your code here\n"),
            code('# Check\nassert 0 <= hits_at_20 <= 20\nprint("Correct! Hidden edges in top 20:", hits_at_20)'),
        ],
    )


def gnn_nb():
    import textwrap

    feature_code = '''
def make_node_features(labels, seed=2):
    """Weak per-node features: a group prototype plus noise, 5 numbers each."""
    rng = np.random.default_rng(seed)
    prototypes = rng.normal(0, 1, (3, 5)) * 1.6
    return prototypes[np.array([labels[n] for n in range(90)])] + rng.normal(0, 1.1, (90, 5))


X_np = make_node_features(y_true).astype("float32")
y_arr = np.array([y_true[n] for n in range(90)])
rng_lab = random.Random(1)
train_idx = []
for g in range(3):
    train_idx += rng_lab.sample([n for n in range(90) if y_arr[n] == g], 10)
test_idx = np.array([n for n in range(90) if n not in set(train_idx)])
print("labelled:", len(train_idx), "unlabelled test:", len(test_idx))
'''
    write(
        "gnns.ipynb",
        [
            md(HEADER.format(title="Practice: Message passing and GNNs")),
            md(GROUP_NOTE + """

Each node also has five made-up features: a group prototype plus noise. Only
30 nodes (10 per group) are labelled. The question: can the graph structure
help classify the other 60?"""),
            code(_sbm_setup()
                 + "\n\nimport torch\nimport torch.nn as nn\n\n"
                 + "torch.manual_seed(0)\n"
                 + feature_code),
            md("""\
## Exercise 1: normalised adjacency

Add self-loops (`A + I`), then symmetrically normalise:
`A_hat = D^-1/2 (A+I) D^-1/2` with `d = row sums`. Convert to a torch tensor
`Ah`. Check it is symmetric and every diagonal entry is positive."""),
            code("# Your code here\n"),
            code('# Check\nassert Ah.shape == (90, 90)\nassert torch.allclose(Ah, Ah.T, atol=1e-5)\nassert bool((Ah.diagonal() > 0).all())\nprint("Correct! Self-loop weights:", round(float(Ah.diagonal().mean()), 3))'),
            md("""\
## Exercise 2: one propagation step helps

Classify with nearest centroids: compute each group's mean feature vector
from the 30 labelled nodes, assign every node to its nearest centroid
(Euclidean). Do it once on raw features (store accuracy in `raw_acc`) and
once after one propagation step `Ah @ X` (store `prop_acc`), both evaluated
on the unlabelled test nodes.

Averaging neighbours pulls each node toward its group's centre — when
neighbours mostly share the label."""),
            code("# Your code here\n"),
            code('# Check\nassert prop_acc > raw_acc\nprint("Correct! Raw:", round(float(raw_acc), 3), "propagated:", round(float(prop_acc), 3))'),
            md("""\
## Exercise 3: a two-layer GCN

Build a small GCN: `Linear(5,16)` → propagate with `Ah` → ReLU →
`Linear(16,3)` → propagate with `Ah`. Train only on the 30 labelled nodes
(full batch, Adam learning rate 0.02, weight decay 0.01, about 250 steps).
Evaluate on the test nodes into `gcn_acc`."""),
            code("# Your code here\n"),
            code('# Check\nassert gcn_acc > 0.9\nprint("Correct! GCN test accuracy:", round(float(gcn_acc), 3))'),
            md("""\
## Exercise 4: an MLP baseline with the same labels

Train a plain MLP (`Linear(5,16)`, ReLU, `Linear(16,3)`) on the same 30
labelled nodes, same optimiser settings, and evaluate into `mlp_acc`.

The gap between the two numbers is what the graph bought you."""),
            code("# Your code here\n"),
            code('# Check\nassert float(gcn_acc) > float(mlp_acc)\nprint("Correct! MLP test accuracy:", round(float(mlp_acc), 3))'),
            md("""\
## Exercise 5: when graphs hurt

Write three sentences as comments: propagation assumes neighbours usually
share the label (**homophily**). Name a network where that fails — neighbours
usually *different* — and say what propagation would do there. Fraudsters
trading with honest merchants is exactly such a case; remember it in the
project."""),
            code("# Your code here\n"),
        ],
    )


def flag_accounts_project_nb():
    write(
        "flag-accounts.ipynb",
        [
            md(HEADER.format(title="Project: Flag suspicious accounts")),
            md(FRAUD_NOTE + """

## The task

A payments team has one transaction network: 300 accounts, 600+ transfers.
Somewhere inside is a small ring of accounts passing money mainly to each
other. Nobody has labelled it. Build a short review list with reasons, then
use `score()` to see what you caught."""),
            code(_fraud_setup()),
            md("""\
## Requirement 1: explore

Print nodes, edges, mean degree and average clustering. Compute degree and
clustering coefficient per node and print the ten accounts with the highest
clustering. What pattern would a fraud ring show?"""),
            code("# Your code here\n"),
            code('# Check\nassert G.number_of_nodes() == 300\nassert G.number_of_edges() > 550\nprint("Correct! Mean degree:", round(float(np.mean([d for _, d in G.degree()])), 2))'),
            md("""\
## Requirement 2: communities and density

Run greedy modularity communities. For each community of size at most 40,
compute its density (`nx.density` of the subgraph). Identify the densest
small community and store its node ids sorted in `community_ids`."""),
            code("# Your code here\n"),
            code('# Check\nassert len(community_ids) >= 10\nsub = G.subgraph(community_ids)\nassert nx.density(sub) > 0.3\nprint("Correct! Densest small community density:", round(float(nx.density(sub)), 2))'),
            md("""\
## Requirement 3: node anomaly ranking

Build per-account features: degree, clustering coefficient, triangle count,
and mean neighbour degree. Fit an `IsolationForest(n_estimators=300,
random_state=0)` and take the 20 most anomalous accounts (lowest decision
function) as `iso_ids`."""),
            code("# Your code here\n"),
            code('# Check\nassert len(iso_ids) == 20\nprint("Correct! Top anomaly ids:", sorted(int(i) for i in iso_ids)[:5], "...")'),
            md("""\
## Requirement 4: build the review list

Choose your review list — the densest community, the Isolation Forest top
20, their union or intersection — and store the account ids in `review_ids`.
Aim for 15 to 30 accounts. Only then call `score(review_ids)` and note the
result."""),
            code("# Your code here\n"),
            code('# Check\nassert 10 <= len(review_ids) <= 35\nprint("Correct! Review list size:", len(review_ids))'),
            md("""\
## Requirement 5: explain and recommend

Double-click this cell and write 4 to 6 sentences to the payments team: how
the list was built, what `score()` reported, who the false alarms likely are
(legitimate tight-knit groups exist), who may have been missed and why (a
ring with looser links), and what you would check before acting.

Write here."""),
            code("# Your code here\n"),
            md("""\
## Before you finish

Choose **Runtime → Restart session and run all** and check everything still
works from top to bottom."""),
        ],
    )


def build():
    representing_nb()
    centrality_nb()
    communities_nb()
    trader_groups_project_nb()
    node_classification_nb()
    link_prediction_nb()
    gnn_nb()
    flag_accounts_project_nb()


if __name__ == "__main__":
    build()
