r"""Combinatorial problems formulated on hypergraphs.

Many decision problems are naturally stated on a family of sets:

* **set cover** – choose hyperedges that cover all vertices at minimum cost
  (staffing, sensor placement, test selection);
* **hitting set / transversal** – choose vertices that meet every hyperedge
  (minimal diagnoses, key resources, monitoring points); the minimal
  transversals form the *transversal hypergraph* :math:`Tr(H)`;
* **matching** and **independent sets** – non-conflicting selections;
* **coloring** – conflict-free scheduling (no hyperedge monochromatic);
* **acyclicity** – GYO reduction and join trees (relational databases,
  efficient inference);
* **directed hypergraphs** – B-reachability and shortest hyperpaths for
  AND-type dependencies (assembly, Horn clauses, reaction networks).
"""

from __future__ import annotations

import heapq
from itertools import combinations

import networkx as nx
import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp

from .core import DirectedHypergraph, Hypergraph

__all__ = [
    "greedy_set_cover", "set_cover", "greedy_hitting_set", "hitting_set", "minimal_transversals",
    "transversal_hypergraph", "maximum_matching", "greedy_coloring", "is_two_colorable",
    "gyo_reduction", "is_alpha_acyclic", "join_tree", "is_conformal", "has_helly_property",
    "b_reachable", "shortest_hyperpaths",
]


def greedy_set_cover(H: Hypergraph, universe=None, costs=None) -> list:
    r"""Greedy set cover (Chvátal 1979).

    Repeatedly picks the hyperedge with the smallest cost per newly covered
    vertex, :math:`c_e/|e\cap U|`, until the universe :math:`U` (default: all
    non-isolated vertices) is covered. The result is within a factor
    :math:`H_{\max|e|}\le 1+\ln\max|e|` of the optimum.
    """
    sets = dict(zip(H.edges, H.edge_sets(), strict=True))
    costs = dict(zip(H.edges, H.weights, strict=True)) if costs is None else dict(costs)
    U = set(v for s in sets.values() for v in s) if universe is None else set(universe)
    chosen = []
    while U:
        best = min((e for e in sets if sets[e] & U), key=lambda e: (costs[e] / len(sets[e] & U), str(e)),
                   default=None)
        if best is None:
            raise ValueError("the universe cannot be covered by the hyperedges")
        chosen.append(best)
        U -= sets[best]
    return chosen


def _milp_binary(c, A, lb, ub=None):
    n = len(c)
    cons = LinearConstraint(A, lb, np.full(A.shape[0], np.inf) if ub is None else ub)
    res = milp(c=c, constraints=[cons], integrality=np.ones(n), bounds=Bounds(0, 1))
    if not res.success:
        raise ValueError(f"no feasible solution: {res.message}")
    return np.round(res.x).astype(int)


def set_cover(H: Hypergraph, universe=None, costs=None) -> list:
    r"""Minimum-cost set cover as an integer program (solved with SciPy's HiGHS interface).

    :math:`\min\sum_e c_e x_e` subject to :math:`\sum_{e\ni i}x_e\ge1` for every
    vertex :math:`i` of the universe, :math:`x_e\in\{0,1\}`.
    """
    deg = H.degrees()
    nodes = [v for v in H.nodes if deg[v] > 0] if universe is None else list(universe)
    rows = [H.node_index(v) for v in nodes]
    A = H.binary_incidence().toarray()[rows]
    c = H.weights if costs is None else pd.Series(costs).reindex(H.edges).to_numpy(float)
    x = _milp_binary(c, A, np.ones(len(rows)))
    return [e for e, xi in zip(H.edges, x, strict=True) if xi]


def greedy_hitting_set(H: Hypergraph, costs=None) -> list:
    """Greedy hitting set: the greedy set cover of the dual hypergraph."""
    return greedy_set_cover(H.dual(), costs=costs)


def hitting_set(H: Hypergraph, costs=None) -> list:
    r"""Minimum (cost) hitting set, i.e. minimum vertex cover / transversal, as an integer program.

    :math:`\min\sum_i c_i y_i` subject to :math:`\sum_{i\in e}y_i\ge1` for every
    non-empty hyperedge.
    """
    sizes = H.edge_sizes()
    cols = [H.edge_index(e) for e in H.edges if sizes[e] > 0]
    A = H.binary_incidence().toarray()[:, cols].T
    c = np.ones(H.n_nodes) if costs is None else pd.Series(costs).reindex(H.nodes).to_numpy(float)
    y = _milp_binary(c, A, np.ones(len(cols)))
    return [v for v, yi in zip(H.nodes, y, strict=True) if yi]


def minimal_transversals(H: Hypergraph, max_size: int | None = None) -> list[frozenset]:
    r"""All minimal transversals (Berge's sequential algorithm).

    A transversal meets every hyperedge; it is minimal if no proper subset is
    a transversal. Berge's method processes the hyperedges one by one:
    :math:`Tr(E_1\ldots E_k)=\min\{T\cup\{v\}: T\in Tr(E_1\ldots E_{k-1}), v\in E_k\}`.
    The output can be exponential; ``max_size`` discards larger transversals
    (the result is then the set of minimal transversals of at most that size).
    """
    edges = sorted({s for s in H.edge_sets() if s}, key=len)
    trs: set[frozenset] = {frozenset()}
    for e in edges:
        new = set()
        for T in trs:
            if T & e:
                new.add(T)
            else:
                for v in e:
                    U = T | {v}
                    if max_size is None or len(U) <= max_size:
                        new.add(U)
        trs = {T for T in new if not any(S < T for S in new)}
    return sorted(trs, key=lambda T: (len(T), sorted(map(str, T))))


def transversal_hypergraph(H: Hypergraph, max_size: int | None = None) -> Hypergraph:
    """The transversal (blocker) hypergraph :math:`Tr(H)` of the minimal transversals.

    For a simple hypergraph (a Sperner family, no hyperedge contains another)
    :math:`Tr(Tr(H))=H` (Berge 1989).
    """
    T = minimal_transversals(H, max_size)
    return Hypergraph([sorted(t, key=str) for t in T], nodes=H.nodes, edge_labels=[f"T{k + 1}" for k in range(
        len(T))], name=f"Tr({H.name or 'H'})")


def maximum_matching(H: Hypergraph, weighted: bool = True) -> list:
    r"""Maximum (weight) matching: pairwise disjoint hyperedges, as an integer program.

    :math:`\max\sum_e w_e x_e` subject to :math:`\sum_{e\ni i}x_e\le1` for every vertex.
    """
    A = H.binary_incidence().toarray()
    c = -(H.weights if weighted else np.ones(H.n_edges))
    cons = LinearConstraint(A, -np.inf, np.ones(H.n_nodes))
    res = milp(c=c, constraints=[cons], integrality=np.ones(H.n_edges), bounds=Bounds(0, 1))
    x = np.round(res.x).astype(int)
    return [e for e, xi in zip(H.edges, x, strict=True) if xi]


def greedy_coloring(H: Hypergraph, strong: bool = False, order=None) -> pd.Series:
    """Greedy vertex coloring.

    ``strong=False``: weak (proper) coloring — no hyperedge of size at least two
    is monochromatic. ``strong=True``: all vertices of every hyperedge get
    different colors (a proper coloring of the clique expansion). Vertices are
    colored in decreasing degree order unless ``order`` is given.
    """
    if strong:
        from .representations import clique_expansion
        col = nx.greedy_color(clique_expansion(H), strategy="largest_first")
        return pd.Series(col, name="color").reindex(H.nodes).astype(int)
    order = list(H.degrees().sort_values(ascending=False, kind="stable").index) if order is None else order
    mem = H.node_dict()
    edges = H.edge_dict()
    color: dict = {}
    for v in order:
        c = 0
        while True:
            bad = False
            for e in mem[v]:
                others = [u for u in edges[e] if u != v]
                if others and all(color.get(u) == c for u in others):
                    bad = True
                    break
            if not bad:
                break
            c += 1
        color[v] = c
    return pd.Series(color, name="color").reindex(H.nodes).astype(int)


def is_two_colorable(H: Hypergraph, max_nodes: int = 40) -> tuple[bool, pd.Series | None]:
    """Decide Property B (2-colorability without monochromatic hyperedge) by backtracking.

    Exponential in the worst case; intended for small hypergraphs. Returns the
    answer and a valid coloring if one exists.
    """
    if H.n_nodes > max_nodes:
        raise ValueError("too many vertices for the exact search")
    edges = [list(m) for m in H.edge_dict().values() if len(m) >= 2]
    order = list(H.degrees().sort_values(ascending=False).index)
    col: dict = {}

    def ok():
        for e in edges:
            vals = [col.get(v) for v in e]
            if None not in vals and len(set(vals)) == 1:
                return False
        return True

    def bt(k):
        if k == len(order):
            return True
        for c in (0, 1):
            col[order[k]] = c
            if ok() and bt(k + 1):
                return True
            del col[order[k]]
        return False

    if bt(0):
        return True, pd.Series(col, name="color").reindex(H.nodes).fillna(0).astype(int)
    return False, None


def gyo_reduction(H: Hypergraph) -> tuple[bool, list]:
    r"""GYO reduction (Graham 1979; Yu and Özsoyoğlu 1979).

    Repeatedly (a) deletes vertices that belong to exactly one hyperedge and
    (b) deletes hyperedges contained in another hyperedge (or empty). The
    hypergraph is :math:`\alpha`-acyclic iff the reduction ends with at most one
    (possibly empty) hyperedge. Returns the verdict and the list of reduction
    steps ``("vertex", v)`` / ``("edge", e)``.
    """
    sets = {e: set(m) for e, m in H.edge_dict().items()}
    steps = []
    changed = True
    while changed and len(sets) > 1:
        changed = False
        count: dict = {}
        for s in sets.values():
            for v in s:
                count[v] = count.get(v, 0) + 1
        for s in sets.values():
            ear = [v for v in s if count[v] == 1]
            for v in ear:
                s.discard(v)
                steps.append(("vertex", v))
                changed = True
        for e in list(sets):
            s = sets[e]
            if any(f != e and s <= sets[f] for f in sets):
                del sets[e]
                steps.append(("edge", e))
                changed = True
                break
    return len(sets) <= 1, steps


def is_alpha_acyclic(H: Hypergraph) -> bool:
    """True if the hypergraph is :math:`\\alpha`-acyclic (see :func:`gyo_reduction`)."""
    return gyo_reduction(H)[0]


def join_tree(H: Hypergraph) -> nx.Graph:
    r"""Join tree of an :math:`\alpha`-acyclic hypergraph.

    A maximum-weight spanning tree of the intersection graph (weights
    :math:`|e\cap f|`) is a join tree iff the hypergraph is
    :math:`\alpha`-acyclic (Bernstein and Goodman 1981; Maier 1983): for every vertex, the
    hyperedges containing it form a connected subtree (running intersection
    property). Raises ``ValueError`` if the hypergraph is not acyclic.
    """
    from .representations import line_graph
    G = line_graph(H, s=1, weighted=True)
    G.add_nodes_from(H.edges)
    T = nx.maximum_spanning_tree(G, weight="weight")
    for _v, mem in H.node_dict().items():
        if len(mem) > 1 and not nx.is_connected(T.subgraph(mem)):
            raise ValueError("the hypergraph is not alpha-acyclic; no join tree exists")
    return T


def is_conformal(H: Hypergraph) -> bool:
    """Conformality: every maximal clique of the clique expansion lies inside a hyperedge.

    Conformal hypergraphs can be reconstructed (up to their toplexes) from their
    clique expansion; a non-conformal one cannot.
    """
    from .representations import clique_expansion
    sets = H.edge_sets()
    for c in nx.find_cliques(clique_expansion(H)):
        if len(c) > 1 and not any(set(c) <= s for s in sets):
            return False
    return True


def has_helly_property(H: Hypergraph) -> bool:
    r"""Helly property: every pairwise intersecting subfamily has a common vertex.

    Uses the triangle criterion of Berge and Duchet: for every three vertices
    :math:`a,b,c`, the hyperedges containing at least two of them must have a
    common vertex. :math:`O(n^3 m)`.
    """
    sets = H.edge_sets()
    deg = H.degrees()
    nodes = [v for v in H.nodes if deg[v] > 0]
    for a, b, c in combinations(nodes, 3):
        fam = [s for s in sets if len(s & {a, b, c}) >= 2]
        if fam and not frozenset.intersection(*fam):
            return False
    return True


def b_reachable(D: DirectedHypergraph, sources) -> set:
    r"""Vertices B-reachable from ``sources`` (B-visit, Gallo et al. 1993).

    A hyperarc fires only when *all* tail vertices are reached; its head
    vertices then become reached. Linear in the size of the hypergraph.
    """
    tails = D.tails()
    heads = D.heads()
    remaining = {e: len(t) for e, t in tails.items()}
    by_tail: dict = {}
    for e, t in tails.items():
        for v in t:
            by_tail.setdefault(v, []).append(e)
    reached = set(sources)
    queue = list(sources)
    for e, r in remaining.items():
        if r == 0:
            for h in heads[e]:
                if h not in reached:
                    reached.add(h)
                    queue.append(h)
    while queue:
        v = queue.pop()
        for e in by_tail.get(v, []):
            remaining[e] -= 1
            if remaining[e] == 0:
                for h in heads[e]:
                    if h not in reached:
                        reached.add(h)
                        queue.append(h)
    return reached


def shortest_hyperpaths(D: DirectedHypergraph, sources, cost: str = "sum") -> pd.Series:
    r"""Minimum B-hyperpath distances from ``sources`` (SBT procedure of Gallo et al. 1993).

    The distance of a head vertex reached through hyperarc :math:`e` is
    :math:`w_e+F(\{d(t):t\in T(e)\})`, with :math:`F=\sum` (``"sum"``: total
    traversal cost, e.g. assembly effort including all sub-assemblies) or
    :math:`F=\max` (``"max"``: rank / makespan with parallel preparation).
    Unreachable vertices get ``inf``.
    """
    tails = D.tails()
    heads = D.heads()
    w = dict(zip(D.edges, D.weights, strict=True))
    dist = dict.fromkeys(D.nodes, np.inf)
    remaining = {e: len(t) for e, t in tails.items()}
    by_tail: dict = {}
    for e, t in tails.items():
        for v in t:
            by_tail.setdefault(v, []).append(e)
    heap = []
    for s in sources:
        dist[s] = 0.0
        heapq.heappush(heap, (0.0, str(s), s))
    for e, r in remaining.items():
        if r == 0:
            for h in heads[e]:
                if w[e] < dist[h]:
                    dist[h] = w[e]
                    heapq.heappush(heap, (w[e], str(h), h))
    done = set()
    agg = sum if cost == "sum" else max
    while heap:
        d, _, v = heapq.heappop(heap)
        if v in done or d > dist[v]:
            continue
        done.add(v)
        for e in by_tail.get(v, []):
            remaining[e] -= 1
            if remaining[e] == 0:
                nd = w[e] + agg(dist[t] for t in tails[e])
                for h in heads[e]:
                    if nd < dist[h] and h not in done:
                        dist[h] = nd
                        heapq.heappush(heap, (nd, str(h), h))
    return pd.Series(dist, name=f"hyperpath distance ({cost})")
