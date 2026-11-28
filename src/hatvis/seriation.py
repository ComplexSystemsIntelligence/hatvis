r"""Seriation of the incidence matrix.

A well-ordered incidence matrix is one of the most faithful hypergraph
visualizations: every vertex is a row, every hyperedge a column, nothing is
lost, and with a good order groups of vertices that share groups of
hyperedges appear as dense blocks (biclusters). The iterative scheme of the
HAT-VIS scripts, used also by Nagy et al. (2022) for manufacturing spaces,
moves every row to the mean position of its co-occurring rows; it is a form of
*reciprocal averaging*, whose fixed point is the first axis of
correspondence analysis (Hill 1974).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import leaves_list, linkage, optimal_leaf_ordering
from scipy.spatial.distance import pdist

from .core import Hypergraph

__all__ = ["barycentric_order", "correspondence_order", "hierarchical_order", "seriate", "seriation_quality",
           "bicluster_blocks"]


def _rank(order: np.ndarray) -> np.ndarray:
    r = np.empty_like(order)
    r[order] = np.arange(order.size)
    return r


def barycentric_order(X: np.ndarray, n_iter: int = 10, axis: int = 0) -> np.ndarray:
    r"""Iterative barycentric order of the rows (``axis=0``) or columns (``axis=1``) of a matrix.

    With the co-occurrence matrix :math:`\mathbf{C}=\mathbf{X}\mathbf{X}^\mathsf{T}` and the
    current rank vector :math:`\mathbf{x}`, every row gets the position
    :math:`b_i=\sum_n c_{in}x_n/\sum_n c_{in}` and the rows are re-ranked by
    :math:`b`. This is the sorting step of the HAT-VIS scripts (ten iterations
    by default); it stops early when the order no longer changes. Empty rows
    are moved to the end.
    """
    X = np.asarray(X, dtype=float)
    if axis == 1:
        X = X.T
    C = X @ X.T
    tot = C.sum(axis=1)
    order = np.arange(X.shape[0])
    x = _rank(order).astype(float)
    for _ in range(n_iter):
        with np.errstate(invalid="ignore", divide="ignore"):
            b = np.where(tot > 0, C @ x / tot, np.inf)
        new = np.argsort(b, kind="stable")
        if np.array_equal(new, order):
            break
        order = new
        x = _rank(order).astype(float)
    return order


def correspondence_order(X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    r"""Row and column orders from the first axis of correspondence analysis.

    The scores are the first non-trivial singular vectors of
    :math:`\mathbf{D}_r^{-1/2}(\mathbf{P}-\mathbf{r}\mathbf{c}^\mathsf{T})\mathbf{D}_c^{-1/2}`,
    :math:`\mathbf{P}=\mathbf{X}/\sum X`, rescaled by :math:`\mathbf{D}^{-1/2}`. This is the
    spectral relaxation of the seriation problem and the limit of reciprocal
    averaging. Empty rows and columns go to the end.
    """
    X = np.asarray(X, dtype=float)
    tot = X.sum()
    if tot == 0:
        return np.arange(X.shape[0]), np.arange(X.shape[1])
    P = X / tot
    r = P.sum(axis=1)
    c = P.sum(axis=0)
    rs = np.divide(1.0, np.sqrt(r), out=np.zeros_like(r), where=r > 0)
    cs = np.divide(1.0, np.sqrt(c), out=np.zeros_like(c), where=c > 0)
    S = rs[:, None] * (P - np.outer(r, c)) * cs[None, :]
    U, s, Vt = np.linalg.svd(S, full_matrices=False)
    row_score = np.where(r > 0, U[:, 0] * rs, np.inf)
    col_score = np.where(c > 0, Vt[0] * cs, np.inf)
    return np.argsort(row_score, kind="stable"), np.argsort(col_score, kind="stable")


def hierarchical_order(X: np.ndarray, metric: str = "jaccard", method: str = "average", axis: int = 0,
                       optimal: bool = True) -> np.ndarray:
    """Leaf order of a hierarchical clustering of the rows (or columns), optionally with optimal leaf ordering.

    For 0/1 data the Jaccard distance is used by default; real-valued data use
    ``metric="braycurtis"`` (a weighted Jaccard-type distance) when ``metric="jaccard"``.
    """
    X = np.asarray(X, dtype=float)
    if axis == 1:
        X = X.T
    if X.shape[0] < 3:
        return np.arange(X.shape[0])
    binary = np.all((X == 0) | (X == 1))
    met = metric if (binary or metric != "jaccard") else "braycurtis"
    data = X > 0 if (met == "jaccard") else X
    d = np.nan_to_num(pdist(data, metric=met), nan=1.0)
    Z = linkage(d, method=method)
    if optimal:
        Z = optimal_leaf_ordering(Z, d)
    return leaves_list(Z)


def seriate(H: Hypergraph, method: str = "barycentric", weighted: bool = True, n_iter: int = 10
            ) -> tuple[list, list]:
    """Row (vertex) and column (hyperedge) orders of the incidence matrix.

    ``method``: ``"barycentric"`` (HAT-VIS iteration), ``"correspondence"``
    (spectral / CA), ``"hierarchical"`` (optimal leaf ordering) or ``"none"``.
    Returns two label lists.
    """
    X = H.incidence.toarray()
    if weighted:
        X = X * H.weights[None, :]
    if method == "none":
        r, c = np.arange(H.n_nodes), np.arange(H.n_edges)
    elif method == "barycentric":
        r = barycentric_order(X, n_iter, axis=0)
        c = barycentric_order(X, n_iter, axis=1)
    elif method == "correspondence":
        r, c = correspondence_order(X)
    elif method == "hierarchical":
        r = hierarchical_order(X, axis=0)
        c = hierarchical_order(X, axis=1)
    else:
        raise ValueError("unknown seriation method")
    return [H.nodes[i] for i in r], [H.edges[k] for k in c]


def seriation_quality(H: Hypergraph, rows=None, cols=None) -> pd.Series:
    r"""Compactness of an ordered incidence matrix.

    * ``moore stress`` – :math:`\sum_{i,k}\big[(x_{ik}-x_{i+1,k})^2+(x_{ik}-x_{i,k+1})^2\big]`
      on the 0/1 pattern (lower is better; Niermann 2005);
    * ``bond energy`` – :math:`\sum_{i,k}x_{ik}(x_{i+1,k}+x_{i,k+1})` (higher is better;
      McCormick, Schweitzer and White 1972).
    """
    rows = H.nodes if rows is None else rows
    cols = H.edges if cols is None else cols
    X = H.to_dataframe(weighted=False).loc[rows, cols].to_numpy()
    dv = np.diff(X, axis=0)
    dh = np.diff(X, axis=1)
    moore = float((dv ** 2).sum() + (dh ** 2).sum())
    bond = float((X[:-1] * X[1:]).sum() + (X[:, :-1] * X[:, 1:]).sum())
    return pd.Series({"moore stress": moore, "bond energy": bond})


def bicluster_blocks(H: Hypergraph, n_clusters: int, random_state=None, min_density: float = 0.5) -> list[dict]:
    """Biclusters of the incidence matrix by spectral co-clustering.

    Returns a list of ``{"nodes", "edges", "density"}`` dictionaries, the
    densest first; blocks with density below ``min_density`` are dropped.
    Use with :func:`hatvis.plotting.plot_incidence` to highlight them.
    """
    from .community import spectral_coclustering
    rl, cl = spectral_coclustering(H, n_clusters, random_state=random_state)
    Xb = H.to_dataframe(weighted=False)
    out = []
    for k in range(n_clusters):
        nodes = list(rl.index[rl == k])
        edges = list(cl.index[cl == k])
        if not nodes or not edges:
            continue
        dens = float(Xb.loc[nodes, edges].to_numpy().mean())
        if dens >= min_density:
            out.append({"nodes": nodes, "edges": edges, "density": dens})
    return sorted(out, key=lambda b: -b["density"])
