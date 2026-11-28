r"""Balanced hypergraph partitioning.

Partitioning splits the vertices into :math:`k` blocks of (nearly) equal size
while cutting as few hyperedges as possible. It is the classical model of
VLSI netlist partitioning and of the formation of manufacturing cells, where
a cut hyperedge is an activity whose resources are spread over several cells.
The module implements the Fiduccia–Mattheyses (1982) move-based refinement,
multi-start bisection and recursive bisection; for very large instances use
dedicated tools such as hMETIS or KaHyPar.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .core import Hypergraph
from .spectral import _relabel

__all__ = ["cut_metrics", "normalized_cut", "fm_bisection", "recursive_bisection"]


def _labels(H, partition) -> np.ndarray:
    if isinstance(partition, pd.Series):
        return partition.reindex(H.nodes).to_numpy()
    if isinstance(partition, dict):
        return np.array([partition[v] for v in H.nodes])
    return np.asarray(partition)


def cut_metrics(H: Hypergraph, partition) -> pd.Series:
    r"""Quality of a vertex partition.

    * ``cut`` (cut-net): total weight of hyperedges that touch more than one block;
    * ``km1`` (connectivity − 1): :math:`\sum_e w_e(\lambda_e-1)`, where :math:`\lambda_e`
      is the number of blocks touched by :math:`e`;
    * ``soed``: sum of external degrees, :math:`\sum_{e\,\mathrm{cut}} w_e\lambda_e`;
    * ``imbalance``: largest block size divided by the ideal size, minus one.
    """
    lab = _labels(H, partition)
    Bc = H.binary_incidence().tocsc()
    cut = km1 = soed = 0.0
    for k in range(H.n_edges):
        rows = Bc.indices[Bc.indptr[k]:Bc.indptr[k + 1]]
        lam = len(set(lab[rows])) if rows.size else 0
        w = H.weights[k]
        if lam > 1:
            cut += w
            soed += w * lam
        km1 += w * max(lam - 1, 0)
    sizes = pd.Series(lab).value_counts()
    ideal = len(lab) / len(sizes)
    return pd.Series({"cut": cut, "km1": km1, "soed": soed, "blocks": len(sizes),
                      "imbalance": float(sizes.max() / ideal - 1)})


def normalized_cut(H: Hypergraph, subset) -> float:
    r"""Normalized hypergraph cut of a vertex set :math:`S` (Zhou et al. 2006).

    :math:`\mathrm{Ncut}(S)=\mathrm{vol}\,\partial S\,\big(\tfrac{1}{\mathrm{vol}\,S}+\tfrac{1}{\mathrm{vol}\,S^c}\big)`
    with :math:`\mathrm{vol}\,\partial S=\sum_e w_e\,|e\cap S|\,|e\cap S^c|/|e|`.
    """
    S = set(subset)
    deg = H.degrees(weighted=True)
    volS = deg[[v for v in H.nodes if v in S]].sum()
    volC = deg.sum() - volS
    bd = 0.0
    for (_, mem), w in zip(H, H.weights, strict=True):
        a = sum(v in S for v in mem)
        b = len(mem) - a
        if a and b:
            bd += w * a * b / len(mem)
    if volS == 0 or volC == 0:
        return float("inf")
    return float(bd * (1 / volS + 1 / volC))


def _fm_pass(edges, w, node_edges, side, max_size, rng, slack_size=None):
    """One Fiduccia–Mattheyses pass on a bisection (cut-net metric). Returns the improved side vector."""
    n = len(side)
    cnt = np.zeros((len(edges), 2), dtype=int)
    for k, mem in enumerate(edges):
        for v in mem:
            cnt[k, side[v]] += 1

    def gain(v):
        s, t = side[v], 1 - side[v]
        g = 0.0
        for k in node_edges[v]:
            if len(edges[k]) < 2:
                continue
            if cnt[k, s] == 1:
                g += w[k]
            if cnt[k, t] == 0:
                g -= w[k]
        return g

    gains = np.array([gain(v) for v in range(n)])
    locked = np.zeros(n, dtype=bool)
    sizes = np.bincount(side, minlength=2)
    moves, cum, best_cum, best_len = [], 0.0, 0.0, 0
    for _ in range(n):
        order = np.argsort(-gains + rng.random(n) * 1e-9)
        lim = max_size if slack_size is None else slack_size
        v = next((u for u in order if not locked[u] and sizes[1 - side[u]] + 1 <= lim), None)
        if v is None:
            break
        s, t = side[v], 1 - side[v]
        cum += gains[v]
        locked[v] = True
        for k in node_edges[v]:
            cnt[k, s] -= 1
            cnt[k, t] += 1
        side[v] = t
        sizes[s] -= 1
        sizes[t] += 1
        moves.append(v)
        touched = {u for k in node_edges[v] for u in edges[k]}
        for u in touched:
            if not locked[u]:
                gains[u] = gain(u)
        if cum > best_cum + 1e-12 and sizes.max() <= max_size:
            best_cum, best_len = cum, len(moves)
    for v in moves[best_len:][::-1]:  # roll back to the best prefix
        side[v] = 1 - side[v]
    return side, best_cum


def fm_bisection(H: Hypergraph, imbalance: float = 0.05, n_starts: int = 10, max_passes: int = 20,
                 random_state=None) -> pd.Series:
    r"""Balanced bisection minimizing the cut-net metric (Fiduccia and Mattheyses 1982).

    Each start draws a random balanced bisection and applies FM passes until
    no pass improves the cut; the best of ``n_starts`` runs is returned. A
    block may hold at most :math:`(1+\varepsilon)\lceil n/2\rceil` vertices.
    """
    rng = np.random.default_rng(random_state)
    n = H.n_nodes
    edges = [np.array([H.node_index(v) for v in mem]) for _, mem in H]
    node_edges = [[] for _ in range(n)]
    for k, mem in enumerate(edges):
        for v in mem:
            node_edges[v].append(k)
    w = H.weights
    max_size = int(np.floor((1 + imbalance) * np.ceil(n / 2)))
    slack = max(max_size, int(np.ceil(n / 2)) + 1)  # one extra vertex may be moved temporarily within a pass
    best_side, best_cut = None, np.inf
    for _ in range(n_starts):
        side = np.zeros(n, dtype=int)
        side[rng.permutation(n)[: n // 2]] = 1
        for _ in range(max_passes):
            side, g = _fm_pass(edges, w, node_edges, side, max_size, rng, slack)
            if g <= 1e-12:
                break
        c = cut_metrics(H, side)["cut"]
        if c < best_cut:
            best_cut, best_side = c, side.copy()
    return _relabel(pd.Series(best_side, index=H.nodes, name="block"))


def recursive_bisection(H: Hypergraph, n_blocks: int, imbalance: float = 0.05, random_state=None,
                        **kwargs) -> pd.Series:
    """:math:`k`-way partition by recursive FM bisection (``n_blocks`` a power of two is balanced best)."""
    rng = np.random.default_rng(random_state)
    labels = pd.Series(0, index=H.nodes, name="block")
    blocks = [list(H.nodes)]
    while len(blocks) < n_blocks:
        blocks.sort(key=len, reverse=True)
        big = blocks.pop(0)
        sub = H.restrict_nodes(big).remove_empty_edges()
        part = fm_bisection(sub, imbalance=imbalance, random_state=int(rng.integers(1 << 31)), **kwargs)
        blocks += [list(part.index[part == 0]), list(part.index[part == 1])]
    for b, members in enumerate(blocks):
        labels[members] = b
    return _relabel(labels)
