r"""Learning on hypergraphs.

* transductive label propagation with the normalized hypergraph operator
  (Zhou, Huang and Schölkopf 2006);
* simplified hypergraph neural network: feature propagation with the HGNN
  operator of Feng et al. (2019), followed by a linear classifier — the
  hypergraph analogue of simplified graph convolution (Wu et al. 2019);
* heuristic hyperedge prediction and its evaluation with negative sampling.
"""

from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd
import scipy.sparse as sp

from .core import Hypergraph

__all__ = ["propagation_operator", "label_spreading", "hgnn_features", "hgnn_classifier", "hyperedge_score",
           "hyperedge_prediction"]


def propagation_operator(H: Hypergraph, self_loops: bool = True) -> sp.csr_array:
    r"""Normalized propagation operator of the hypergraph.

    :math:`\boldsymbol{\Theta}=\mathbf{D}_v^{-1/2}\mathbf{B}\mathbf{W}\mathbf{D}_e^{-1}\mathbf{B}^\mathsf{T}\mathbf{D}_v^{-1/2}`.

    With ``self_loops=True`` every vertex gets an extra singleton hyperedge of
    weight 1, as is customary in HGNN implementations.
    """
    B = H.incidence
    w = H.weights
    if self_loops:
        B = sp.hstack([B, sp.eye_array(H.n_nodes)]).tocsr()
        w = np.concatenate([w, np.ones(H.n_nodes)])
    de = np.asarray(B.sum(axis=0)).ravel()
    dv = np.asarray(B @ w).ravel()
    de_inv = np.divide(1.0, de, out=np.zeros_like(de), where=de > 0)
    dv_is = np.divide(1.0, np.sqrt(dv), out=np.zeros_like(dv), where=dv > 0)
    return sp.csr_array(sp.diags_array(dv_is) @ B @ sp.diags_array(w * de_inv) @ B.T @ sp.diags_array(dv_is))


def label_spreading(H: Hypergraph, labels: pd.Series, alpha: float = 0.9,
                    class_mass_normalization: bool = False) -> pd.DataFrame:
    r"""Semi-supervised classification on a hypergraph (Zhou et al. 2006).

    ``labels`` maps a subset of the vertices to classes (missing or ``NaN``
    means unlabeled). The class scores are
    :math:`\mathbf{F}=(1-\alpha)(\mathbf{I}-\alpha\boldsymbol{\Theta})^{-1}\mathbf{Y}`, the
    minimizer of a smoothness term on the hypergraph plus a fit term. Returns
    the score matrix; ``.idxmax(axis=1)`` gives the predicted classes.

    The total score of a class grows with its number of labeled vertices, so
    an unbalanced labeled set biases the prediction towards the larger class.
    ``class_mass_normalization=True`` divides every column of
    :math:`\mathbf{F}` by its sum (class mass normalization with uniform class
    priors, after Zhu, Ghahramani and Lafferty 2003), which removes the bias.

    >>> H = Hypergraph([["a", "b", "c"], ["c", "d"], ["d", "e", "f"]])
    >>> label_spreading(H, {"a": 0, "f": 1}).idxmax(axis=1).tolist()
    [0.0, 0.0, 0.0, 1.0, 1.0, 1.0]
    """
    lab = pd.Series(labels).reindex(H.nodes)
    classes = sorted(lab.dropna().unique(), key=str)
    Y = np.zeros((H.n_nodes, len(classes)))
    for c_idx, c in enumerate(classes):
        Y[(lab == c).to_numpy(), c_idx] = 1.0
    Theta = propagation_operator(H, self_loops=False).toarray()
    F = (1 - alpha) * np.linalg.solve(np.eye(H.n_nodes) - alpha * Theta, Y)
    if class_mass_normalization:
        F = F / np.maximum(F.sum(axis=0, keepdims=True), 1e-300)
    return pd.DataFrame(F, index=H.nodes, columns=classes)


def hgnn_features(H: Hypergraph, X, n_layers: int = 2) -> np.ndarray:
    r"""Propagate vertex features, :math:`\mathbf{X}\leftarrow\boldsymbol{\Theta}^{K}\mathbf{X}` (HGNN operator, linear)."""
    X = np.asarray(X, dtype=float)
    Theta = propagation_operator(H, self_loops=True)
    for _ in range(n_layers):
        X = Theta @ X
    return X


def hgnn_classifier(H: Hypergraph, X, labels: pd.Series, n_layers: int = 2, C: float = 1.0) -> pd.Series:
    """Simplified HGNN: :func:`hgnn_features` + multinomial logistic regression trained on the labeled vertices.

    The propagated features are standardized before the regression. Returns
    the predicted class of every vertex.
    """
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    Z = StandardScaler().fit_transform(hgnn_features(H, X, n_layers))
    lab = pd.Series(labels).reindex(H.nodes)
    known = lab.notna().to_numpy()
    clf = LogisticRegression(C=C, max_iter=2000).fit(Z[known], lab[known].astype(str))
    return pd.Series(clf.predict(Z), index=H.nodes, name="predicted")


def hyperedge_score(H: Hypergraph, candidate, method: str = "mean_jaccard") -> float:
    r"""Plausibility score of a candidate vertex set as a hyperedge.

    ``"mean_jaccard"``: mean pairwise Jaccard similarity of the members'
    hyperedge sets; ``"min_cooccurrence"``: the smallest number of hyperedges
    shared by a pair of members; ``"adamic_adar"``: mean pairwise Adamic–Adar
    index on the clique expansion.
    """
    mem = H.node_dict()
    cand = [v for v in candidate if v in mem]
    if len(cand) < 2:
        return 0.0
    pairs = list(combinations(cand, 2))
    if method == "mean_jaccard":
        vals = []
        for a, b in pairs:
            A, B = set(mem[a]), set(mem[b])
            vals.append(len(A & B) / len(A | B) if A | B else 0.0)
        return float(np.mean(vals))
    if method == "min_cooccurrence":
        return float(min(len(set(mem[a]) & set(mem[b])) for a, b in pairs))
    if method == "adamic_adar":
        from .representations import clique_expansion
        G = clique_expansion(H)
        import networkx as nx
        return float(np.mean([p for _, _, p in nx.adamic_adar_index(G, pairs)]))
    raise ValueError("method must be 'mean_jaccard', 'min_cooccurrence' or 'adamic_adar'")


def hyperedge_prediction(H: Hypergraph, test_fraction: float = 0.2, method: str = "mean_jaccard",
                         negative: str = "size_matched", random_state=None) -> pd.Series:
    r"""Evaluate hyperedge prediction by hiding a fraction of the hyperedges.

    The hidden hyperedges are positives; negatives are random vertex sets of
    the same sizes (``"size_matched"``) or *clique negatives*: random vertex
    sets taken from the clique expansion neighbourhood of a positive
    (``"motif"``, harder; cf. Yoon et al. 2020). Scores are computed on the
    remaining hypergraph; the function returns the ROC AUC and the average
    precision.
    """
    from sklearn.metrics import average_precision_score, roc_auc_score
    rng = np.random.default_rng(random_state)
    m = H.n_edges
    test = rng.choice(m, size=max(1, int(test_fraction * m)), replace=False)
    train = np.setdiff1d(np.arange(m), test)
    Htr = H.restrict_edges([H.edges[k] for k in train])
    pos = [H.members(H.edges[k]) for k in test]
    existing = set(H.edge_sets())
    neg = []
    nodes = H.nodes
    nb = None
    if negative == "motif":
        from .representations import clique_expansion
        G = clique_expansion(H)
        nb = {v: list(G.neighbors(v)) for v in nodes}
    for p in pos:
        for _ in range(100):
            if negative == "motif":
                seed = p[rng.integers(len(p))]
                pool = list({seed} | set(nb[seed]))
                if len(pool) < len(p):
                    pool = nodes
            else:
                pool = nodes
            c = frozenset(rng.choice(pool, size=len(p), replace=False))
            if c not in existing:
                neg.append(tuple(c))
                break
    y = np.r_[np.ones(len(pos)), np.zeros(len(neg))]
    s = np.array([hyperedge_score(Htr, c, method) for c in pos + neg])
    return pd.Series({"AUC": roc_auc_score(y, s), "AP": average_precision_score(y, s),
                      "positives": len(pos), "negatives": len(neg)})
