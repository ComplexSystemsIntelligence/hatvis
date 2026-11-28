r"""Alternative representations of a hypergraph.

A hypergraph can be *expanded* into ordinary graphs (clique, star and line
graphs), described by matrices (incidence, adjacency, Laplacians) or by tensors
(uniform hypergraphs). Every representation answers a different question and
loses a different part of the information; Chapter 2 of the book compares them.
"""

from __future__ import annotations

from itertools import combinations, permutations
from math import factorial

import networkx as nx
import numpy as np
import pandas as pd
import scipy.sparse as sp

from .core import Hypergraph

__all__ = [
    "clique_adjacency", "clique_expansion", "star_expansion", "line_graph", "s_line_graph",
    "intersection_matrix", "cooccurrence_matrix", "laplacian", "adjacency_tensor",
    "degree_tensor", "laplacian_tensor", "tensor_apply", "uniform_layers", "simplicial_closure",
    "from_cliques", "from_graph_edges", "to_bipartite_frame",
]


def _diag(x):
    return sp.diags_array(np.asarray(x, dtype=float).ravel())


def clique_adjacency(H: Hypergraph, weighting: str = "count", dense: bool = True):
    r"""Weighted adjacency matrix of the clique expansion (2-section).

    Two vertices are adjacent if they share a hyperedge. The weight of the pair
    :math:`\{i,j\}` is :math:`a_{ij}=\sum_{e\ni i,j} w_e\,c(e)` with

    * ``"count"``: :math:`c(e)=1` (number or total weight of shared hyperedges),
    * ``"size"``: :math:`c(e)=1/|e|` (the normalization of Zhou et al. 2006),
    * ``"pairs"``: :math:`c(e)=1/(|e|-1)`, so that every vertex receives total
      weight :math:`w_e` from each of its hyperedges.

    The incidence pattern (0/1) is used; the diagonal is zero.

    >>> H = Hypergraph([["a", "b", "c"], ["b", "c"]])
    >>> clique_adjacency(H).tolist()
    [[0.0, 1.0, 1.0], [1.0, 0.0, 2.0], [1.0, 2.0, 0.0]]
    """
    B = H.binary_incidence()
    sizes = H.edge_sizes().to_numpy().astype(float)
    if weighting == "count":
        c = np.ones_like(sizes)
    elif weighting == "size":
        c = 1.0 / np.maximum(sizes, 1)
    elif weighting == "pairs":
        c = 1.0 / np.maximum(sizes - 1, 1)
    else:
        raise ValueError("weighting must be 'count', 'size' or 'pairs'")
    A = (B @ _diag(H.weights * c) @ B.T).tocsr()
    A.setdiag(0)
    A.eliminate_zeros()
    return A.toarray() if dense else A


def clique_expansion(H: Hypergraph, weighting: str = "count") -> nx.Graph:
    """Clique expansion as a weighted ``networkx.Graph`` (edge attribute ``weight``).

    Isolated vertices are kept. See :func:`clique_adjacency` for the weightings.
    """
    A = clique_adjacency(H, weighting, dense=False).tocoo()
    G = nx.Graph(name=f"clique expansion of {H.name or 'H'}")
    G.add_nodes_from(H.nodes)
    nodes = H.nodes
    for i, j, a in zip(A.row, A.col, A.data, strict=True):
        if i < j:
            G.add_edge(nodes[i], nodes[j], weight=float(a))
    return G


def star_expansion(H: Hypergraph, edge_suffix: str = "") -> nx.Graph:
    """Star expansion: the bipartite vertex–hyperedge (Levi / König) graph.

    Graph nodes carry ``kind="node"`` or ``kind="edge"`` and ``bipartite=0/1``;
    graph edges carry the incidence value as ``weight``. If a hyperedge label
    coincides with a vertex label, ``edge_suffix`` (default ``"*"`` on clash) is
    appended to the hyperedge label.

    The star expansion is lossless: :func:`hatvis.io.from_bipartite` inverts it.
    """
    clash = set(H.nodes) & set(H.edges)
    suffix = edge_suffix or ("*" if clash else "")
    G = nx.Graph(name=f"star expansion of {H.name or 'H'}")
    for v in H.nodes:
        G.add_node(v, kind="node", bipartite=0)
    for e, w in zip(H.edges, H.weights, strict=True):
        G.add_node(f"{e}{suffix}" if suffix else e, kind="edge", bipartite=1, weight=float(w), label=e)
    C = H.incidence.tocoo()
    nodes, edges = H.nodes, H.edges
    for i, k, val in zip(C.row, C.col, C.data, strict=True):
        ek = f"{edges[k]}{suffix}" if suffix else edges[k]
        G.add_edge(nodes[i], ek, weight=float(val))
    return G


def intersection_matrix(H: Hypergraph) -> np.ndarray:
    r"""Hyperedge intersection sizes :math:`|e\cap f| = (\mathbf{B}^\mathsf{T}\mathbf{B})_{ef}` (diagonal: sizes)."""
    B = H.binary_incidence()
    return (B.T @ B).toarray()


def cooccurrence_matrix(H: Hypergraph) -> np.ndarray:
    r"""Number of shared hyperedges :math:`(\mathbf{B}\mathbf{B}^\mathsf{T})_{ij}` (diagonal: degrees)."""
    B = H.binary_incidence()
    return (B @ B.T).toarray()


def line_graph(H: Hypergraph, s: int = 1, weighted: bool = True) -> nx.Graph:
    r"""The :math:`s`-line graph :math:`L_s(H)` of the hyperedges (Aksoy et al. 2020).

    Its vertices are the hyperedges with :math:`|e|\ge s`; two hyperedges are
    adjacent if they share at least :math:`s` vertices. The edge attribute
    ``weight`` is :math:`|e\cap f|` (``weighted=True``). For :math:`s=1` it is
    the ordinary line graph of the hypergraph.
    """
    if s < 1:
        raise ValueError("s must be a positive integer")
    B = H.binary_incidence()
    M = (B.T @ B).tocoo()
    sizes = H.edge_sizes().to_numpy()
    G = nx.Graph(name=f"{s}-line graph of {H.name or 'H'}", s=s)
    edges = H.edges
    G.add_nodes_from(e for e, sz in zip(edges, sizes, strict=True) if sz >= s)
    for a, b, c in zip(M.row, M.col, M.data, strict=True):
        if a < b and c >= s:
            if weighted:
                G.add_edge(edges[a], edges[b], weight=float(c))
            else:
                G.add_edge(edges[a], edges[b])
    return G


def s_line_graph(H: Hypergraph, s: int = 1, edges: bool = True, weighted: bool = True) -> nx.Graph:
    """:math:`s`-line graph of the hyperedges (``edges=True``) or of the vertices.

    The vertex version is the :math:`s`-line graph of the dual hypergraph: two
    vertices are adjacent if they share at least ``s`` hyperedges.
    """
    return line_graph(H if edges else H.dual(), s=s, weighted=weighted)


def laplacian(H: Hypergraph, kind: str = "normalized", dense: bool = True):
    r"""Hypergraph Laplacian matrices (vertex space, :math:`n\times n`).

    ``kind``

    * ``"normalized"`` (Zhou, Huang and Schölkopf 2006):
      :math:`\mathbf{L}=\mathbf{I}-\mathbf{D}_v^{-1/2}\mathbf{B}\mathbf{W}\mathbf{D}_e^{-1}\mathbf{B}^\mathsf{T}\mathbf{D}_v^{-1/2}`;
    * ``"randomwalk"``: :math:`\mathbf{I}-\mathbf{D}_v^{-1}\mathbf{B}\mathbf{W}\mathbf{D}_e^{-1}\mathbf{B}^\mathsf{T}`;
    * ``"bolla"`` (Bolla 1993): :math:`\mathbf{D}_v-\mathbf{B}\mathbf{W}\mathbf{D}_e^{-1}\mathbf{B}^\mathsf{T}`;
    * ``"clique"`` (Rodríguez 2002): :math:`\mathbf{D}_A-\mathbf{A}` of the clique expansion
      with ``"count"`` weights.

    Here :math:`d_i=\sum_e w_e b_{ie}` and :math:`\delta_e=\sum_i b_{ie}`. Isolated
    vertices get a zero row and column (they form their own component).
    """
    if kind == "clique":
        A = clique_adjacency(H, "count", dense=False)
        L = _diag(np.asarray(A.sum(axis=1)).ravel()) - A
        return L.toarray() if dense else L.tocsr()
    B = H.incidence
    w = H.weights
    de = np.asarray(B.sum(axis=0)).ravel()
    de_inv = np.divide(1.0, de, out=np.zeros_like(de), where=de > 0)
    Theta = B @ _diag(w * de_inv) @ B.T
    dv = np.asarray(B @ w).ravel()
    if kind == "bolla":
        L = _diag(dv) - Theta
    elif kind in ("normalized", "randomwalk"):
        active = _diag((dv > 0).astype(float))
        if kind == "normalized":
            s = np.divide(1.0, np.sqrt(dv), out=np.zeros_like(dv), where=dv > 0)
            L = active - _diag(s) @ Theta @ _diag(s)
        else:
            s = np.divide(1.0, dv, out=np.zeros_like(dv), where=dv > 0)
            L = active - _diag(s) @ Theta
    else:
        raise ValueError("kind must be 'normalized', 'randomwalk', 'bolla' or 'clique'")
    L = sp.csr_array(L)
    return L.toarray() if dense else L


def _uniform_order(H: Hypergraph) -> int:
    if not H.is_uniform():
        raise ValueError("tensor representations require a k-uniform hypergraph (see uniform_layers)")
    return H.rank()


def adjacency_tensor(H: Hypergraph) -> np.ndarray:
    r"""Adjacency tensor of a :math:`k`-uniform hypergraph (Cooper and Dutle 2012).

    :math:`\mathcal{A}_{i_1\dots i_k}=w_e/(k-1)!` if :math:`\{i_1,\dots,i_k\}=e\in E`, zero
    otherwise. The tensor has :math:`n^k` entries, so this function is meant for
    small hypergraphs; :func:`tensor_apply` evaluates :math:`\mathcal{A}\mathbf{x}^{k-1}`
    without forming it.
    """
    k = _uniform_order(H)
    n = H.n_nodes
    if n ** k > 5e7:
        raise MemoryError("tensor too large; use tensor_apply")
    T = np.zeros((n,) * k)
    for (_, mem), w in zip(H, H.weights, strict=True):
        idx = [H.node_index(v) for v in mem]
        for p in permutations(idx):
            T[p] = w / factorial(k - 1)
    return T


def degree_tensor(H: Hypergraph) -> np.ndarray:
    """Diagonal degree tensor :math:`\\mathcal{D}` (``d_i`` on the super-diagonal) of a uniform hypergraph."""
    k = _uniform_order(H)
    n = H.n_nodes
    D = np.zeros((n,) * k)
    for i, d in enumerate(H.degrees(weighted=True).to_numpy()):
        D[(i,) * k] = d
    return D


def laplacian_tensor(H: Hypergraph) -> np.ndarray:
    r"""Laplacian tensor :math:`\mathcal{L}=\mathcal{D}-\mathcal{A}` of a uniform hypergraph (as in HAT)."""
    return degree_tensor(H) - adjacency_tensor(H)


def tensor_apply(H: Hypergraph, x: np.ndarray) -> np.ndarray:
    r"""Tensor–vector product :math:`(\mathcal{A}\mathbf{x}^{k-1})_i=\sum_{e\ni i} w_e\prod_{j\in e\setminus i}x_j`.

    Works for any (also non-uniform) hypergraph and never forms the tensor.
    """
    x = np.asarray(x, dtype=float)
    y = np.zeros(H.n_nodes)
    Bc = H.binary_incidence().tocsc()
    for k in range(H.n_edges):
        rows = Bc.indices[Bc.indptr[k]:Bc.indptr[k + 1]]
        if rows.size < 2:
            continue
        xv = x[rows]
        for a, i in enumerate(rows):
            y[i] += H.weights[k] * np.prod(np.delete(xv, a))
    return y


def uniform_layers(H: Hypergraph) -> dict[int, Hypergraph]:
    """Split a hypergraph into its uniform layers ``{size: sub-hypergraph}`` (a multilayer view)."""
    sizes = H.edge_sizes()
    return {int(k): H.restrict_edges(list(sizes.index[sizes == k])) for k in sorted(sizes.unique())}


def simplicial_closure(H: Hypergraph, max_size: int | None = None) -> Hypergraph:
    """Downward closure: add every non-empty subset of every hyperedge (an abstract simplicial complex).

    Exponential in the hyperedge size; ``max_size`` limits the size of the faces
    that are added. The faces get labels ``"{a,b,...}"`` and ``edge_data["kind"]``
    records whether a face was ``"original"`` or ``"added"``.
    """
    faces: dict[frozenset, str] = {}
    for _e, mem in H:
        faces.setdefault(frozenset(mem), "original")
    if H.rank() > 16:
        raise ValueError("hyperedges with more than 16 vertices make the closure too large")
    for s in list(faces):
        top = len(s) if max_size is None else min(len(s), max_size)
        for r in range(1, top + 1):
            for c in combinations(sorted(s, key=str), r):
                faces.setdefault(frozenset(c), "added")
    labels = ["{" + ",".join(map(str, sorted(f, key=str))) + "}" for f in faces]
    edge_data = pd.DataFrame({"kind": list(faces.values())}, index=labels)
    return Hypergraph(dict(zip(labels, [sorted(f, key=str) for f in faces], strict=True)),
                      nodes=H.nodes, edge_data=edge_data, name=f"closure of {H.name or 'H'}")


def from_cliques(G: nx.Graph, min_size: int = 1, name: str | None = None) -> Hypergraph:
    """Hypergraph of the maximal cliques of a graph (a lossy inverse of the clique expansion)."""
    cliques = [sorted(c, key=str) for c in nx.find_cliques(G) if len(c) >= min_size]
    cliques.sort(key=lambda c: (-len(c), [str(x) for x in c]))
    return Hypergraph(cliques, nodes=list(G.nodes), name=name)


def from_graph_edges(G: nx.Graph, weight: str | None = "weight") -> Hypergraph:
    """A graph as a 2-uniform hypergraph (one hyperedge per graph edge)."""
    edges = [[u, v] for u, v in G.edges()]
    w = [G.edges[u, v].get(weight, 1.0) for u, v in G.edges()] if weight else None
    return Hypergraph(edges, nodes=list(G.nodes), weights=w)


def to_bipartite_frame(H: Hypergraph) -> pd.DataFrame:
    """Incidence list (``node``, ``edge``, ``value``) — the long form of the incidence matrix."""
    C = H.incidence.tocoo()
    return pd.DataFrame({"node": [H.nodes[i] for i in C.row], "edge": [H.edges[k] for k in C.col],
                         "value": C.data})
