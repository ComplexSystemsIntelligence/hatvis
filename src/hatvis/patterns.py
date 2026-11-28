r"""Frequent patterns and hypergraphs.

A transaction database :math:`\mathcal{T}` *is* a hypergraph: items are vertices
and every transaction is a hyperedge. Frequent itemsets are vertex sets that
are contained in many hyperedges, closed itemsets are the intents of formal
concepts, maximal frequent itemsets are dual to the minimal transversals of the
infrequent border, and association rules are hyperarcs of a directed
hypergraph. The module mines these patterns and turns them back into
hypergraphs that can be analyzed and visualized with the rest of the toolbox.
"""

from __future__ import annotations

from collections.abc import Iterable
from itertools import combinations
from math import comb

import networkx as nx
import numpy as np
import pandas as pd
from scipy import stats

from .core import DirectedHypergraph, Hypergraph

__all__ = [
    "transactions_to_hypergraph", "hypergraph_to_transactions", "frequent_itemsets", "closed_itemsets",
    "maximal_itemsets", "association_rules", "itemset_hypergraph", "rule_hypergraph", "arhp_weights",
    "validated_hyperedges", "inclusion_lattice", "formal_concepts",
]


def transactions_to_hypergraph(transactions: Iterable[Iterable], labels=None, weights=None, name=None
                               ) -> Hypergraph:
    """One hyperedge per transaction (repeated transactions stay separate hyperedges)."""
    tr = [sorted(set(t), key=str) for t in transactions]
    labels = [f"T{k + 1}" for k in range(len(tr))] if labels is None else labels
    return Hypergraph(tr, edge_labels=labels, weights=weights, name=name)


def hypergraph_to_transactions(H: Hypergraph) -> list[frozenset]:
    """Hyperedges as transactions."""
    return H.edge_sets()


def _prepare(data, weights=None):
    if isinstance(data, Hypergraph):
        tr = data.edge_sets()
        w = data.weights if weights is None else np.asarray(weights, float)
        items = list(data.nodes)
    else:
        tr = [frozenset(t) for t in data]
        w = np.ones(len(tr)) if weights is None else np.asarray(weights, float)
        items = sorted({x for t in tr for x in t}, key=str)
    tid = {it: np.array([it in t for t in tr]) for it in items}
    return tr, w, items, tid


def frequent_itemsets(data, min_support: float = 0.1, max_size: int | None = None, algorithm: str = "eclat",
                      weights=None, min_size: int = 1) -> pd.DataFrame:
    r"""Frequent itemsets of a transaction database or of a hypergraph.

    The relative support of an itemset :math:`X` is
    :math:`\operatorname{supp}(X)=\sum_{T\supseteq X}w_T/\sum_T w_T` (transaction
    weights :math:`w_T` default to 1; for a hypergraph they are the hyperedge
    weights, so collapsed multi-hyperedges count with their multiplicity).
    ``min_support`` is relative if :math:`\le 1`, otherwise an absolute count.

    ``algorithm="eclat"`` (Zaki 2000) explores the itemset lattice depth first
    with vertical tid-lists; ``"apriori"`` (Agrawal and Srikant 1994) works
    level by level and prunes candidates with an infrequent subset. Both give
    the same result. Returns a ``DataFrame`` with columns ``itemset``
    (frozenset), ``size``, ``count`` (weighted) and ``support``, sorted by
    decreasing support.
    """
    tr, w, items, tid = _prepare(data, weights)
    total = w.sum()
    thr = min_support * total if min_support <= 1 else float(min_support)
    rows: list[tuple[frozenset, float]] = []
    singles = [(it, tid[it]) for it in items if w[tid[it]].sum() >= thr - 1e-12]
    if algorithm == "eclat":
        def recurse(prefix, cands):
            for a, (it, t) in enumerate(cands):
                X = prefix | {it}
                rows.append((frozenset(X), float(w[t].sum())))
                if max_size is not None and len(X) >= max_size:
                    continue
                ext = []
                for it2, t2 in cands[a + 1:]:
                    tt = t & t2
                    if w[tt].sum() >= thr - 1e-12:
                        ext.append((it2, tt))
                if ext:
                    recurse(X, ext)
        recurse(set(), singles)
    elif algorithm == "apriori":
        level = {frozenset([it]): t for it, t in singles}
        k = 1
        while level:
            rows += [(X, float(w[t].sum())) for X, t in level.items()]
            if max_size is not None and k >= max_size:
                break
            keys = sorted(level, key=lambda s: sorted(map(str, s)))
            nxt = {}
            for i, a in enumerate(keys):
                for b in keys[i + 1:]:
                    u = a | b
                    if len(u) != k + 1 or u in nxt:
                        continue
                    if any(frozenset(s) not in level for s in combinations(u, k)):
                        continue
                    t = level[a] & level[b]
                    if w[t].sum() >= thr - 1e-12:
                        nxt[u] = t
            level = nxt
            k += 1
    else:
        raise ValueError("algorithm must be 'eclat' or 'apriori'")
    df = pd.DataFrame(rows, columns=["itemset", "count"])
    if df.empty:
        return pd.DataFrame(columns=["itemset", "size", "count", "support"])
    df["size"] = df["itemset"].map(len)
    df["support"] = df["count"] / total
    df = df[df["size"] >= min_size]
    df["_key"] = df["itemset"].map(lambda s: " ".join(sorted(map(str, s))))
    df = df.sort_values(["support", "size", "_key"], ascending=[False, True, True]).drop(columns="_key")
    return df[["itemset", "size", "count", "support"]].reset_index(drop=True)


def closed_itemsets(itemsets: pd.DataFrame) -> pd.DataFrame:
    """Closed itemsets: no proper superset has the same support (Pasquier et al. 1999)."""
    sets = list(itemsets["itemset"])
    sup = dict(zip(sets, itemsets["count"], strict=True))
    by_size = sorted(sets, key=len)
    keep = []
    for X in sets:
        closed = not any(len(Y) > len(X) and X < Y and abs(sup[Y] - sup[X]) < 1e-9 for Y in by_size)
        keep.append(closed)
    return itemsets[keep].reset_index(drop=True)


def maximal_itemsets(itemsets: pd.DataFrame) -> pd.DataFrame:
    """Maximal frequent itemsets: no proper superset is frequent."""
    sets = list(itemsets["itemset"])
    keep = [not any(X < Y for Y in sets) for X in sets]
    return itemsets[keep].reset_index(drop=True)


def association_rules(itemsets: pd.DataFrame, min_confidence: float = 0.5, max_consequent: int | None = None
                      ) -> pd.DataFrame:
    r"""Association rules :math:`A\Rightarrow C` from a table of frequent itemsets.

    Metrics: support :math:`s(A\cup C)`, confidence :math:`s(A\cup C)/s(A)`,
    lift :math:`\mathrm{conf}/s(C)`, leverage :math:`s(A\cup C)-s(A)s(C)`,
    conviction :math:`(1-s(C))/(1-\mathrm{conf})` and Zhang's metric (values in
    :math:`[-1,1]`, positive for association). The table must contain all
    frequent itemsets (not only closed ones), so that every subset is available.
    """
    sup = dict(zip(itemsets["itemset"], itemsets["support"], strict=True))
    rows = []
    for X, sX in sup.items():
        if len(X) < 2:
            continue
        for r in range(1, len(X)):
            for A in combinations(sorted(X, key=str), r):
                A = frozenset(A)
                C = X - A
                if max_consequent is not None and len(C) > max_consequent:
                    continue
                if A not in sup or C not in sup:
                    continue
                sA, sC = sup[A], sup[C]
                conf = sX / sA
                if conf < min_confidence - 1e-12:
                    continue
                lev = sX - sA * sC
                denom = max(sX * (1 - sA), sA * (sC - sX))
                rows.append({
                    "antecedent": A, "consequent": C, "support": sX, "confidence": conf,
                    "lift": conf / sC if sC else np.inf, "leverage": lev,
                    "conviction": (1 - sC) / (1 - conf) if conf < 1 else np.inf,
                    "zhang": lev / denom if denom > 0 else 0.0,
                })
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["antecedent", "consequent", "support", "confidence", "lift", "leverage",
                                     "conviction", "zhang"])
    return df.sort_values(["confidence", "support", "lift"], ascending=False).reset_index(drop=True)


def itemset_hypergraph(itemsets: pd.DataFrame, min_size: int = 2, weight: str = "support", name=None
                       ) -> Hypergraph:
    """Hypergraph whose hyperedges are itemsets (weights: support by default).

    Labels are ``I1, I2, ...`` in the order of the table; ``edge_data`` keeps
    the ``support``, ``count`` and ``size`` columns.
    """
    df = itemsets[itemsets["size"] >= min_size].reset_index(drop=True)
    labels = [f"I{k + 1}" for k in range(len(df))]
    edges = [sorted(s, key=str) for s in df["itemset"]]
    ed = df.drop(columns=["itemset"]).set_axis(labels)
    return Hypergraph(edges, edge_labels=labels, weights=df[weight].to_numpy(float), edge_data=ed, name=name)


def rule_hypergraph(rules: pd.DataFrame, weight: str = "confidence") -> DirectedHypergraph:
    """Directed hypergraph of association rules: tail = antecedent, head = consequent."""
    labels = [f"R{k + 1}" for k in range(len(rules))]
    arcs = [(sorted(a, key=str), sorted(c, key=str)) for a, c in zip(rules["antecedent"], rules["consequent"],
                                                                       strict=True)]
    ed = rules.drop(columns=["antecedent", "consequent"]).set_axis(labels)
    return DirectedHypergraph(arcs, edge_labels=labels, weights=rules[weight].to_numpy(float), edge_data=ed)


def arhp_weights(itemsets: pd.DataFrame, min_size: int = 2) -> pd.Series:
    r"""Hyperedge weights of association-rule hypergraph partitioning (Han et al. 1997).

    The weight of a frequent itemset :math:`X` is the mean confidence of the
    rules :math:`X\setminus\{i\}\Rightarrow\{i\}`, :math:`i\in X`; clustering the
    resulting weighted itemset hypergraph groups items that predict each other.
    """
    sup = dict(zip(itemsets["itemset"], itemsets["support"], strict=True))
    out = {}
    for X, sX in sup.items():
        if len(X) < min_size:
            continue
        confs = [sX / sup[X - {i}] for i in X if (X - {i}) in sup and sup[X - {i}] > 0]
        out[X] = float(np.mean(confs)) if confs else np.nan
    return pd.Series(out, name="mean confidence")


def _intersection_pmf(N: int, degrees) -> np.ndarray:
    """PMF of the size of the intersection of independent random subsets of sizes ``degrees`` of {1..N}."""
    degrees = sorted(int(d) for d in degrees)
    pmf = np.zeros(N + 1)
    pmf[degrees[0]] = 1.0
    for d in degrees[1:]:
        new = np.zeros(N + 1)
        for j in np.nonzero(pmf)[0]:
            ks = np.arange(0, min(j, d) + 1)
            new[ks] += pmf[j] * stats.hypergeom.pmf(ks, N, j, d)
        pmf = new
    return pmf


def validated_hyperedges(H: Hypergraph, alpha: float = 0.01, correction: str = "bonferroni") -> pd.DataFrame:
    r"""Statistically validated hyperedges (after Musciotto, Battiston and Mantegna 2021).

    Hyperedges of each size :math:`k` are tested separately. Within the
    :math:`N_k` hyperedges of size :math:`k`, vertex :math:`i` appears
    :math:`d_i^{(k)}` times. Under the null hypothesis the vertices choose their
    hyperedges independently at random, so the number of hyperedges shared by a
    group follows the distribution of the intersection of independent random
    subsets (an iterated hypergeometric distribution). A distinct vertex set
    that occurs :math:`n_{\mathrm{obs}}` times gets the p-value
    :math:`P(X\ge n_{\mathrm{obs}})`. ``correction``: ``"bonferroni"`` (over the
    number of possible groups :math:`\binom{n_k}{k}` of the :math:`n_k` active
    vertices — a conservative choice), ``"fdr"`` (Benjamini–Hochberg over the observed
    groups) or ``None``.

    Returns a table with the vertex set, size, multiplicity, expected value,
    p-value and the ``validated`` flag.
    """
    sizes = H.edge_sizes()
    rows = []
    for k in sorted(sizes.unique()):
        if k < 2:
            continue
        Ek = H.restrict_edges(list(sizes.index[sizes == k]))
        N = Ek.n_edges
        deg = Ek.degrees()
        groups = pd.Series([frozenset(m) for m in Ek.edge_dict().values()]).value_counts()
        active = int((deg > 0).sum())
        n_tests = comb(active, int(k)) if correction == "bonferroni" else len(groups)
        for g, nobs in groups.items():
            pmf = _intersection_pmf(N, [deg[v] for v in g])
            p = float(pmf[int(nobs):].sum())
            mean = float((np.arange(N + 1) * pmf).sum())
            rows.append({"hyperedge": g, "size": int(k), "multiplicity": int(nobs), "expected": mean,
                         "p_value": p, "tests": n_tests})
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    if correction == "fdr":
        df["validated"] = False
        for _k, sub in df.groupby("size"):
            p = sub["p_value"].sort_values()
            m = len(p)
            ok = p.to_numpy() <= alpha * np.arange(1, m + 1) / m
            if ok.any():
                last = np.max(np.nonzero(ok)[0])
                df.loc[p.index[: last + 1], "validated"] = True
    elif correction == "bonferroni":
        df["validated"] = df["p_value"] < alpha / df["tests"]
    else:
        df["validated"] = df["p_value"] < alpha
    return df.sort_values(["validated", "p_value"], ascending=[False, True]).reset_index(drop=True)


def inclusion_lattice(sets, labels=None, weights=None) -> nx.DiGraph:
    """Hasse diagram of the inclusion order of a family of sets.

    ``sets`` is a hypergraph (its hyperedges) or a sequence of sets (e.g. the
    ``itemset`` column of a frequent-itemset table). Arcs point from a set to
    its covers (minimal proper supersets). Node attributes: ``members``,
    ``size``, ``weight`` and ``level`` (= size).
    """
    if isinstance(sets, Hypergraph):
        labels = sets.edges if labels is None else labels
        weights = sets.weights if weights is None else weights
        family = sets.edge_sets()
    else:
        family = [frozenset(s) for s in sets]
        labels = [f"S{k + 1}" for k in range(len(family))] if labels is None else list(labels)
    weights = np.ones(len(family)) if weights is None else np.asarray(weights, float)
    G = nx.DiGraph()
    for lab, s, w in zip(labels, family, weights, strict=True):
        G.add_node(lab, members=tuple(sorted(s, key=str)), size=len(s), weight=float(w), level=len(s))
    idx = list(range(len(family)))
    for a in idx:
        ups = [b for b in idx if family[a] < family[b]]
        for b in ups:
            if not any(family[a] < family[c] < family[b] for c in ups if c != b):
                G.add_edge(labels[a], labels[b])
    return G


def formal_concepts(H: Hypergraph, min_extent: int = 1) -> pd.DataFrame:
    r"""Formal concepts of the incidence relation (Ganter and Wille 1999).

    Objects are the hyperedges, attributes the vertices. A concept is a pair
    (extent :math:`\subseteq E`, intent :math:`\subseteq V`) in which the intent is the set of
    vertices shared by all hyperedges of the extent and the extent is the set of
    hyperedges containing the intent. Intents are exactly the closed itemsets.
    """
    fi = frequent_itemsets(H, min_support=float(min_extent) if min_extent > 1 else 1e-12, weights=np.ones(
        H.n_edges))
    cl = closed_itemsets(fi)
    sets = H.edge_sets()
    rows = []
    for X in cl["itemset"]:
        ext = tuple(e for e, s in zip(H.edges, sets, strict=True) if X <= s)
        if len(ext) >= min_extent:
            rows.append({"intent": tuple(sorted(X, key=str)), "extent": ext, "intent size": len(X),
                         "extent size": len(ext)})
    return pd.DataFrame(rows).sort_values(["extent size", "intent size"], ascending=[False, True]).reset_index(
        drop=True)
