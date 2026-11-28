r"""Higher-order motifs.

* **h-motifs** (Lee, Ko and Shin 2020) describe how three connected hyperedges
  overlap: each of the seven regions of their Venn diagram is empty or not.
  Up to the order of the hyperedges, 26 patterns are possible for distinct
  hyperedges in which at least two pairs intersect.
* **node motifs of order 3** (after Lotito et al. 2022) describe which
  hyperedges of size two and three live inside a triple of vertices.

Counts become informative when compared with a null model
(:func:`motif_zscores`).
"""

from __future__ import annotations

from itertools import combinations, permutations

import numpy as np
import pandas as pd

from .core import Hypergraph
from .representations import line_graph

__all__ = ["h_motif_catalog", "h_motif_pattern", "h_motifs", "node_motifs", "motif_zscores"]

# the seven Venn regions of three sets, as frozensets of the indices of the sets that contain them
_REGIONS = [frozenset(s) for s in ([0], [1], [2], [0, 1], [1, 2], [0, 2], [0, 1, 2])]


def _bits(a: frozenset, b: frozenset, c: frozenset) -> tuple[int, ...]:
    sets = (a, b, c)
    out = []
    for R in _REGIONS:
        inside = set.intersection(*(set(sets[i]) for i in R))
        outside = set().union(*(sets[i] for i in range(3) if i not in R))
        out.append(int(bool(inside - outside)))
    return tuple(out)


def _canonical(bits: tuple[int, ...]) -> tuple[int, ...]:
    best = None
    for p in permutations(range(3)):
        mapped = {frozenset(p[i] for i in R): bits[k] for k, R in enumerate(_REGIONS)}
        t = tuple(mapped[R] for R in _REGIONS)
        best = t if best is None or t < best else best
    return best


def _valid(bits: tuple[int, ...]) -> bool:
    nonempty = {R for R, b in zip(_REGIONS, bits, strict=True) if b}

    def touches(i):
        return any(i in R for R in nonempty)

    def meet(i, j):
        return any(i in R and j in R for R in nonempty)

    def differ(i, j):  # set i has an element not in set j
        return any(i in R and j not in R for R in nonempty)

    if not all(touches(i) for i in range(3)):
        return False
    if sum(meet(i, j) for i, j in combinations(range(3), 2)) < 2:
        return False
    return all(differ(i, j) or differ(j, i) for i, j in combinations(range(3), 2))


def h_motif_catalog() -> pd.DataFrame:
    """The 26 h-motifs: canonical region patterns and a short description.

    Columns ``A``, ``B``, ``C``, ``AB``, ``BC``, ``AC``, ``ABC`` tell whether the
    region (vertices in exactly those hyperedges) is non-empty. Motifs are
    numbered ``h1 ... h26`` in lexicographic order of the canonical pattern;
    this numbering is the package's own (it differs from the figure order of
    Lee et al. 2020). ``closed`` marks motifs in which all three pairs intersect.
    """
    pats = sorted({_canonical(b) for b in np.ndindex(*(2,) * 7) if _valid(tuple(b))})
    cols = ["A", "B", "C", "AB", "BC", "AC", "ABC"]
    df = pd.DataFrame(pats, columns=cols, index=[f"h{k + 1}" for k in range(len(pats))])
    df["closed"] = [bool((r.AB or r.ABC) and (r.BC or r.ABC) and (r.AC or r.ABC)) for r in df.itertuples()]
    return df


_CATALOG: dict[tuple, str] | None = None


def h_motif_pattern(a, b, c) -> str:
    """h-motif identifier of three hyperedges (sets of vertices)."""
    global _CATALOG
    if _CATALOG is None:
        cat = h_motif_catalog()
        _CATALOG = {tuple(int(x) for x in row[:7]): name for name, row in cat.iterrows()}
    key = _canonical(_bits(frozenset(a), frozenset(b), frozenset(c)))
    return _CATALOG.get(key, "invalid")


def h_motifs(H: Hypergraph) -> pd.Series:
    """Number of instances of every h-motif among the connected triples of distinct hyperedges.

    A triple is connected if at least two of its three pairs intersect.
    Duplicate hyperedges are merged before counting.
    """
    Hc = H.collapse()
    sets = dict(zip(Hc.edges, Hc.edge_sets(), strict=True))
    G = line_graph(Hc, s=1, weighted=False)
    order = {e: k for k, e in enumerate(Hc.edges)}
    counts = dict.fromkeys(h_motif_catalog().index, 0)
    for b in G.nodes:
        nb = sorted(G.neighbors(b), key=order.get)
        for a, c in combinations(nb, 2):
            closed = G.has_edge(a, c)
            if closed and not (order[b] < order[a] and order[b] < order[c]):
                continue  # count a closed triple once, from its smallest member
            name = h_motif_pattern(sets[a], sets[b], sets[c])
            if name != "invalid":
                counts[name] += 1
    return pd.Series(counts, name="count")


_NODE_MOTIFS = {
    frozenset({"ij", "jk"}): "open wedge",
    frozenset({"ij", "jk", "ik"}): "triangle",
    frozenset({"ijk"}): "3-hyperedge",
    frozenset({"ijk", "ij"}): "3-hyperedge + 1 pair",
    frozenset({"ijk", "ij", "jk"}): "3-hyperedge + 2 pairs",
    frozenset({"ijk", "ij", "jk", "ik"}): "simplex (3-hyperedge + 3 pairs)",
}


def node_motifs(H: Hypergraph) -> pd.Series:
    """Counts of the six connected node motifs of order three.

    For every vertex triple the hyperedges contained in it (sizes 2 and 3) are
    collected; the pattern of pairs and triples defines the motif, e.g. an
    open wedge (two pairs), a triangle of pairs, a lone 3-hyperedge, or a
    full simplex (the 3-hyperedge with all its pairs).
    """
    sets = {s for s in H.edge_sets() if 2 <= len(s) <= 3}
    pairs = {s for s in sets if len(s) == 2}
    triples = {s for s in sets if len(s) == 3}
    adj: dict = {}
    for p in pairs:
        a, b = tuple(p)
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    cand = set(triples)
    for v, nb in adj.items():
        for a, b in combinations(sorted(nb, key=str), 2):
            cand.add(frozenset((v, a, b)))
    counts = dict.fromkeys(_NODE_MOTIFS.values(), 0)
    for t in cand:
        present = [frozenset(p) for p in combinations(t, 2) if frozenset(p) in pairs]
        n_pairs = len(present)
        has3 = t in triples
        if has3:
            key = frozenset({"ijk"} | set(["ij", "jk", "ik"][:n_pairs]))
        else:
            key = frozenset(["ij", "jk", "ik"][:n_pairs])
        if key in _NODE_MOTIFS:
            counts[_NODE_MOTIFS[key]] += 1
    return pd.Series(counts, name="count")


def motif_zscores(H: Hypergraph, counter=h_motifs, n_samples: int = 20, null: str = "configuration",
                  random_state=None) -> pd.DataFrame:
    r"""Compare motif counts with a null model.

    ``null="configuration"`` uses degree- and size-preserving reshuffles
    (:func:`hatvis.models.configuration_model`), ``"random"`` keeps only the
    size sequence. Returns observed counts, null mean and standard deviation,
    the z-score and the normalized significance profile
    :math:`z_k/\|\mathbf{z}\|` (Milo et al. 2004).
    """
    from .models import configuration_model, random_hypergraph
    rng = np.random.default_rng(random_state)
    obs = counter(H)
    sims = []
    for _ in range(n_samples):
        seed = int(rng.integers(1 << 31))
        if null == "configuration":
            R = configuration_model(H, random_state=seed)
        else:
            R = random_hypergraph(H.n_nodes, H.edge_sizes().tolist(), random_state=seed)
        sims.append(counter(R))
    S = pd.DataFrame(sims)
    mean, std = S.mean(), S.std(ddof=1).replace(0, np.nan)
    z = ((obs - mean) / std).fillna(0.0)
    norm = np.linalg.norm(z.to_numpy())
    return pd.DataFrame({"observed": obs, "null mean": mean, "null std": S.std(ddof=1), "z": z,
                         "profile": z / norm if norm else z})
