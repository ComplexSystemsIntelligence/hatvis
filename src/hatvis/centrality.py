r"""Centrality measures for vertices and hyperedges.

* degree-type: (weighted) degree, hyperedge size and strength;
* :math:`s`-walk based (Aksoy et al. 2020): :math:`s`-betweenness,
  :math:`s`-closeness, harmonic :math:`s`-closeness, :math:`s`-eigenvector and
  their averages over :math:`s` (Nagy et al. 2022);
* spectral: clique-expansion eigenvector (CEC), Z- and H-eigenvector
  centralities of uniform hypergraphs (Benson 2019), nonlinear node–edge
  eigenvector centralities (Tudisco and Higham 2021), hypergraph PageRank;
* hyper-coreness (Mancastroppa et al. 2023).
"""

from __future__ import annotations

from collections.abc import Callable

import networkx as nx
import numpy as np
import pandas as pd
import scipy.sparse as sp

from .core import Hypergraph
from .representations import clique_adjacency, line_graph, tensor_apply

__all__ = [
    "degree_centrality", "edge_strength", "s_betweenness", "s_closeness", "s_harmonic_closeness",
    "s_eigenvector", "average_s_centrality", "s_centrality_table", "clique_eigenvector",
    "z_eigenvector", "h_eigenvector", "node_edge_eigenvector", "pagerank", "hypercore_numbers",
    "hypercoreness",
]


def degree_centrality(H: Hypergraph, weighted: bool = False, normalized: bool = True) -> pd.Series:
    """Vertex degree, divided by the number of hyperedges (or the total weight) when ``normalized``."""
    d = H.degrees(weighted=weighted).astype(float)
    if normalized:
        tot = H.weights.sum() if weighted else H.n_edges
        d = d / tot if tot else d
    return d.rename("degree centrality")


def edge_strength(H: Hypergraph, normalized: bool = False) -> pd.Series:
    r"""Strength of a hyperedge: :math:`w_e\sum_{i} b_{ie}` (size for an unweighted hypergraph)."""
    s = pd.Series(np.asarray(H.incidence.sum(axis=0)).ravel() * H.weights, index=H.edges, name="strength")
    return s / s.sum() if normalized and s.sum() else s


def _lg(H, s, edges):
    return line_graph(H if edges else H.dual(), s=s, weighted=True)


def _index(H, edges):
    return H.edges if edges else H.nodes


def s_betweenness(H: Hypergraph, s: int = 1, edges: bool = True, normalized: bool = True) -> pd.Series:
    r"""The :math:`s`-betweenness centrality (Aksoy et al. 2020).

    :math:`BC_s(e)=\sum_{f\ne e\ne g}\sigma^s_{fg}(e)/\sigma^s_{fg}`, the share of
    shortest :math:`s`-walks between other hyperedges that pass through
    :math:`e`; it is the betweenness of :math:`e` in the :math:`s`-line graph.
    ``edges=False`` ranks the vertices (via the dual). Elements with
    :math:`|e|<s` get 0.
    """
    G = _lg(H, s, edges)
    bc = nx.betweenness_centrality(G, normalized=normalized)
    return pd.Series(bc, name=f"{s}-betweenness").reindex(_index(H, edges)).fillna(0.0)


def s_closeness(H: Hypergraph, s: int = 1, edges: bool = True) -> pd.Series:
    r"""The :math:`s`-closeness centrality: reciprocal mean :math:`s`-distance to the reachable elements.

    Computed as networkx closeness on the :math:`s`-line graph (Wasserman–Faust
    scaling for disconnected graphs).
    """
    G = _lg(H, s, edges)
    cc = nx.closeness_centrality(G)
    return pd.Series(cc, name=f"{s}-closeness").reindex(_index(H, edges)).fillna(0.0)


def s_harmonic_closeness(H: Hypergraph, s: int = 1, edges: bool = True) -> pd.Series:
    r"""Harmonic :math:`s`-closeness: :math:`HCC_s(e)=\frac{1}{|E_s|-1}\sum_{f\in E_s, f\ne e} 1/d_s(e,f)`,
    with :math:`E_s=\{e:|e|\ge s\}` (unreachable pairs contribute 0)."""
    G = _lg(H, s, edges)
    n = G.number_of_nodes()
    hc = nx.harmonic_centrality(G)
    out = {k: v / (n - 1) if n > 1 else 0.0 for k, v in hc.items()}
    return pd.Series(out, name=f"harmonic {s}-closeness").reindex(_index(H, edges)).fillna(0.0)


def s_eigenvector(H: Hypergraph, s: int = 1, edges: bool = True, weight: str | None = None) -> pd.Series:
    """The :math:`s`-eigenvector centrality: principal eigenvector of the :math:`s`-line graph."""
    G = _lg(H, s, edges)
    if G.number_of_edges() == 0:
        return pd.Series(0.0, index=_index(H, edges), name=f"{s}-eigenvector")
    A = nx.to_scipy_sparse_array(G, weight=weight, dtype=float)
    x = _perron(A)
    return pd.Series(dict(zip(G.nodes, x, strict=True)), name=f"{s}-eigenvector").reindex(
        _index(H, edges)).fillna(0.0)


def average_s_centrality(H: Hypergraph, func: Callable = s_betweenness, s_max: int = 3, edges: bool = True,
                         **kwargs) -> pd.Series:
    r"""Average of an :math:`s`-centrality over :math:`s=1,\dots,s_{\max}`.

    :math:`\overline{C}_{s_{\max}}(e)=\frac{1}{s_{\max}}\sum_{s=1}^{s_{\max}}C_s(e)`, the averaged
    :math:`s`-betweenness and harmonic :math:`s`-closeness used by Nagy et al.
    (2022) to rank the elements of a manufacturing space.
    """
    vals = [func(H, s=s, edges=edges, **kwargs) for s in range(1, s_max + 1)]
    return (sum(vals) / s_max).rename(f"mean {func.__name__} (s<={s_max})")


def s_centrality_table(H: Hypergraph, s_values=(1, 2, 3), edges: bool = True) -> pd.DataFrame:
    """Table of :math:`s`-betweenness and harmonic :math:`s`-closeness for several :math:`s` values."""
    cols = {}
    for s in s_values:
        cols[f"BC s={s}"] = s_betweenness(H, s, edges)
        cols[f"HCC s={s}"] = s_harmonic_closeness(H, s, edges)
    return pd.DataFrame(cols)


def _perron(A, tol: float = 1e-10, max_iter: int = 2000) -> np.ndarray:
    """Positive principal eigenvector (1-norm) of a non-negative matrix by shifted power iteration."""
    n = A.shape[0]
    x = np.ones(n) / n
    M = sp.csr_array(A) + sp.eye_array(n)  # shift: aperiodic, same eigenvector
    for _ in range(max_iter):
        y = M @ x
        s = y.sum()
        if s == 0:
            return x
        y /= s
        if np.abs(y - x).sum() < tol:
            return y
        x = y
    return x


def clique_eigenvector(H: Hypergraph, weighting: str = "count") -> pd.Series:
    r"""Clique-expansion eigenvector centrality (CEC; Benson 2019): Perron vector of :math:`\mathbf{A}`.

    Normalized to unit 1-norm. On a disconnected hypergraph the shifted power
    iteration concentrates on the dominant component.
    """
    A = clique_adjacency(H, weighting, dense=False)
    return pd.Series(_perron(A), index=H.nodes, name="CEC")


def z_eigenvector(H: Hypergraph, alpha: float = 1.0, tol: float = 1e-10, max_iter: int = 5000) -> pd.Series:
    r"""Z-eigenvector centrality (ZEC) of a uniform hypergraph (Benson 2019).

    Solves :math:`\mathcal{A}\mathbf{x}^{k-1}=\lambda\mathbf{x}`, :math:`\|\mathbf{x}\|_1=1`,
    :math:`\mathbf{x}>0` with the shifted symmetric higher-order power method
    (Kolda and Mayo 2011), :math:`\mathbf{x}\leftarrow(\mathcal{A}\mathbf{x}^{k-1}+\alpha\mathbf{x})/\|\cdot\|_1`.
    Z-eigenvectors need not be unique; the iteration starts from the uniform vector.
    """
    _require_uniform(H)
    x = np.ones(H.n_nodes) / H.n_nodes
    for _ in range(max_iter):
        y = tensor_apply(H, x) + alpha * x
        y /= y.sum()
        if np.abs(y - x).sum() < tol:
            break
        x = y
    return pd.Series(y, index=H.nodes, name="ZEC")


def h_eigenvector(H: Hypergraph, tol: float = 1e-10, max_iter: int = 5000) -> pd.Series:
    r"""H-eigenvector centrality (HEC) of a uniform hypergraph (Benson 2019).

    Solves :math:`\mathcal{A}\mathbf{x}^{k-1}=\lambda\mathbf{x}^{[k-1]}` with the
    Ng–Qi–Zhou iteration :math:`\mathbf{x}\leftarrow(\mathcal{A}\mathbf{x}^{k-1})^{[1/(k-1)]}`,
    which converges to the unique positive eigenvector for a connected
    hypergraph (Perron–Frobenius theory for tensors). A small shift keeps the
    iteration aperiodic.
    """
    k = _require_uniform(H)
    x = np.ones(H.n_nodes) / H.n_nodes
    for _ in range(max_iter):
        y = np.power(tensor_apply(H, x) + 1e-12 + 0.5 * x ** (k - 1), 1.0 / (k - 1))
        y /= y.sum()
        if np.abs(y - x).sum() < tol:
            break
        x = y
    return pd.Series(y, index=H.nodes, name="HEC")


def _require_uniform(H: Hypergraph) -> int:
    if not H.is_uniform():
        raise ValueError("ZEC/HEC are defined for uniform hypergraphs; use uniform_layers or clique_eigenvector")
    return H.rank()


def node_edge_eigenvector(H: Hypergraph, kind: str = "linear", p: float = 10.0, tol: float = 1e-10,
                          max_iter: int = 2000) -> tuple[pd.Series, pd.Series]:
    r"""Node and edge nonlinear eigenvector centralities (Tudisco and Higham 2021).

    Solves the coupled system :math:`\lambda\mathbf{x}=g(\mathbf{B}\mathbf{W}f(\mathbf{y}))`,
    :math:`\mu\mathbf{y}=\psi(\mathbf{B}^\mathsf{T}\varphi(\mathbf{x}))` with positive
    :math:`\mathbf{x}` (vertices) and :math:`\mathbf{y}` (hyperedges), using the
    iteration :math:`\mathbf{x}\leftarrow\sqrt{\mathbf{x}\odot g(\mathbf{B}\mathbf{W}f(\mathbf{y}))}`,
    :math:`\mathbf{y}\leftarrow\sqrt{\mathbf{y}\odot\psi(\mathbf{B}^\mathsf{T}\varphi(\mathbf{x}))}` with
    normalization. ``kind``:

    * ``"linear"``: all maps identity (the HITS-like pair of singular vectors);
    * ``"log-exp"``: :math:`f=g=\mathrm{id}`, :math:`\varphi=\ln`, :math:`\psi=\exp` — a hyperedge is
      important if all its vertices are (geometric mean);
    * ``"max"``: :math:`\varphi(x)=x^p`, :math:`\psi(x)=x^{1/p}` — a hyperedge is as
      important as its most important vertex (``p`` large).

    Returns ``(vertex centrality, edge centrality)``, each with unit 1-norm.
    """
    B = H.binary_incidence()
    W = H.weights
    if kind == "linear":
        phi, psi = (lambda x: x), (lambda x: x)
    elif kind == "log-exp":
        phi, psi = np.log, np.exp
    elif kind == "max":
        phi, psi = (lambda x: np.power(x, p)), (lambda x: np.power(x, 1.0 / p))
    else:
        raise ValueError("kind must be 'linear', 'log-exp' or 'max'")
    x = np.ones(H.n_nodes) / H.n_nodes
    y = np.ones(H.n_edges) / H.n_edges
    for _ in range(max_iter):
        u = np.sqrt(x * (B @ (W * y)))
        if kind == "log-exp":
            sizes = np.maximum(np.asarray(B.sum(axis=0)).ravel(), 1)
            v = np.sqrt(y * psi((B.T @ phi(np.maximum(x, 1e-300))) / sizes))
        else:
            v = np.sqrt(y * psi(B.T @ phi(x)))
        u = u / max(u.sum(), 1e-300)
        v = v / max(v.sum(), 1e-300)
        if np.abs(u - x).sum() + np.abs(v - y).sum() < tol:
            x, y = u, v
            break
        x, y = u, v
    return (pd.Series(x, index=H.nodes, name=f"node centrality ({kind})"),
            pd.Series(y, index=H.edges, name=f"edge centrality ({kind})"))


def pagerank(H: Hypergraph, alpha: float = 0.85, personalization=None, edge_dependent: bool = True,
             tol: float = 1e-12, max_iter: int = 1000) -> pd.Series:
    r"""PageRank of the hypergraph random walk.

    The walker at vertex :math:`u` picks a hyperedge :math:`e\ni u` with
    probability :math:`w_e/d_u` and then a vertex :math:`v\in e` with probability
    :math:`\gamma_e(v)/\sum_{x\in e}\gamma_e(x)` (Zhou et al. 2006). With
    ``edge_dependent=True`` the incidence values act as edge-dependent vertex
    weights :math:`\gamma_e(v)=b_{ve}` (Chitra and Raphael 2019); otherwise the
    second step is uniform. With probability :math:`1-\alpha` the walker teleports.
    """
    from .spectral import transition_matrix
    P = transition_matrix(H, "edge_dependent" if edge_dependent else "zhou")
    n = H.n_nodes
    if personalization is None:
        t = np.ones(n) / n
    else:
        t = pd.Series(personalization).reindex(H.nodes).fillna(0.0).to_numpy(float)
        t = t / t.sum()
    dangling = np.asarray(P.sum(axis=1)).ravel() == 0
    x = t.copy()
    PT = P.T.tocsr()
    for _ in range(max_iter):
        y = alpha * (PT @ x + x[dangling].sum() * t) + (1 - alpha) * t
        if np.abs(y - x).sum() < tol:
            x = y
            break
        x = y
    return pd.Series(x / x.sum(), index=H.nodes, name="PageRank")


def hypercore_numbers(H: Hypergraph, m: int = 2) -> pd.Series:
    r"""Core numbers of the :math:`(k,m)`-hyper-core decomposition (Mancastroppa et al. 2023).

    The :math:`(k,m)`-hyper-core is the maximal sub-hypergraph in which every
    vertex belongs to at least :math:`k` hyperedges that have at least :math:`m`
    vertices *inside the core* (hyperedges shrink as vertices are removed).
    Returns, for each vertex, the largest :math:`k` for which it is in the core.
    """
    edges = [set(mem) for _, mem in H]
    alive = set(H.nodes)
    core = dict.fromkeys(H.nodes, 0)

    def degrees():
        d = dict.fromkeys(alive, 0)
        for e in edges:
            ee = e & alive
            if len(ee) >= m:
                for v in ee:
                    d[v] += 1
        return d

    k = 0
    d = degrees()
    while alive:
        k += 1
        while True:
            low = [v for v in alive if d[v] < k]
            if not low:
                break
            alive.difference_update(low)
            d = degrees()
        for v in alive:
            core[v] = k
    return pd.Series(core, name=f"hyper-core number (m={m})").reindex(H.nodes)


def hypercoreness(H: Hypergraph, m_values=None) -> pd.Series:
    r"""Hyper-coreness :math:`R(i)=\sum_{m}C_m(i)/k_{\max}(m)` (Mancastroppa et al. 2023).

    :math:`C_m(i)` is the :math:`m`-core number of vertex :math:`i`
    (:func:`hypercore_numbers`) and :math:`k_{\max}(m)` its maximum over the
    vertices; the sum runs over :math:`m=2,\dots,|e|_{\max}` by default.
    """
    m_values = range(2, max(H.rank(), 2) + 1) if m_values is None else m_values
    total = pd.Series(0.0, index=H.nodes)
    for m in m_values:
        c = hypercore_numbers(H, m).astype(float)
        if c.max() > 0:
            total += c / c.max()
    return total.rename("hyper-coreness")

