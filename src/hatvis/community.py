r"""Community detection and clustering of hypergraphs.

* hypergraph modularity (strict / all-or-nothing form of Kamiński et al. 2019
  and Chodrow, Veldt and Benson 2021) and the graph modularity of projections;
* a Louvain-type local-moving and aggregation heuristic that maximizes the
  hypergraph modularity directly;
* Louvain on the clique expansion or on the line graph (as in Nagy et al. 2022);
* label propagation on the vertex–hyperedge incidence structure;
* spectral co-clustering of the incidence matrix (simultaneous clusters of
  vertices and hyperedges, Dhillon 2001).
"""

from __future__ import annotations

from collections import defaultdict

import networkx as nx
import numpy as np
import pandas as pd

from .core import Hypergraph
from .representations import clique_expansion, line_graph
from .spectral import _relabel

__all__ = ["modularity", "graph_modularity", "hypergraph_louvain", "louvain", "label_propagation",
           "spectral_coclustering", "partition_sizes", "communities"]


def _as_labels(H: Hypergraph, partition) -> dict:
    if isinstance(partition, pd.Series):
        return partition.to_dict()
    if isinstance(partition, dict):
        return dict(partition)
    if isinstance(partition, (list, tuple)) and partition and isinstance(partition[0], (set, frozenset, list)):
        return {v: c for c, block in enumerate(partition) for v in block}
    return dict(zip(H.nodes, partition, strict=True))


def modularity(H: Hypergraph, partition, resolution: float = 1.0) -> float:
    r"""Strict (all-or-nothing) hypergraph modularity.

    .. math::

        Q=\frac{1}{W}\sum_{k\ge2}\Big[\sum_{e\in E_k}w_e\,[e\subseteq A_{\sigma}]
          -\gamma\,W_k\sum_{c}\Big(\frac{\mathrm{vol}(A_c)}{\mathrm{vol}(V)}\Big)^{k}\Big],

    where a hyperedge counts as internal only if *all* its vertices are in the
    same community, :math:`W_k` is the total weight of the hyperedges of size
    :math:`k`, :math:`W=\sum_k W_k`, :math:`\mathrm{vol}(A)=\sum_{i\in A}d_i` and
    :math:`\gamma` is the resolution. This is the strict modularity of Kamiński
    et al. (2019); the all-or-nothing modularity of Chodrow et al. (2021) has
    the same structure with size-dependent weights. Singletons are ignored.
    """
    lab = _as_labels(H, partition)
    sizes = H.edge_sizes().to_numpy()
    w = H.weights
    keep = sizes >= 2
    if not keep.any():
        return 0.0
    Hb = H.binary_incidence()
    deg = np.asarray(Hb[:, keep] @ w[keep]).ravel()
    vol = deg.sum()
    comm_vol = defaultdict(float)
    for v, d in zip(H.nodes, deg, strict=True):
        comm_vol[lab[v]] += d
    W = w[keep].sum()
    inside = 0.0
    for (_e, mem), sz, we in zip(H, sizes, w, strict=True):
        if sz >= 2 and len({lab[v] for v in mem}) == 1:
            inside += we
    expected = 0.0
    for k in np.unique(sizes[keep]):
        Wk = w[keep & (sizes == k)].sum()
        expected += Wk * sum((cv / vol) ** k for cv in comm_vol.values())
    return float((inside - resolution * expected) / W)


def graph_modularity(H: Hypergraph, partition, projection: str = "clique", weighting: str = "count",
                     resolution: float = 1.0) -> float:
    """Newman–Girvan modularity of a projection (clique expansion of the vertices)."""
    lab = _as_labels(H, partition)
    G = clique_expansion(H, weighting)
    comms = defaultdict(set)
    for v in G.nodes:
        comms[lab[v]].add(v)
    return float(nx.community.modularity(G, list(comms.values()), weight="weight", resolution=resolution))


def _strict_setup(H):
    sizes = H.edge_sizes().to_numpy()
    w = H.weights
    keep = np.where(sizes >= 2)[0]
    Hb = H.binary_incidence().tocsc()
    edges = [(int(sizes[k]), float(w[k]), Hb.indices[Hb.indptr[k]:Hb.indptr[k + 1]]) for k in keep]
    deg = np.zeros(H.n_nodes)
    for _, we, mem in edges:
        deg[mem] += we
    W = sum(we for _, we, _ in edges)
    Wk: dict[int, float] = defaultdict(float)
    for size, we, _ in edges:
        Wk[size] += we
    node_edges = [[] for _ in range(H.n_nodes)]
    for eid, (_, _, mem) in enumerate(edges):
        for v in mem:
            node_edges[v].append(eid)
    return edges, deg, W, dict(Wk), node_edges


def _local_moving(edges, deg, W, Wk, node_edges, comm, resolution, rng):
    vol = deg.sum()
    cvol = defaultdict(float)
    for v, c in enumerate(comm):
        cvol[c] += deg[v]
    ecount = []
    for _, _, mem in edges:
        cnt = defaultdict(int)
        for v in mem:
            cnt[comm[v]] += 1
        ecount.append(cnt)

    def vol_term(a_vol, c_vol, d):
        return sum(Wk[k] * ((a_vol - d) ** k + (c_vol + d) ** k - a_vol ** k - c_vol ** k) / vol ** k for k in Wk)

    moved_any = False
    while True:
        moved = 0
        for v in rng.permutation(len(comm)):
            a = comm[v]
            d = deg[v]
            cand = set()
            for eid in node_edges[v]:
                cand.update(ecount[eid].keys())
            cand.discard(a)
            if not cand:
                continue
            base = -sum(edges[eid][1] for eid in node_edges[v] if ecount[eid].get(a, 0) == edges[eid][0])
            best_gain, best_c = 0.0, a
            for c_ in cand:
                g = base + sum(edges[eid][1] for eid in node_edges[v] if ecount[eid].get(c_, 0) + 1 == edges[eid][0])
                gain = (g - resolution * vol_term(cvol[a], cvol[c_], d)) / W
                if gain > best_gain + 1e-12:
                    best_gain, best_c = gain, c_
            if best_c != a:
                for eid in node_edges[v]:
                    ec = ecount[eid]
                    ec[a] -= 1
                    if ec[a] == 0:
                        del ec[a]
                    ec[best_c] += 1
                cvol[a] -= d
                cvol[best_c] += d
                comm[v] = best_c
                moved += 1
        if moved == 0:
            return comm, moved_any
        moved_any = True


def _greedy_merge(edges, deg, W, Wk, comm, resolution):
    vol = deg.sum()
    merged_any = False
    while True:
        cvol = defaultdict(float)
        for v, c in enumerate(comm):
            cvol[c] += deg[v]
        gain_edges: dict[tuple, float] = defaultdict(float)
        for _, we, mem in edges:
            cs = {comm[v] for v in mem}
            if len(cs) == 2:
                gain_edges[tuple(sorted(cs))] += we
        best, pair = 0.0, None
        for (a, b), ge in gain_edges.items():
            dv = sum(Wk[k] * ((cvol[a] + cvol[b]) ** k - cvol[a] ** k - cvol[b] ** k) / vol ** k for k in Wk)
            gain = (ge - resolution * dv) / W
            if gain > best + 1e-12:
                best, pair = gain, (a, b)
        if pair is None:
            return comm, merged_any
        comm = np.where(comm == pair[1], pair[0], comm)
        merged_any = True


def hypergraph_louvain(H: Hypergraph, resolution: float = 1.0, init: str = "clique", random_state=None,
                       max_rounds: int = 20) -> pd.Series:
    r"""Maximize the strict hypergraph modularity (:func:`modularity`) by local moving and merging.

    Under the strict definition a hyperedge counts as internal only when all
    its vertices are in the same community, so single-vertex moves from a
    singleton start rarely pay off. The heuristic therefore (1) starts from
    the Louvain partition of the clique expansion (``init="clique"``) or from
    singletons (``init="singletons"``), (2) moves single vertices to the
    neighbouring community with the largest exact modularity gain and (3)
    greedily merges pairs of communities as long as :math:`Q` increases
    (the aggregation idea of Blondel et al. 2008 and the CNM-type merging
    considered for hypergraph modularity by Kamiński et al.). Steps 2–3 are
    repeated until nothing changes.
    """
    rng = np.random.default_rng(random_state)
    edges, deg, W, Wk, node_edges = _strict_setup(H)
    if W == 0:
        return pd.Series(np.arange(H.n_nodes), index=H.nodes, name="community")
    if init == "clique":
        comm = louvain(H, weighting="pairs", resolution=resolution,
                       random_state=int(rng.integers(1 << 31))).to_numpy().copy()
    elif init == "singletons":
        comm = np.arange(H.n_nodes)
    else:
        raise ValueError("init must be 'clique' or 'singletons'")
    for _ in range(max_rounds):
        comm, moved = _local_moving(edges, deg, W, Wk, node_edges, comm, resolution, rng)
        comm, merged = _greedy_merge(edges, deg, W, Wk, comm, resolution)
        if not moved and not merged:
            break
    return _relabel(pd.Series(comm, index=H.nodes, name="community"))


def louvain(H: Hypergraph, target: str = "nodes", weighting: str = "count", resolution: float = 1.0,
            s: int = 1, random_state=None) -> pd.Series:
    """Louvain communities of a projection (networkx implementation).

    ``target="nodes"``: communities of the vertices in the clique expansion;
    ``target="edges"``: communities of the hyperedges in the weighted
    :math:`s`-line graph (equivalently, vertex communities of the dual
    hypergraph). Nagy et al. (2022) used both views to find activity-based and
    element-based modules of a manufacturing space.
    """
    if target == "nodes":
        G = clique_expansion(H, weighting)
        labels = H.nodes
    elif target == "edges":
        G = line_graph(H, s=s, weighted=True)
        labels = H.edges
    else:
        raise ValueError("target must be 'nodes' or 'edges'")
    comms = nx.community.louvain_communities(G, weight="weight", resolution=resolution, seed=random_state)
    comms = sorted(comms, key=lambda c: (-len(c), sorted(map(str, c))))
    lab = {v: c for c, block in enumerate(comms) for v in block}
    out = pd.Series([lab.get(x, -1) for x in labels], index=labels, name="community")
    if (out < 0).any():  # elements missing from the projection (e.g. |e| < s): own communities
        nxt = out.max() + 1
        for x in out.index[out < 0]:
            out[x] = nxt
            nxt += 1
    return out.astype(int)


def label_propagation(H: Hypergraph, max_iter: int = 100, random_state=None) -> pd.Series:
    r"""Label propagation through the incidence structure (after Raghavan et al. 2007).

    Each hyperedge adopts the weighted majority label of its vertices, then
    each vertex adopts the weighted majority label of its hyperedges (weights
    :math:`w_e b_{ie}`); ties are broken at random. Iterates until stable.
    """
    rng = np.random.default_rng(random_state)
    B = H.incidence.tocsr()
    Bc = B.tocsc()
    lab = np.arange(H.n_nodes)
    w = H.weights
    for _ in range(max_iter):
        elab = np.empty(H.n_edges, dtype=int)
        for k in range(H.n_edges):
            rows = Bc.indices[Bc.indptr[k]:Bc.indptr[k + 1]]
            vals = Bc.data[Bc.indptr[k]:Bc.indptr[k + 1]]
            elab[k] = _vote(lab[rows], vals, rng) if rows.size else -1
        changed = 0
        for i in rng.permutation(H.n_nodes):
            cols = B.indices[B.indptr[i]:B.indptr[i + 1]]
            if not cols.size:
                continue
            vals = B.data[B.indptr[i]:B.indptr[i + 1]] * w[cols]
            new = _vote(elab[cols], vals, rng)
            if new != lab[i]:
                lab[i] = new
                changed += 1
        if changed == 0:
            break
    return _relabel(pd.Series(lab, index=H.nodes, name="community"))


def _vote(labels, weights, rng) -> int:
    score = defaultdict(float)
    for lb, wt in zip(labels, weights, strict=True):
        score[int(lb)] += float(wt)
    best = max(score.values())
    winners = sorted(k for k, s in score.items() if s >= best - 1e-12)
    return int(winners[0] if len(winners) == 1 else rng.choice(winners))


def spectral_coclustering(H: Hypergraph, n_clusters: int, random_state=None) -> tuple[pd.Series, pd.Series]:
    r"""Simultaneous clustering of vertices and hyperedges (spectral co-clustering, Dhillon 2001).

    Bipartite spectral partitioning of the (weighted) incidence matrix, as
    implemented in scikit-learn. Returns ``(vertex labels, hyperedge labels)``;
    a pair of equal labels defines a bicluster — a block of the incidence
    matrix that the seriated matrix plot can highlight. Empty rows or columns
    receive the label ``-1``.
    """
    from sklearn.cluster import SpectralCoclustering
    X = H.incidence.toarray() * H.weights[None, :]
    rows = np.where(X.sum(axis=1) > 0)[0]
    cols = np.where(X.sum(axis=0) > 0)[0]
    model = SpectralCoclustering(n_clusters=n_clusters, random_state=random_state).fit(X[np.ix_(rows, cols)])
    rl = np.full(H.n_nodes, -1)
    cl = np.full(H.n_edges, -1)
    rl[rows] = model.row_labels_
    cl[cols] = model.column_labels_
    return (pd.Series(rl, index=H.nodes, name="vertex bicluster"),
            pd.Series(cl, index=H.edges, name="hyperedge bicluster"))


def partition_sizes(partition: pd.Series) -> pd.Series:
    """Number of members per community, largest first."""
    return partition.value_counts().sort_values(ascending=False)


def communities(partition: pd.Series) -> list[list]:
    """Partition as a list of member lists (community 0 first)."""
    return [list(partition.index[partition == c]) for c in sorted(partition.unique())]
