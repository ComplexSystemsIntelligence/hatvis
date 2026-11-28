"""Core data structures: :class:`Hypergraph`, :class:`DirectedHypergraph` and
:class:`TemporalHypergraph`.

A hypergraph :math:`H=(V,E,w)` is stored through its incidence matrix
:math:`\\mathbf{B}\\in\\mathbb{R}^{n\\times m}` (rows: vertices, columns:
hyperedges), the hyperedge weights :math:`w_e` and two attribute tables.
"""

from __future__ import annotations

from collections.abc import Hashable, Iterable, Mapping, Sequence
from typing import Any

import numpy as np
import pandas as pd
import scipy.sparse as sp

__all__ = ["Hypergraph", "DirectedHypergraph", "TemporalHypergraph"]


def _unique_labels(labels: Sequence[Hashable], kind: str) -> list:
    labels = list(labels)
    if len(set(labels)) != len(labels):
        seen, dup = set(), []
        for x in labels:
            if x in seen:
                dup.append(x)
            seen.add(x)
        raise ValueError(f"{kind} labels must be unique; duplicated: {dup[:5]}")
    return labels


def _as_frame(data, index: list) -> pd.DataFrame:
    if data is None:
        return pd.DataFrame(index=pd.Index(index, dtype=object))
    df = pd.DataFrame(data).copy()
    if len(df) == len(index) and not set(index).issubset(set(df.index)):
        df.index = pd.Index(index, dtype=object)
    return df.reindex(pd.Index(index, dtype=object))


class Hypergraph:
    r"""Undirected (multi-, weighted, fuzzy) hypergraph.

    Parameters
    ----------
    edges : iterable or mapping, optional
        Hyperedges. Accepted forms:

        * a list of iterables of vertex labels (``[["a", "b"], ["b", "c", "d"]]``),
          hyperedges are labelled ``e0, e1, ...`` unless ``edge_labels`` is given;
        * a mapping ``label -> iterable`` (``{"E1": ["a", "b"]}``);
        * a mapping ``label -> {vertex: value}`` for real-valued (weighted or
          fuzzy) incidence values :math:`b_{ie}`.
    nodes : sequence, optional
        Vertex labels and their order. Vertices that occur in ``edges`` but not
        in ``nodes`` are appended in order of appearance; vertices listed here
        but not in any hyperedge become isolated vertices.
    weights : array-like or mapping, optional
        Hyperedge weights :math:`w_e` (default 1).
    edge_labels : sequence, optional
        Labels of the hyperedges when ``edges`` is a list.
    node_data, edge_data : DataFrame or dict, optional
        Attribute tables indexed by the vertex / hyperedge labels.
    name : str, optional
        A name used in plots and reports.

    Examples
    --------
    >>> H = Hypergraph([["v1", "v2", "v3"], ["v1", "v2", "v4"], ["v3", "v5"]])
    >>> H
    Hypergraph(name=None, n_nodes=5, n_edges=3)
    >>> H.edge_sizes().tolist()
    [3, 3, 2]
    >>> H.degrees().to_dict()
    {'v1': 2, 'v2': 2, 'v3': 2, 'v4': 1, 'v5': 1}
    """

    def __init__(
        self,
        edges: Iterable | Mapping | None = None,
        *,
        nodes: Sequence[Hashable] | None = None,
        weights=None,
        edge_labels: Sequence[Hashable] | None = None,
        node_data=None,
        edge_data=None,
        name: str | None = None,
    ):
        edges = [] if edges is None else edges
        if isinstance(edges, Mapping):
            labels = list(edges.keys())
            members = list(edges.values())
        else:
            members = list(edges)
            labels = list(edge_labels) if edge_labels is not None else [f"e{k}" for k in range(len(members))]
            if len(labels) != len(members):
                raise ValueError("edge_labels must have one label per hyperedge")
        labels = _unique_labels(labels, "edge")

        node_list: list = list(nodes) if nodes is not None else []
        index: dict = {v: k for k, v in enumerate(node_list)}
        if len(index) != len(node_list):
            raise ValueError("node labels must be unique")
        rows, cols, vals = [], [], []
        for e, mem in enumerate(members):
            if isinstance(mem, Mapping):
                items = list(mem.items())
            else:
                if isinstance(mem, (str, bytes)):
                    raise TypeError("a hyperedge must be an iterable of vertex labels, not a string")
                items = [(v, 1.0) for v in dict.fromkeys(mem)]  # keeps order, removes repeats
            for v, val in items:
                if v not in index:
                    index[v] = len(node_list)
                    node_list.append(v)
                if val != 0:
                    rows.append(index[v])
                    cols.append(e)
                    vals.append(float(val))
        B = sp.csr_array((vals, (rows, cols)), shape=(len(node_list), len(labels)), dtype=float)
        self._init_from_parts(B, node_list, labels, weights, node_data, edge_data, name)

    # ------------------------------------------------------------------ init
    def _init_from_parts(self, B, nodes, edges, weights, node_data, edge_data, name):
        B = sp.csr_array(B, dtype=float)
        B.sum_duplicates()
        B.eliminate_zeros()
        self._B = B
        self._nodes = _unique_labels(nodes, "node")
        self._edges = _unique_labels(edges, "edge")
        if B.shape != (len(self._nodes), len(self._edges)):
            raise ValueError("incidence shape does not match the labels")
        self._node_index = {v: i for i, v in enumerate(self._nodes)}
        self._edge_index = {e: k for k, e in enumerate(self._edges)}
        if weights is None:
            w = np.ones(len(self._edges))
        elif isinstance(weights, Mapping):
            w = np.array([float(weights.get(e, 1.0)) for e in self._edges])
        elif isinstance(weights, pd.Series):
            w = weights.reindex(self._edges).fillna(1.0).to_numpy(dtype=float)
        else:
            w = np.asarray(weights, dtype=float).ravel()
            if w.size == 1 and len(self._edges) != 1:
                w = np.full(len(self._edges), float(w[0]))
        if w.shape != (len(self._edges),):
            raise ValueError("weights must have one value per hyperedge")
        self._w = w
        self.node_data = _as_frame(node_data, self._nodes)
        self.edge_data = _as_frame(edge_data, self._edges)
        self.name = name

    @classmethod
    def from_incidence(cls, B, nodes=None, edges=None, weights=None, node_data=None, edge_data=None, name=None):
        """Build a hypergraph from an incidence matrix (vertices in rows).

        ``B`` may be a NumPy array, a SciPy sparse matrix or a ``DataFrame``
        (its index and columns are used as labels). Non-zero entries are the
        incidence values :math:`b_{ie}` (weights or fuzzy memberships).

        >>> H = Hypergraph.from_incidence([[1, 1, 0], [1, 1, 0], [1, 0, 1], [0, 1, 1], [0, 0, 1]])
        >>> H.edge_dict()
        {'e0': ('v0', 'v1', 'v2'), 'e1': ('v0', 'v1', 'v3'), 'e2': ('v2', 'v3', 'v4')}
        """
        if isinstance(B, pd.DataFrame):
            nodes = list(B.index) if nodes is None else nodes
            edges = list(B.columns) if edges is None else edges
            B = B.fillna(0).to_numpy(dtype=float)
        B = sp.csr_array(B, dtype=float) if sp.issparse(B) else sp.csr_array(np.asarray(B, dtype=float))
        n, m = B.shape
        nodes = [f"v{i}" for i in range(n)] if nodes is None else list(nodes)
        edges = [f"e{k}" for k in range(m)] if edges is None else list(edges)
        H = cls.__new__(cls)
        H._init_from_parts(B, nodes, edges, weights, node_data, edge_data, name)
        return H

    @classmethod
    def from_dataframe(cls, df: pd.DataFrame, node_col: str, edge_col: str, value_col: str | None = None,
                       weights=None, name=None):
        """Build a hypergraph from an incidence list (one row per vertex–hyperedge pair).

        >>> df = pd.DataFrame({"actor": ["O1", "R1", "O1"], "task": ["E1", "E1", "E2"]})
        >>> Hypergraph.from_dataframe(df, "actor", "task").edge_dict()
        {'E1': ('O1', 'R1'), 'E2': ('O1',)}
        """
        nodes = list(dict.fromkeys(df[node_col]))
        edges = list(dict.fromkeys(df[edge_col]))
        ni = {v: i for i, v in enumerate(nodes)}
        ei = {e: k for k, e in enumerate(edges)}
        vals = df[value_col].to_numpy(dtype=float) if value_col else np.ones(len(df))
        B = sp.csr_array((vals, (df[node_col].map(ni).to_numpy(), df[edge_col].map(ei).to_numpy())),
                         shape=(len(nodes), len(edges)))
        return cls.from_incidence(B, nodes, edges, weights=weights, name=name)

    # ------------------------------------------------------------ properties
    @property
    def incidence(self) -> sp.csr_array:
        """Incidence matrix :math:`\\mathbf{B}` (sparse, vertices x hyperedges)."""
        return self._B

    @property
    def nodes(self) -> list:
        """Vertex labels (row order of the incidence matrix)."""
        return list(self._nodes)

    @property
    def edges(self) -> list:
        """Hyperedge labels (column order of the incidence matrix)."""
        return list(self._edges)

    @property
    def weights(self) -> np.ndarray:
        """Hyperedge weights :math:`w_e`."""
        return self._w.copy()

    @property
    def n_nodes(self) -> int:
        return len(self._nodes)

    @property
    def n_edges(self) -> int:
        return len(self._edges)

    @property
    def shape(self) -> tuple[int, int]:
        return (self.n_nodes, self.n_edges)

    def node_index(self, v) -> int:
        """Row index of vertex ``v``."""
        return self._node_index[v]

    def edge_index(self, e) -> int:
        """Column index of hyperedge ``e``."""
        return self._edge_index[e]

    @property
    def is_weighted(self) -> bool:
        """True if the hyperedge weights or the incidence values are not all 1."""
        return bool(np.any(self._w != 1.0) or np.any(self._B.data != 1.0))

    # --------------------------------------------------------------- access
    def members(self, e) -> tuple:
        """Vertices of hyperedge ``e`` (in vertex order)."""
        k = self._edge_index[e]
        col = self._B[:, [k]].tocoo()
        return tuple(self._nodes[i] for i in np.sort(col.row))

    def memberships(self, v) -> tuple:
        """Hyperedges that contain vertex ``v``."""
        i = self._node_index[v]
        row = self._B[[i], :].tocoo()
        return tuple(self._edges[k] for k in np.sort(row.col))

    def edge_dict(self) -> dict:
        """Mapping ``edge label -> tuple of vertex labels``."""
        Bc = self._B.tocsc()
        out = {}
        for k, e in enumerate(self._edges):
            rows = np.sort(Bc.indices[Bc.indptr[k]:Bc.indptr[k + 1]])
            out[e] = tuple(self._nodes[i] for i in rows)
        return out

    def node_dict(self) -> dict:
        """Mapping ``vertex label -> tuple of hyperedge labels`` (the dual view)."""
        B = self._B
        out = {}
        for i, v in enumerate(self._nodes):
            cols = np.sort(B.indices[B.indptr[i]:B.indptr[i + 1]])
            out[v] = tuple(self._edges[k] for k in cols)
        return out

    def edge_sets(self) -> list[frozenset]:
        """Hyperedges as frozensets of vertex labels (column order)."""
        return [frozenset(m) for m in self.edge_dict().values()]

    def __iter__(self):
        return iter(self.edge_dict().items())

    def __len__(self) -> int:
        return self.n_edges

    def __contains__(self, item) -> bool:
        return item in self._edge_index

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name!r}, n_nodes={self.n_nodes}, n_edges={self.n_edges})"

    def __eq__(self, other) -> bool:
        if not isinstance(other, Hypergraph):
            return NotImplemented
        if set(self._nodes) != set(other._nodes) or set(self._edges) != set(other._edges):
            return False
        o = other.restrict_nodes(self._nodes).restrict_edges(self._edges)
        return bool((abs(self._B - o._B)).sum() < 1e-12 and np.allclose(self._w, o._w))

    __hash__ = None

    # -------------------------------------------------------- basic numbers
    def binary_incidence(self) -> sp.csr_array:
        """0/1 incidence pattern :math:`[b_{ie}>0]`."""
        B = self._B.copy()
        B.data = (B.data != 0).astype(float)
        return B

    def incidence_matrix(self, weighted: bool = True, dense: bool = True):
        """Incidence matrix as dense array (default) or sparse array.

        ``weighted=False`` returns the 0/1 pattern.
        """
        B = self._B if weighted else self.binary_incidence()
        return B.toarray() if dense else B.copy()

    def to_dataframe(self, weighted: bool = True) -> pd.DataFrame:
        """Incidence matrix as a labelled ``DataFrame`` (vertices x hyperedges)."""
        return pd.DataFrame(self.incidence_matrix(weighted), index=self._nodes, columns=self._edges)

    def edge_sizes(self) -> pd.Series:
        """Hyperedge sizes :math:`|e|`."""
        Bb = self.binary_incidence()
        return pd.Series(np.asarray(Bb.sum(axis=0)).ravel().astype(int), index=self._edges, name="size")

    def degrees(self, weighted: bool = False) -> pd.Series:
        r"""Vertex degrees.

        ``weighted=False``: number of hyperedges containing the vertex,
        :math:`d(v)=|\{e: v\in e\}|`; ``weighted=True``: :math:`d_i=\sum_e w_e b_{ie}`.
        """
        if weighted:
            d = self._B @ self._w
            return pd.Series(np.asarray(d).ravel(), index=self._nodes, name="weighted degree")
        d = np.asarray(self.binary_incidence().sum(axis=1)).ravel().astype(int)
        return pd.Series(d, index=self._nodes, name="degree")

    def rank(self) -> int:
        """Largest hyperedge size."""
        return int(self.edge_sizes().max()) if self.n_edges else 0

    def corank(self) -> int:
        """Smallest hyperedge size."""
        return int(self.edge_sizes().min()) if self.n_edges else 0

    def is_uniform(self) -> bool:
        """True if all hyperedges have the same size (a *k*-uniform hypergraph)."""
        return self.n_edges == 0 or self.rank() == self.corank()

    def isolated_nodes(self) -> list:
        """Vertices that belong to no hyperedge."""
        d = self.degrees()
        return list(d.index[d == 0])

    def summary(self) -> pd.Series:
        """Basic statistics as a ``Series``."""
        sizes = self.edge_sizes()
        deg = self.degrees()
        n, m = self.shape
        nnz = int(self.binary_incidence().sum())
        return pd.Series({
            "vertices": n, "hyperedges": m, "incidences": nnz,
            "density": nnz / (n * m) if n and m else 0.0,
            "mean size": float(sizes.mean()) if m else 0.0, "max size": self.rank(),
            "mean degree": float(deg.mean()) if n else 0.0, "max degree": int(deg.max()) if n else 0,
            "isolated vertices": len(self.isolated_nodes()),
            "duplicate hyperedges": m - len(set(self.edge_sets())),
        }, name=self.name or "hypergraph")

    # ------------------------------------------------------- transformations
    def copy(self) -> Hypergraph:
        return self._new(self._B.copy(), self._nodes, self._edges, self._w.copy(),
                         self.node_data.copy(), self.edge_data.copy())

    def _new(self, B, nodes, edges, weights, node_data=None, edge_data=None, name=None):
        H = Hypergraph.__new__(Hypergraph)
        H._init_from_parts(B, nodes, edges, weights, node_data, edge_data, self.name if name is None else name)
        return H

    def dual(self) -> Hypergraph:
        r"""Dual hypergraph :math:`H^*`: vertices and hyperedges swap roles.

        The incidence matrix of :math:`H^*` is :math:`\mathbf{B}^\mathsf{T}`, the
        attribute tables are swapped and :math:`(H^*)^*=H`. The weights of the
        dual hyperedges are the ``"weight"`` column of ``node_data`` if present,
        otherwise 1; the old hyperedge weights are kept in ``node_data["weight"]``
        of the dual.

        >>> H = Hypergraph({"e1": ["o1", "o2"], "e2": ["o1", "a1"]})
        >>> H.dual().edge_dict()
        {'o1': ('e1', 'e2'), 'o2': ('e1',), 'a1': ('e2',)}
        """
        nd = self.edge_data.copy()
        nd["weight"] = self._w
        w = self.node_data["weight"].to_numpy(dtype=float) if "weight" in self.node_data else None
        ed = self.node_data.drop(columns=["weight"], errors="ignore")
        name = f"{self.name}*" if self.name else None
        return self._new(self._B.T.tocsr(), self._edges, self._nodes, w, nd, ed, name)

    def restrict_nodes(self, nodes: Iterable) -> Hypergraph:
        """Sub-hypergraph induced by ``nodes`` (hyperedges are cut to these vertices; empty ones kept)."""
        nodes = [v for v in nodes if v in self._node_index]
        idx = [self._node_index[v] for v in nodes]
        return self._new(self._B[idx, :], nodes, self._edges, self._w,
                         self.node_data.loc[nodes], self.edge_data)

    def restrict_edges(self, edges: Iterable) -> Hypergraph:
        """Partial hypergraph that keeps only ``edges`` (all vertices kept)."""
        edges = [e for e in edges if e in self._edge_index]
        idx = [self._edge_index[e] for e in edges]
        return self._new(self._B[:, idx], self._nodes, edges, self._w[idx],
                         self.node_data, self.edge_data.loc[edges])

    def remove_nodes(self, nodes: Iterable) -> Hypergraph:
        drop = set(nodes)
        return self.restrict_nodes([v for v in self._nodes if v not in drop])

    def remove_edges(self, edges: Iterable) -> Hypergraph:
        drop = set(edges)
        return self.restrict_edges([e for e in self._edges if e not in drop])

    def remove_isolated(self) -> Hypergraph:
        """Drop vertices without hyperedges."""
        return self.remove_nodes(self.isolated_nodes())

    def remove_empty_edges(self) -> Hypergraph:
        s = self.edge_sizes()
        return self.restrict_edges(s.index[s > 0])

    def filter_edges(self, min_size: int = 0, max_size: int | None = None, min_weight: float | None = None,
                     predicate=None) -> Hypergraph:
        """Keep hyperedges by size, weight or an arbitrary ``predicate(label, members)``."""
        sizes = self.edge_sizes()
        keep = []
        ed = self.edge_dict()
        for k, e in enumerate(self._edges):
            if sizes[e] < min_size or (max_size is not None and sizes[e] > max_size):
                continue
            if min_weight is not None and self._w[k] < min_weight:
                continue
            if predicate is not None and not predicate(e, ed[e]):
                continue
            keep.append(e)
        return self.restrict_edges(keep)

    def add_edges(self, edges, weights=None, labels=None) -> Hypergraph:
        """Return a new hypergraph with additional hyperedges."""
        other = Hypergraph(edges, weights=weights, edge_labels=labels) if not isinstance(edges, Hypergraph) else edges
        return union(self, other)

    def alpha_cut(self, alpha: float, binary: bool = True) -> Hypergraph:
        r"""Crisp :math:`\alpha`-cut of a fuzzy (real-valued) incidence matrix.

        Keeps the incidences with :math:`b_{ie}\ge\alpha` (Lee-Kwang and Lee 1995).
        """
        B = self._B.copy()
        B.data[B.data < alpha] = 0.0
        if binary:
            B.data[B.data != 0] = 1.0
        return self._new(B, self._nodes, self._edges, self._w, self.node_data, self.edge_data)

    def with_weights(self, weights) -> Hypergraph:
        H = self.copy()
        H._init_from_parts(H._B, H._nodes, H._edges, weights, H.node_data, H.edge_data, H.name)
        return H

    def relabel(self, nodes: Mapping | None = None, edges: Mapping | None = None) -> Hypergraph:
        """Rename vertices and/or hyperedges with mappings (missing keys keep their label)."""
        nn = [nodes.get(v, v) for v in self._nodes] if nodes else self._nodes
        ee = [edges.get(e, e) for e in self._edges] if edges else self._edges
        nd = self.node_data.copy()
        nd.index = pd.Index(nn, dtype=object)
        ed = self.edge_data.copy()
        ed.index = pd.Index(ee, dtype=object)
        return self._new(self._B, nn, ee, self._w, nd, ed)

    def collapse(self, how: str = "sum") -> Hypergraph:
        """Merge repeated hyperedges (identical vertex sets).

        The merged hyperedge keeps the first label; its weight is the ``sum``
        (multiplicity for an unweighted hypergraph), ``max`` or ``mean`` of the
        weights. ``edge_data["multiplicity"]`` records the number of copies.
        """
        groups: dict[frozenset, list[int]] = {}
        for k, s in enumerate(self.edge_sets()):
            groups.setdefault(s, []).append(k)
        keep, w, mult = [], [], []
        agg = {"sum": np.sum, "max": np.max, "mean": np.mean}[how]
        for ks in groups.values():
            keep.append(ks[0])
            w.append(agg(self._w[ks]))
            mult.append(len(ks))
        edges = [self._edges[k] for k in keep]
        ed = self.edge_data.iloc[keep].copy()
        ed["multiplicity"] = mult
        return self._new(self._B[:, keep], self._nodes, edges, np.asarray(w), self.node_data, ed)

    def collapse_nodes(self) -> tuple[Hypergraph, dict]:
        """Merge vertices with identical memberships (equivalence classes).

        Returns the reduced hypergraph and a mapping ``representative -> list of
        merged vertices``; ``node_data["multiplicity"]`` stores the class sizes.
        """
        classes: dict[tuple, list] = {}
        for v, mem in self.node_dict().items():
            classes.setdefault(mem, []).append(v)
        reps = [vs[0] for vs in classes.values()]
        H = self.restrict_nodes(reps)
        H.node_data["multiplicity"] = [len(vs) for vs in classes.values()]
        return H, {vs[0]: vs for vs in classes.values()}

    def toplexes(self) -> Hypergraph:
        """Partial hypergraph of the maximal hyperedges (not contained in another one)."""
        sets = self.edge_sets()
        order = np.argsort([-len(s) for s in sets], kind="stable")
        kept: list[int] = []
        for k in order:
            if not any(sets[k] <= sets[j] for j in kept):
                kept.append(int(k))
        kept.sort()
        return self.restrict_edges([self._edges[k] for k in kept])

    def set_node_attr(self, name: str, values) -> Hypergraph:
        """Set a vertex attribute in place (mapping, Series or sequence) and return ``self``."""
        self.node_data[name] = _aligned(values, self._nodes)
        return self

    def set_edge_attr(self, name: str, values) -> Hypergraph:
        """Set a hyperedge attribute in place and return ``self``."""
        self.edge_data[name] = _aligned(values, self._edges)
        return self


def _aligned(values, labels):
    if isinstance(values, Mapping):
        return [values.get(x) for x in labels]
    if isinstance(values, pd.Series):
        return values.reindex(labels).to_numpy()
    values = list(values)
    if len(values) != len(labels):
        raise ValueError("one value per label is required")
    return values


def union(H1: Hypergraph, H2: Hypergraph) -> Hypergraph:
    """Union of two hypergraphs (vertex sets merged, hyperedges concatenated).

    Clashing hyperedge labels of ``H2`` get a ``'`` suffix.
    """
    nodes = list(dict.fromkeys(list(H1.nodes) + list(H2.nodes)))
    edges2 = []
    taken = set(H1.edges)
    for e in H2.edges:
        lab = e
        while lab in taken:
            lab = f"{lab}'"
        taken.add(lab)
        edges2.append(lab)
    d = {}
    for e, mem in zip(H1.edges, H1.edge_dict().values(), strict=True):
        d[e] = {v: H1.incidence[H1.node_index(v), H1.edge_index(e)] for v in mem}
    for lab, (e, mem) in zip(edges2, H2.edge_dict().items(), strict=True):
        d[lab] = {v: H2.incidence[H2.node_index(v), H2.edge_index(e)] for v in mem}
    w = np.concatenate([H1.weights, H2.weights])
    ed = pd.concat([H1.edge_data, H2.edge_data.set_axis(edges2)])
    nd = pd.concat([H1.node_data, H2.node_data[~H2.node_data.index.isin(H1.nodes)]])
    return Hypergraph(d, nodes=nodes, weights=w, edge_data=ed, node_data=nd, name=H1.name)


class DirectedHypergraph:
    r"""Directed hypergraph: every hyperarc :math:`e=(T(e),\,H(e))` has a tail and a head set.

    Directed hypergraphs (Gallo et al. 1993) model AND-type dependencies:
    reactions, Horn clauses, assembly steps or association rules
    :math:`X\Rightarrow Y`.

    Parameters
    ----------
    arcs : iterable of (tail, head) pairs or mapping ``label -> (tail, head)``
    nodes, weights, edge_labels, name : see :class:`Hypergraph`.

    >>> D = DirectedHypergraph([(["a", "b"], ["c"]), (["c"], ["d", "e"])])
    >>> D.tails(), D.heads()
    ({'e0': ('a', 'b'), 'e1': ('c',)}, {'e0': ('c',), 'e1': ('d', 'e')})
    """

    def __init__(self, arcs, *, nodes=None, weights=None, edge_labels=None, name=None, edge_data=None):
        if isinstance(arcs, Mapping):
            labels = list(arcs.keys())
            pairs = list(arcs.values())
        else:
            pairs = list(arcs)
            labels = list(edge_labels) if edge_labels is not None else [f"e{k}" for k in range(len(pairs))]
        node_list = list(nodes) if nodes is not None else []
        index = {v: i for i, v in enumerate(node_list)}
        tr, tc, hr, hc = [], [], [], []
        for k, (tail, head) in enumerate(pairs):
            for side, (rr, cc) in ((tail, (tr, tc)), (head, (hr, hc))):
                for v in dict.fromkeys(side):
                    if v not in index:
                        index[v] = len(node_list)
                        node_list.append(v)
                    rr.append(index[v])
                    cc.append(k)
        n, m = len(node_list), len(labels)
        self.tail_incidence = sp.csr_array((np.ones(len(tr)), (tr, tc)), shape=(n, m))
        self.head_incidence = sp.csr_array((np.ones(len(hr)), (hr, hc)), shape=(n, m))
        self.nodes = _unique_labels(node_list, "node")
        self.edges = _unique_labels(labels, "edge")
        self.weights = np.ones(m) if weights is None else np.asarray(weights, dtype=float)
        self.name = name
        self.edge_data = _as_frame(edge_data, self.edges)

    @property
    def n_nodes(self) -> int:
        return len(self.nodes)

    @property
    def n_edges(self) -> int:
        return len(self.edges)

    def _sets(self, M) -> dict:
        Mc = M.tocsc()
        return {e: tuple(self.nodes[i] for i in np.sort(Mc.indices[Mc.indptr[k]:Mc.indptr[k + 1]]))
                for k, e in enumerate(self.edges)}

    def tails(self) -> dict:
        """Mapping ``arc -> tail vertices``."""
        return self._sets(self.tail_incidence)

    def heads(self) -> dict:
        """Mapping ``arc -> head vertices``."""
        return self._sets(self.head_incidence)

    def to_undirected(self) -> Hypergraph:
        """Forget directions: every hyperarc becomes the hyperedge :math:`T(e)\\cup H(e)`."""
        B = ((self.tail_incidence + self.head_incidence) > 0).astype(float)
        return Hypergraph.from_incidence(B, self.nodes, self.edges, weights=self.weights, name=self.name)

    def reverse(self) -> DirectedHypergraph:
        D = DirectedHypergraph.__new__(DirectedHypergraph)
        D.__dict__.update(self.__dict__)
        D.tail_incidence, D.head_incidence = self.head_incidence.copy(), self.tail_incidence.copy()
        return D

    def __repr__(self) -> str:
        return f"DirectedHypergraph(name={self.name!r}, n_nodes={self.n_nodes}, n_edges={self.n_edges})"


class TemporalHypergraph(Hypergraph):
    """Hypergraph whose hyperedges carry a time stamp (or any ordered group label).

    Parameters
    ----------
    edges : list of iterables
        Hyperedges (repeated vertex sets at different times are separate hyperedges).
    times : sequence
        One time stamp per hyperedge (numbers, dates or ordered labels).
    **kwargs : passed to :class:`Hypergraph`.

    >>> T = TemporalHypergraph([["a", "b"], ["a", "b", "c"], ["c", "d"]], times=[1, 1, 2])
    >>> [h.n_edges for h in T.snapshots().values()]
    [2, 1]
    """

    def __init__(self, edges=None, times=None, **kwargs):
        super().__init__(edges, **kwargs)
        if times is not None:
            self.edge_data["time"] = list(times)
        elif "time" not in self.edge_data:
            self.edge_data["time"] = 0

    @classmethod
    def from_hypergraph(cls, H: Hypergraph, time_attr: str = "time") -> TemporalHypergraph:
        T = cls.__new__(cls)
        T._init_from_parts(H.incidence, H.nodes, H.edges, H.weights, H.node_data, H.edge_data, H.name)
        if time_attr != "time":
            T.edge_data["time"] = H.edge_data[time_attr].to_numpy()
        return T

    @property
    def times(self) -> list:
        """Sorted distinct time stamps."""
        return sorted(pd.unique(self.edge_data["time"]))

    def at(self, t) -> Hypergraph:
        """Snapshot of the hyperedges stamped ``t`` (all vertices kept)."""
        edges = list(self.edge_data.index[self.edge_data["time"] == t])
        H = Hypergraph.restrict_edges(self, edges)
        H.name = f"{self.name or 'H'}@{t}"
        return H

    def window(self, start, stop) -> Hypergraph:
        """Hyperedges with ``start <= time < stop``."""
        t = self.edge_data["time"]
        return Hypergraph.restrict_edges(self, list(t.index[(t >= start) & (t < stop)]))

    def snapshots(self) -> dict[Any, Hypergraph]:
        """Ordered mapping ``time -> snapshot``."""
        return {t: self.at(t) for t in self.times}

    def aggregate(self, how: str = "sum") -> Hypergraph:
        """Static hypergraph: repeated vertex sets merged, weights aggregated over time."""
        return Hypergraph.collapse(Hypergraph.copy(self), how=how)
