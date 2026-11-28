"""Temporal and comparative analysis of hypergraphs.

HyperGodot (Ficsor et al. 2025) introduced *group tags* to overlay and compare
hypergraphs — time slices, or human-driven versus machine-driven tasks. This
module provides the corresponding analyses: per-group statistics, snapshot
turnover, persistence of interactions and the difference of two hypergraphs.
"""

from __future__ import annotations

import pandas as pd

from .core import Hypergraph, TemporalHypergraph

__all__ = ["group_statistics", "turnover", "persistence", "difference", "temporal_centrality"]


def group_statistics(H: Hypergraph, group: str = "group", weight_name: str = "weight") -> pd.DataFrame:
    """Statistics of the hyperedges per group tag (``edge_data[group]``).

    Columns: number of hyperedges, total and mean weight, mean size, number of
    distinct vertices and the most frequent vertex of the group.
    """
    if group not in H.edge_data:
        raise KeyError(f"edge_data has no column {group!r}")
    rows = {}
    sizes = H.edge_sizes()
    w = pd.Series(H.weights, index=H.edges)
    for g, idx in H.edge_data.groupby(group).groups.items():
        idx = list(idx)
        sub = H.restrict_edges(idx)
        deg = sub.degrees()
        rows[g] = {"hyperedges": len(idx), f"total {weight_name}": float(w[idx].sum()),
                   f"mean {weight_name}": float(w[idx].mean()), "mean size": float(sizes[idx].mean()),
                   "vertices": int((deg > 0).sum()),
                   "most involved": deg.idxmax() if deg.max() > 0 else None}
    return pd.DataFrame(rows).T


def turnover(T: TemporalHypergraph) -> pd.DataFrame:
    """Change between consecutive snapshots: new, persisting and dropped vertex sets and their Jaccard similarity."""
    snaps = T.snapshots()
    times = list(snaps)
    rows = []
    for a, b in zip(times[:-1], times[1:], strict=True):
        A, B = set(snaps[a].edge_sets()), set(snaps[b].edge_sets())
        rows.append({"from": a, "to": b, "new": len(B - A), "persisting": len(A & B), "dropped": len(A - B),
                     "jaccard": len(A & B) / len(A | B) if A | B else 1.0})
    return pd.DataFrame(rows)


def persistence(T: TemporalHypergraph) -> pd.DataFrame:
    """For every distinct vertex set: number of time stamps in which it occurs, first and last occurrence."""
    rec: dict = {}
    for e, s in zip(T.edges, T.edge_sets(), strict=True):
        t = T.edge_data.loc[e, "time"]
        rec.setdefault(s, set()).add(t)
    rows = [{"members": tuple(sorted(s, key=str)), "size": len(s), "occurrences": len(ts), "first": min(ts),
             "last": max(ts)} for s, ts in rec.items()]
    return pd.DataFrame(rows).sort_values(["occurrences", "size"], ascending=False).reset_index(drop=True)


def difference(H1: Hypergraph, H2: Hypergraph, labels=("first", "second")) -> Hypergraph:
    """Union of two hypergraphs with ``edge_data["status"]`` = ``both`` / ``only first`` / ``only second``.

    Hyperedges are matched by their vertex sets. The weights of the result are
    the weights in ``H1`` (``both`` and ``only first``) or ``H2``.
    """
    s1 = dict(zip(H1.edge_sets(), zip(H1.edges, H1.weights, strict=True), strict=False))
    s2 = dict(zip(H2.edge_sets(), zip(H2.edges, H2.weights, strict=True), strict=False))
    edges, w, status, lab = [], [], [], []
    for s, (e, we) in s1.items():
        edges.append(sorted(s, key=str))
        w.append(we)
        status.append("both" if s in s2 else f"only {labels[0]}")
        lab.append(e)
    taken = set(lab)
    for s, (e, we) in s2.items():
        if s in s1:
            continue
        name = e
        while name in taken:
            name = f"{name}'"
        taken.add(name)
        edges.append(sorted(s, key=str))
        w.append(we)
        status.append(f"only {labels[1]}")
        lab.append(name)
    nodes = list(dict.fromkeys(H1.nodes + H2.nodes))
    return Hypergraph(edges, edge_labels=lab, nodes=nodes, weights=w,
                      edge_data=pd.DataFrame({"status": status}, index=lab), name="difference")


def temporal_centrality(T: TemporalHypergraph, func, **kwargs) -> pd.DataFrame:
    """Apply a vertex measure (e.g. ``hatvis.degree_centrality``) to every snapshot: time x vertices."""
    rows = {}
    for t, Ht in T.snapshots().items():
        rows[t] = func(Ht, **kwargs)
    return pd.DataFrame(rows).T.reindex(columns=T.nodes).fillna(0.0)

