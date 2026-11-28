r"""Similarity of vertices, hyperedges and whole hypergraphs.

Vertex similarity is the heart of the HAT-VIS visualization (Czvetkó and
Abonyi 2024): two vertices are similar when they belong to the same hyperedges
with similar incidence values. The similarity of the *strongest chain*
connecting two vertices (transitive similarity) reveals indirect relations, and
:math:`\boldsymbol{\Delta}=\mathbf{1}-\mathbf{S}` is the dissimilarity that the
layout algorithms embed in the plane.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .core import Hypergraph

__all__ = ["vertex_similarity", "edge_similarity", "transitive_closure", "dissimilarity",
           "hypergraph_distance", "pairwise_profile_similarity"]

_MEASURES = ("jaccard", "dice", "overlap", "cosine", "inclusion", "hamming", "count")


def pairwise_profile_similarity(X: np.ndarray, measure: str = "jaccard") -> np.ndarray:
    r"""Similarity between the rows of a non-negative profile matrix ``X``.

    For rows :math:`\mathbf{a},\mathbf{b}` with entries :math:`a_e,b_e\ge0`:

    * ``"jaccard"`` (weighted Jaccard / Ruzicka): :math:`\sum_e\min(a_e,b_e)/\sum_e\max(a_e,b_e)`,
      the classical Jaccard coefficient :math:`|e_a\cap e_b|/|e_a\cup e_b|` for 0/1 rows;
    * ``"dice"``: :math:`2\sum_e\min(a_e,b_e)/(\sum_e a_e+\sum_e b_e)`;
    * ``"overlap"``: :math:`\sum_e\min(a_e,b_e)/\min(\sum_e a_e,\sum_e b_e)`;
    * ``"cosine"``: :math:`\mathbf{a}^\mathsf{T}\mathbf{b}/(\|\mathbf{a}\|\|\mathbf{b}\|)`;
    * ``"inclusion"`` (asymmetric): :math:`\sum_e\min(a_e,b_e)/\sum_e a_e` — how much of
      row *a* is covered by row *b*;
    * ``"hamming"``: one minus the fraction of positions where the 0/1 patterns differ;
    * ``"count"``: :math:`\sum_e\min(a_e,b_e)` (shared hyperedges, not normalized).

    The diagonal is 1 for non-empty rows (0 for empty rows, except ``hamming``).
    """
    X = np.asarray(X, dtype=float)
    if np.any(X < 0):
        raise ValueError("profiles must be non-negative")
    n = X.shape[0]
    if measure == "cosine":
        nrm = np.linalg.norm(X, axis=1)
        S = X @ X.T / np.maximum(np.outer(nrm, nrm), 1e-300)
        S[np.outer(nrm, nrm) == 0] = 0.0
        return np.clip(S, 0, 1)
    if measure == "hamming":
        P = (X > 0).astype(float)
        diff = P @ (1 - P).T + (1 - P) @ P.T
        return 1.0 - diff / max(X.shape[1], 1)
    mn = np.zeros((n, n))
    for i in range(n):  # memory-friendly: one row at a time
        mn[i] = np.minimum(X[i][None, :], X).sum(axis=1)
    tot = X.sum(axis=1)
    if measure == "count":
        return mn
    with np.errstate(divide="ignore", invalid="ignore"):
        if measure == "jaccard":
            mx = tot[:, None] + tot[None, :] - mn
            S = mn / mx
        elif measure == "dice":
            S = 2 * mn / (tot[:, None] + tot[None, :])
        elif measure == "overlap":
            S = mn / np.minimum(tot[:, None], tot[None, :])
        elif measure == "inclusion":
            S = mn / tot[:, None]
        else:
            raise ValueError(f"unknown measure {measure!r}; choose from {_MEASURES}")
    return np.nan_to_num(S, nan=0.0, posinf=0.0)


def vertex_similarity(H: Hypergraph, measure: str = "jaccard", weighted: bool = True,
                      transitive: bool = False, closure: str = "max-product",
                      as_frame: bool = False):
    r"""Vertex similarity matrix :math:`\mathbf{S}` (rows and columns follow ``H.nodes``).

    A vertex is described by its row of the incidence matrix, scaled by the
    hyperedge weights when ``weighted=True`` (profile :math:`a_e=w_e b_{ie}`).
    With the default ``"jaccard"`` measure this is exactly the similarity of
    HAT-VIS: :math:`s_{ik}=\sum_e\min(a_{ie},a_{ke})/\sum_e\max(a_{ie},a_{ke})`.

    ``transitive=True`` replaces :math:`\mathbf{S}` by its transitive closure
    (:func:`transitive_closure`), so that vertices linked through a chain of
    similar vertices are also similar.

    >>> H = Hypergraph.from_incidence([[1, 1, 0], [1, 1, 0], [1, 0, 1], [0, 1, 1], [0, 0, 1]])
    >>> vertex_similarity(H).round(3)[0].tolist()
    [1.0, 1.0, 0.333, 0.333, 0.0]
    >>> vertex_similarity(H, transitive=True).round(3)[0].tolist()
    [1.0, 1.0, 0.333, 0.333, 0.167]
    """
    X = H.incidence.toarray()
    if weighted:
        X = X * H.weights[None, :]
    else:
        X = (X != 0).astype(float)
    S = pairwise_profile_similarity(X, measure)
    if transitive:
        S = transitive_closure(S, closure)
    if as_frame:
        return pd.DataFrame(S, index=H.nodes, columns=H.nodes)
    return S


def edge_similarity(H: Hypergraph, measure: str = "jaccard", transitive: bool = False, **kwargs):
    """Hyperedge similarity matrix: the vertex similarity of the dual hypergraph.

    Hyperedges are compared through their vertex sets (incidence values are used,
    the hyperedge weights are not).
    """
    return vertex_similarity(H.dual(), measure, weighted=kwargs.pop("weighted", False),
                             transitive=transitive, **kwargs)


def transitive_closure(S: np.ndarray, method: str = "max-product") -> np.ndarray:
    r"""Transitive closure of a similarity matrix (strongest-chain similarity).

    ``"max-product"``: :math:`s^\star_{ik}=\max_{P}\prod_{(u,v)\in P}s_{uv}` over all
    chains :math:`P` from :math:`i` to :math:`k` — the similarity of the strongest
    chain, computed by a Floyd–Warshall recursion; this is what the HAT-VIS
    implementation evaluates. ``"max-min"``: the classical fuzzy transitive
    closure, :math:`\max_P\min_{(u,v)\in P}s_{uv}`.

    The result is symmetric if ``S`` is, never smaller than ``S`` and has the same
    diagonal. Complexity :math:`O(n^3)`.
    """
    T = np.array(S, dtype=float, copy=True)
    n = T.shape[0]
    for k in range(n):
        if method == "max-product":
            cand = T[:, k:k + 1] * T[k:k + 1, :]
        elif method == "max-min":
            cand = np.minimum(T[:, k:k + 1], T[k:k + 1, :])
        else:
            raise ValueError("method must be 'max-product' or 'max-min'")
        np.maximum(T, cand, out=T)
    return T


def dissimilarity(H: Hypergraph, measure: str = "jaccard", weighted: bool = True, transitive: bool = True,
                  closure: str = "max-product") -> np.ndarray:
    r"""Dissimilarity matrix :math:`\boldsymbol{\Delta}=\mathbf{1}-\mathbf{S}` used by the similarity layouts.

    The diagonal is set to zero. Defaults reproduce HAT-VIS (weighted Jaccard,
    max-product transitive closure).
    """
    S = vertex_similarity(H, measure, weighted=weighted, transitive=transitive, closure=closure)
    S = np.clip((S + S.T) / 2, 0, 1)
    D = 1.0 - S
    np.fill_diagonal(D, 0.0)
    return D


def hypergraph_distance(H1: Hypergraph, H2: Hypergraph, kind: str = "jaccard") -> float:
    r"""Distance between two hypergraphs.

    ``kind``

    * ``"jaccard"``: :math:`1-|E_1\cap E_2|/|E_1\cup E_2|` on the sets of hyperedges
      (as vertex sets; multiplicities ignored);
    * ``"hamming"``: normalized Hamming distance of the clique-expansion adjacency
      patterns on the union of the vertex sets;
    * ``"spectral"``: Euclidean distance between the sorted spectra of the
      normalized Laplacians, padded to equal length (cf. Surana, Chen and
      Rajapakse 2023);
    * ``"degree"``: :math:`\ell_1` distance of the normalized degree distributions.
    """
    from .representations import clique_adjacency, laplacian
    if kind == "jaccard":
        a, b = set(H1.edge_sets()), set(H2.edge_sets())
        return 1.0 - len(a & b) / len(a | b) if a | b else 0.0
    nodes = list(dict.fromkeys(H1.nodes + H2.nodes))
    G1 = _on_nodes(H1, nodes)
    G2 = _on_nodes(H2, nodes)
    if kind == "hamming":
        A1 = clique_adjacency(G1) > 0
        A2 = clique_adjacency(G2) > 0
        n = len(nodes)
        return float((A1 != A2).sum() / max(n * (n - 1), 1))
    if kind == "spectral":
        e1 = np.sort(np.linalg.eigvalsh(laplacian(G1)))
        e2 = np.sort(np.linalg.eigvalsh(laplacian(G2)))
        return float(np.linalg.norm(e1 - e2))
    if kind == "degree":
        d1 = G1.degrees().to_numpy(float)
        d2 = G2.degrees().to_numpy(float)
        return float(np.abs(d1 / max(d1.sum(), 1) - d2 / max(d2.sum(), 1)).sum())
    raise ValueError("kind must be 'jaccard', 'hamming', 'spectral' or 'degree'")


def _on_nodes(H: Hypergraph, nodes: list) -> Hypergraph:
    return Hypergraph(H.edge_dict(), nodes=nodes, weights=H.weights)
