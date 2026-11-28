r"""Structural statistics of hypergraphs.

Distributions, :math:`s`-walk based connectivity (Aksoy et al. 2020),
clustering, degree assortativity, nestedness and simpliciality (Landry, Young
and Eikmeier 2024).
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations

import networkx as nx
import numpy as np
import pandas as pd

from .core import Hypergraph
from .representations import clique_expansion, laplacian, line_graph

__all__ = [
    "degree_distribution", "size_distribution", "intersection_distribution",
    "s_connected_components", "is_s_connected", "s_distance", "s_distance_matrix", "s_diameter",
    "s_component_profile", "two_node_clustering", "clique_clustering", "degree_assortativity",
    "nestedness", "simpliciality", "degree_entropy", "spectral_entropy",
]


def degree_distribution(H: Hypergraph, normalize: bool = False) -> pd.Series:
    """Number (or fraction) of vertices of each degree."""
    c = H.degrees().value_counts().sort_index()
    return c / c.sum() if normalize else c


def size_distribution(H: Hypergraph, normalize: bool = False) -> pd.Series:
    """Number (or fraction) of hyperedges of each size."""
    c = H.edge_sizes().value_counts().sort_index()
    return c / c.sum() if normalize else c


def intersection_distribution(H: Hypergraph) -> pd.Series:
    r"""Distribution of :math:`|e\cap f|` over unordered pairs of distinct hyperedges with a common vertex."""
    from .representations import intersection_matrix
    M = intersection_matrix(H)
    iu = np.triu_indices_from(M, k=1)
    vals = M[iu]
    return pd.Series(Counter(vals[vals > 0].astype(int))).sort_index()


def s_connected_components(H: Hypergraph, s: int = 1, edges: bool = True) -> list[set]:
    r"""The :math:`s`-connected components.

    ``edges=True``: sets of hyperedges pairwise connected by :math:`s`-walks
    (sequences of hyperedges whose consecutive members share at least
    :math:`s` vertices). ``edges=False``: the same for vertices (walks through
    vertex pairs that share at least :math:`s` hyperedges). Components are
    sorted by decreasing size.
    """
    G = line_graph(H if edges else H.dual(), s=s, weighted=False)
    comps = [set(c) for c in nx.connected_components(G)]
    return sorted(comps, key=lambda c: (-len(c), sorted(map(str, c))))


def is_s_connected(H: Hypergraph, s: int = 1, edges: bool = True) -> bool:
    return len(s_connected_components(H, s, edges)) == 1


def s_distance(H: Hypergraph, a, b, s: int = 1, edges: bool = True) -> float:
    r"""Length of the shortest :math:`s`-walk between two hyperedges (or vertices); ``inf`` if none."""
    G = line_graph(H if edges else H.dual(), s=s, weighted=False)
    try:
        return float(nx.shortest_path_length(G, a, b))
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return float("inf")


def s_distance_matrix(H: Hypergraph, s: int = 1, edges: bool = True) -> pd.DataFrame:
    """All-pairs :math:`s`-distances (``inf`` for unreachable pairs)."""
    G = line_graph(H if edges else H.dual(), s=s, weighted=False)
    labels = list(G.nodes)
    D = pd.DataFrame(np.inf, index=labels, columns=labels)
    for a, dist in nx.all_pairs_shortest_path_length(G):
        for b, d in dist.items():
            D.loc[a, b] = d
    return D


def s_diameter(H: Hypergraph, s: int = 1, edges: bool = True) -> float:
    """Largest finite :math:`s`-distance (``inf`` if the hypergraph is not :math:`s`-connected)."""
    D = s_distance_matrix(H, s, edges).to_numpy()
    if not D.size:
        return 0.0
    return float(np.max(D))


def s_component_profile(H: Hypergraph, s_values=None, edges: bool = True) -> pd.DataFrame:
    """How connectivity changes with :math:`s`: number of components, size of the largest one and diameter.

    The *s-profile* is a compact fingerprint of the strength of overlaps.
    """
    s_values = range(1, max(H.rank(), 1) + 1) if s_values is None else s_values
    rows = []
    for s in s_values:
        G = line_graph(H if edges else H.dual(), s=s, weighted=False)
        comps = list(nx.connected_components(G))
        big = max(comps, key=len) if comps else set()
        diam = nx.diameter(G.subgraph(big)) if len(big) > 1 else 0
        rows.append({"s": s, "elements": G.number_of_nodes(), "components": len(comps),
                     "largest": len(big), "diameter of largest": diam, "links": G.number_of_edges()})
    return pd.DataFrame(rows).set_index("s")


def two_node_clustering(H: Hypergraph) -> pd.Series:
    r"""Two-node clustering coefficient (Gallagher and Goldberg 2013).

    For a vertex :math:`u` with neighbors :math:`N(u)`:
    :math:`c(u)=\frac{1}{|N(u)|}\sum_{v\in N(u)}\frac{|M(u)\cap M(v)|}{|M(u)\cup M(v)|}`,
    where :math:`M(u)` is the set of hyperedges containing :math:`u`. High
    values mean that the neighbors of a vertex appear together with it in
    many of the same hyperedges.
    """
    mem = {v: set(m) for v, m in H.node_dict().items()}
    G = clique_expansion(H)
    out = {}
    for u in H.nodes:
        nb = list(G.neighbors(u))
        if not nb:
            out[u] = 0.0
            continue
        out[u] = float(np.mean([len(mem[u] & mem[v]) / len(mem[u] | mem[v]) for v in nb]))
    return pd.Series(out, name="two-node clustering")


def clique_clustering(H: Hypergraph) -> pd.Series:
    """Local clustering coefficient of the clique expansion (counts every hyperedge as a clique)."""
    return pd.Series(nx.clustering(clique_expansion(H)), name="clique clustering").reindex(H.nodes)


def degree_assortativity(H: Hypergraph, kind: str = "uniform", random_state=None, n_samples: int | None = None
                         ) -> float:
    r"""Degree assortativity of a hypergraph (after Chodrow 2020).

    For every hyperedge a pair of distinct member vertices is chosen —
    ``"uniform"``: all pairs (or ``n_samples`` random pairs), ``"top-bottom"``:
    the vertices of largest and smallest degree — and the Pearson correlation
    of their degrees is returned. Positive values: high-degree vertices share
    hyperedges with high-degree vertices.
    """
    deg = H.degrees().to_dict()
    rng = np.random.default_rng(random_state)
    xs, ys = [], []
    for _, mem in H:
        if len(mem) < 2:
            continue
        if kind == "top-bottom":
            srt = sorted(mem, key=lambda v: deg[v])
            pairs = [(srt[-1], srt[0])]
        elif n_samples is None:
            pairs = list(combinations(mem, 2))
        else:
            pairs = [tuple(rng.choice(mem, 2, replace=False))]
        for a, b in pairs:
            xs += [deg[a], deg[b]]
            ys += [deg[b], deg[a]]
    if len(xs) < 2 or np.std(xs) == 0:
        return float("nan")
    return float(np.corrcoef(xs, ys)[0, 1])


def nestedness(H: Hypergraph) -> pd.Series:
    """Inclusion statistics: how many hyperedges are proper subsets of another hyperedge.

    Returns the number of hyperedges, the number (and fraction) of included
    hyperedges and the number of ordered inclusion pairs.
    """
    sets = H.edge_sets()
    included = [any(a < b for b in sets) for a in sets]
    pairs = sum(1 for a in sets for b in sets if a < b)
    return pd.Series({"hyperedges": len(sets), "included": int(sum(included)),
                      "included fraction": float(np.mean(included)) if sets else 0.0, "inclusion pairs": pairs})


def simpliciality(H: Hypergraph, min_size: int = 2, max_size: int | None = None) -> pd.Series:
    r"""Simpliciality measures of Landry, Young and Eikmeier (2024).

    Only hyperedges with :math:`|e|\ge` ``min_size`` are considered (singletons
    are ignored by default) and repeated hyperedges are merged.

    * **simplicial fraction** – fraction of hyperedges of size
      :math:`\ge` ``min_size + 1`` whose every sub-face of size :math:`\ge` ``min_size``
      is itself a hyperedge;
    * **edit simpliciality** – :math:`|E|/|\bar E|`, where :math:`\bar E` is the
      smallest simplicial complex (restricted to sizes :math:`\ge` ``min_size``)
      containing :math:`E`: the fraction of the closure that is present;
    * **face edit simpliciality** – the mean, over the maximal hyperedges, of
      the fraction of their sub-faces that are present.

    All three are 1 for a simplicial complex and close to 0 for a hypergraph
    without inclusions.
    """
    sets = {s for s in H.edge_sets() if len(s) >= min_size and (max_size is None or len(s) <= max_size)}
    if not sets:
        return pd.Series({"simplicial fraction": float("nan"), "edit simpliciality": float("nan"),
                          "face edit simpliciality": float("nan")})
    if max(len(s) for s in sets) > 18:
        raise ValueError("hyperedges larger than 18 make the sub-face enumeration infeasible; use max_size")

    def faces(s):
        for r in range(min_size, len(s)):
            for c in combinations(sorted(s, key=str), r):
                yield frozenset(c)

    cand = [s for s in sets if len(s) >= min_size + 1]
    simplices = sum(1 for s in cand if all(f in sets for f in faces(s)))
    closure = set(sets)
    for s in sets:
        closure.update(faces(s))
    maximal = [s for s in sets if not any(s < t for t in sets)]
    fes = []
    for s in maximal:
        fs = list(faces(s))
        if fs:
            fes.append(sum(f in sets for f in fs) / len(fs))
    return pd.Series({
        "simplicial fraction": simplices / len(cand) if cand else float("nan"),
        "edit simpliciality": len(sets) / len(closure),
        "face edit simpliciality": float(np.mean(fes)) if fes else float("nan"),
    })


def degree_entropy(H: Hypergraph) -> float:
    """Shannon entropy (bits) of the degree distribution."""
    p = degree_distribution(H, normalize=True).to_numpy()
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())


def spectral_entropy(H: Hypergraph) -> float:
    r"""von Neumann entropy of the normalized Laplacian, :math:`-\sum_k \lambda_k/n\,\log_2(\lambda_k/n)`,
    a basis-free measure of structural heterogeneity."""
    lam = np.clip(np.linalg.eigvalsh(laplacian(H, "normalized")), 0, None)
    p = lam / lam.sum() if lam.sum() > 0 else lam
    p = p[p > 1e-15]
    return float(-(p * np.log2(p)).sum())
