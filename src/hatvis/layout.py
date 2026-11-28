r"""Vertex layouts for node-link hypergraph drawings.

* :func:`layout_similarity` — the HAT-VIS layout (Czvetkó and Abonyi 2024):
  vertex similarity, transitive closure, classical multidimensional scaling
  (or Sammon mapping); positions carry meaning, close vertices are similar;
* :func:`layout_force` — the force-directed layout of HyperGodot (Ficsor et al.
  2025): springs between every vertex and the centroid of each of its
  hyperedges, inverse-square repulsion between all vertices;
* :func:`layout_membership` — a new *membership-aware* layout of this package:
  stress majorization towards the similarity distances, interleaved with a
  projection step that pushes non-member vertices out of the disc of every
  hyperedge, so that hulls contain fewer foreign vertices;
* circular, grid, radial (breadth-first from the most central vertex),
  spectral and bipartite (star-expansion spring) layouts.

All functions return ``dict label -> numpy.ndarray([x, y])`` scaled to the
unit box :math:`[0,1]^2` (aspect ratio kept).
"""

from __future__ import annotations

import networkx as nx
import numpy as np
import pandas as pd

from .core import Hypergraph
from .similarity import dissimilarity

__all__ = ["classical_mds", "sammon", "layout_similarity", "layout_force", "layout_membership",
           "layout_circular", "layout_grid", "layout_radial", "layout_spectral", "layout_bipartite",
           "edge_centroids", "layout_quality", "normalize_layout"]


def normalize_layout(Y, labels, margin: float = 0.0) -> dict:
    """Scale coordinates to the unit box (keeping the aspect ratio) and return a label dict."""
    Y = np.asarray(Y, dtype=float)
    if Y.ndim == 1:
        Y = np.c_[Y, np.zeros_like(Y)]
    Y = Y - Y.min(axis=0)
    span = Y.max() if Y.size and Y.max() > 0 else 1.0
    Y = margin + (1 - 2 * margin) * Y / span
    return {lab: Y[k].copy() for k, lab in enumerate(labels)}


def classical_mds(D: np.ndarray, dim: int = 2) -> np.ndarray:
    r"""Classical (Torgerson) multidimensional scaling.

    :math:`\mathbf{G}=-\tfrac12\mathbf{J}\boldsymbol{\Delta}^{(2)}\mathbf{J}` with the centering matrix
    :math:`\mathbf{J}=\mathbf{I}-\tfrac1n\mathbf{1}\mathbf{1}^\mathsf{T}`; the configuration is
    :math:`\mathbf{Y}=\mathbf{U}_d\boldsymbol{\Lambda}_d^{1/2}` from the :math:`d` largest
    eigenpairs. Negative eigenvalues (non-Euclidean dissimilarities) are
    clipped to zero.
    """
    D = np.asarray(D, dtype=float)
    n = D.shape[0]
    J = np.eye(n) - np.ones((n, n)) / n
    G = -0.5 * J @ (D ** 2) @ J
    vals, vecs = np.linalg.eigh((G + G.T) / 2)
    idx = np.argsort(vals)[::-1][:dim]
    lam = np.clip(vals[idx], 0, None)
    Y = vecs[:, idx] * np.sqrt(lam)[None, :]
    for k in range(Y.shape[1]):  # deterministic sign
        j = np.argmax(np.abs(Y[:, k]))
        if Y[j, k] < 0:
            Y[:, k] = -Y[:, k]
    return Y


def sammon(D: np.ndarray, dim: int = 2, init=None, max_iter: int = 500, tol: float = 1e-9,
           max_halves: int = 20) -> tuple[np.ndarray, float]:
    r"""Sammon mapping (Sammon 1969) of a dissimilarity matrix.

    Minimizes :math:`E=\frac{1}{\sum_{i<j}\delta_{ij}}\sum_{i<j}\frac{(\delta_{ij}-d_{ij})^2}{\delta_{ij}}`
    with Sammon's diagonal Newton step and step halving; small
    dissimilarities are preserved more faithfully than by classical MDS.
    Returns the configuration and the final stress.
    """
    D = np.asarray(D, dtype=float)
    n = D.shape[0]
    Dm = D + np.eye(n)
    Dm[Dm < 1e-12] = 1e-12
    Dinv = 1.0 / Dm
    scale = 0.5 * D.sum()
    Y = classical_mds(D, dim) if init is None else np.asarray(init, float).copy()
    Y = Y + 1e-6 * np.random.default_rng(0).standard_normal(Y.shape)
    one = np.ones((n, dim))

    def dists(Y):
        return np.sqrt(((Y[:, None, :] - Y[None, :, :]) ** 2).sum(-1)) + np.eye(n)

    d = dists(Y)
    E = (((Dm - d) ** 2) * Dinv).sum() / (2 * scale)
    for _ in range(max_iter):
        dinv = 1.0 / d
        delta = dinv - Dinv
        deltaone = delta @ one
        g = delta @ Y - Y * deltaone
        dinv3 = dinv ** 3
        Y2 = Y ** 2
        Hs = dinv3 @ Y2 - deltaone - 2 * Y * (dinv3 @ Y) + Y2 * (dinv3 @ one)
        step = -g / np.maximum(np.abs(Hs), 1e-12)
        Y_old, E_old = Y, E
        for _h in range(max_halves):
            Y = Y_old + step
            d = dists(Y)
            E = (((Dm - d) ** 2) * Dinv).sum() / (2 * scale)
            if E < E_old:
                break
            step = 0.5 * step
        else:
            Y, E = Y_old, E_old
            break
        if E_old - E < tol:
            break
    return Y, float(E)


def layout_similarity(H: Hypergraph, measure: str = "jaccard", transitive: bool = True, method: str = "cmds",
                      weighted: bool = True, jitter: float = 0.0, random_state=None) -> dict:
    r"""Similarity-preserving layout (HAT-VIS).

    1. vertex similarity :math:`\mathbf{S}` from the (weighted) incidence rows
       (:func:`hatvis.similarity.vertex_similarity`, weighted Jaccard by default);
    2. optional max-product transitive closure (strongest chains);
    3. :math:`\boldsymbol{\Delta}=\mathbf{1}-\mathbf{S}` embedded in the plane by classical MDS
       (``method="cmds"``) or Sammon mapping (``"sammon"``).

    Identical vertices land on the same point (as two QFD parameters serving
    the same requirements with the same weights); ``jitter`` adds a small
    random displacement to separate them.
    """
    D = dissimilarity(H, measure, weighted=weighted, transitive=transitive)
    if method == "cmds":
        Y = classical_mds(D)
    elif method == "sammon":
        Y, _ = sammon(D)
    else:
        raise ValueError("method must be 'cmds' or 'sammon'")
    if jitter:
        Y = Y + jitter * np.random.default_rng(random_state).standard_normal(Y.shape) * (np.ptp(Y) or 1)
    return normalize_layout(Y, H.nodes)


def layout_force(H: Hypergraph, iterations: int = 500, repulsion: float = 250.0, spring_length: float = 30.0,
                 spring_constant: float = 0.1, damping: float = 0.9, max_step: float = 50.0, size: float = 600.0,
                 init=None, random_state=None) -> dict:
    r"""Force-directed layout of HyperGodot (Ficsor et al. 2025).

    In every iteration each vertex is pulled towards the centroid
    :math:`\mathbf{c}_e` of each of its hyperedges by a Hooke spring of rest
    length :math:`l_0` (``spring_length``) and constant :math:`k_s`, and pushed
    away from every other vertex by a force of magnitude
    :math:`k_r/\|\mathbf{p}_i-\mathbf{p}_j\|^2` (``repulsion``; the inverse-square law of the
    HyperGodot source code); positions move by the damped net force. The defaults are
    the HyperGodot configuration (500 iterations, :math:`k_r=250`, :math:`l_0=30`,
    pixel units). ``max_step`` caps a single displacement for numerical safety.
    """
    rng = np.random.default_rng(random_state)
    n = H.n_nodes
    P = rng.random((n, 2)) * size if init is None else np.array([init[v] for v in H.nodes], float) * size
    edges = [np.array([H.node_index(v) for v in m]) for _, m in H if len(m) >= 2]
    for _ in range(iterations):
        F = np.zeros_like(P)
        for e in edges:
            c = P[e].mean(axis=0)
            delta = c - P[e]
            dist = np.linalg.norm(delta, axis=1)
            ok = dist > 0
            F[e[ok]] += (delta[ok] / dist[ok, None]) * ((dist[ok] - spring_length) * spring_constant)[:, None]
        diff = P[:, None, :] - P[None, :, :]
        d2 = (diff ** 2).sum(-1)
        np.fill_diagonal(d2, np.inf)
        d2 = np.maximum(d2, 1e-6)
        F += (repulsion * diff / (d2 * np.sqrt(d2))[:, :, None]).sum(1)  # magnitude k_r / d^2
        step = F * damping
        norm = np.linalg.norm(step, axis=1, keepdims=True)
        step = np.where(norm > max_step, step * max_step / np.maximum(norm, 1e-12), step)
        P = P + step
    return normalize_layout(P, H.nodes)


def layout_circular(H: Hypergraph, order: str | list = "seriation") -> dict:
    """Vertices evenly on a circle; ``order="seriation"`` uses the barycentric order to shorten hyperedge spans."""
    if isinstance(order, str):
        if order == "seriation":
            from .seriation import seriate
            order = seriate(H, "barycentric")[0]
        else:
            order = H.nodes
    n = len(order)
    t = 2 * np.pi * np.arange(n) / max(n, 1)
    Y = np.c_[np.cos(t), np.sin(t)]
    return normalize_layout(Y, order)


def layout_grid(H: Hypergraph, order=None) -> dict:
    """Vertices on a square grid (row-major, in vertex order or the given order)."""
    order = H.nodes if order is None else order
    n = len(order)
    c = int(np.ceil(np.sqrt(n)))
    Y = np.array([[k % c, -(k // c)] for k in range(n)], float)
    return normalize_layout(Y, order)


def layout_radial(H: Hypergraph, center=None) -> dict:
    """Radial layout: the most central vertex (largest degree) in the middle, the others on rings by graph distance.

    Breadth-first levels are computed on the clique expansion, as in
    HyperGodot; unreachable vertices go to an outer ring.
    """
    from .representations import clique_expansion
    G = clique_expansion(H)
    center = H.degrees().idxmax() if center is None else center
    lev = nx.single_source_shortest_path_length(G, center)
    maxl = max(lev.values()) if lev else 0
    rings: dict[int, list] = {}
    for v in H.nodes:
        rings.setdefault(lev.get(v, maxl + 1), []).append(v)
    Y = {}
    for r, vs in rings.items():
        if r == 0:
            for v in vs:
                Y[v] = np.zeros(2)
            continue
        t = 2 * np.pi * np.arange(len(vs)) / len(vs) + 0.3 * r
        for v, a in zip(vs, t, strict=True):
            Y[v] = r * np.array([np.cos(a), np.sin(a)])
    return normalize_layout(np.array([Y[v] for v in H.nodes]), H.nodes)


def layout_spectral(H: Hypergraph, kind: str = "normalized") -> dict:
    """Coordinates from the two leading non-trivial Laplacian eigenvectors (Zhou et al. 2006)."""
    from .spectral import spectral_embedding
    E = spectral_embedding(H, 2, kind)
    return normalize_layout(E.to_numpy(), H.nodes)


def layout_bipartite(H: Hypergraph, iterations: int = 200, k: float | None = None, random_state=None,
                     return_edges: bool = False):
    """Spring layout of the star expansion; hyperedges act as hidden attractor nodes.

    ``return_edges=True`` returns ``(vertex positions, hyperedge positions)``.
    """
    from .representations import star_expansion
    G = star_expansion(H)
    pos = nx.spring_layout(G, k=k, iterations=iterations, seed=random_state, weight=None)
    labels = list(G.nodes)
    allpos = normalize_layout(np.array([pos[u] for u in labels]), labels)
    vp = {v: allpos[v] for v in H.nodes}
    if not return_edges:
        return vp
    ep = {}
    for u, d in G.nodes(data=True):
        if d.get("kind") == "edge":
            ep[d["label"]] = allpos[u]
    return vp, ep


def edge_centroids(H: Hypergraph, pos: dict) -> dict:
    """Centroid of the member positions of every non-empty hyperedge."""
    return {e: np.mean([pos[v] for v in m], axis=0) for e, m in H if len(m)}


def _intrusions(Y, edges, pad):
    from matplotlib.path import Path

    from .plotting.geometry import padded_hull
    Yn = Y - Y.min(axis=0)
    Yn = Yn / max(Yn.max(), 1e-12)
    n = len(Y)
    total = 0
    for e in edges:
        others = np.setdiff1d(np.arange(n), e)
        if others.size:
            total += int(Path(padded_hull(Yn[e], pad)).contains_points(Yn[others]).sum())
    return total


def layout_membership(H: Hypergraph, init: str | dict = "similarity", n_iter: int = 300, strength: float = 0.25,
                      margin: float = 0.04, measure: str = "jaccard", transitive: bool = True, check_every: int = 10,
                      pad: float = 0.02, random_state=None) -> dict:
    r"""Membership-aware layout (new in hatvis).

    Each iteration performs one SMACOF step of stress majorization towards the
    similarity dissimilarities :math:`\delta_{ij}` (de Leeuw 1977; Gansner,
    Koren and North 2004), followed by a projection step: for every hyperedge
    :math:`e` with centroid :math:`\mathbf{c}_e` and radius
    :math:`\rho_e=\max_{j\in e}\|\mathbf{y}_j-\mathbf{c}_e\|+\text{margin}`, every
    non-member inside the disc is moved a fraction ``strength`` of the way to
    its boundary. Every ``check_every`` iterations the number of intrusions
    (non-members inside the padded convex hull of a hyperedge, see
    :func:`layout_quality`) is counted, and the iterate with the fewest
    intrusions (ties: the later one) is returned. The positions therefore keep
    the meaning of the HAT-VIS layout while hulls enclose fewer foreign
    vertices; ``init`` may also be a layout dict (e.g. a Sammon mapping).
    """
    D = dissimilarity(H, measure, transitive=transitive)
    n = H.n_nodes
    if isinstance(init, dict):
        Y = np.array([init[v] for v in H.nodes], float)
    elif init == "similarity":
        Y = classical_mds(D)
    else:
        Y = np.random.default_rng(random_state).random((n, 2))
    Y = Y + 1e-4 * np.random.default_rng(random_state).standard_normal(Y.shape)
    Y = Y / max(np.ptp(Y), 1e-9)
    Dt = D / max(D.max(), 1e-12)
    edges = [np.array([H.node_index(v) for v in m]) for _, m in H if len(m) >= 2]
    member = [set(e.tolist()) for e in edges]
    best_Y, best_I = Y.copy(), _intrusions(Y, edges, pad)
    for it in range(1, n_iter + 1):
        dist = np.sqrt(((Y[:, None, :] - Y[None, :, :]) ** 2).sum(-1))
        with np.errstate(divide="ignore", invalid="ignore"):
            Bm = -np.where(dist > 1e-12, Dt / dist, 0.0)
        np.fill_diagonal(Bm, 0)
        np.fill_diagonal(Bm, -Bm.sum(axis=1))
        Y = Bm @ Y / n  # Guttman transform (unit weights)
        for e, mem in zip(edges, member, strict=True):
            c = Y[e].mean(axis=0)
            rho = np.max(np.linalg.norm(Y[e] - c, axis=1)) + margin
            dv = Y - c
            dd = np.linalg.norm(dv, axis=1)
            inside = np.where((dd < rho) & (dd > 1e-12))[0]
            for i in inside:
                if i in mem:
                    continue
                target = c + dv[i] / dd[i] * rho
                Y[i] = Y[i] + strength * (target - Y[i])
        if it % check_every == 0 or it == n_iter:
            I_ = _intrusions(Y, edges, pad)
            if I_ <= best_I:
                best_Y, best_I = Y.copy(), I_
    return normalize_layout(best_Y, H.nodes)


def layout_quality(H: Hypergraph, pos: dict, pad: float = 0.02, measure: str = "jaccard",
                   transitive: bool = True) -> pd.Series:
    r"""Quality of a layout for hypergraph drawing.

    * ``stress`` – normalized stress :math:`\sum(d_{ij}-\alpha\delta_{ij})^2/\sum d_{ij}^2` after the
      optimal scaling :math:`\alpha`, against the similarity dissimilarities;
    * ``intrusions`` – number of (vertex, hyperedge) pairs in which a
      non-member lies inside the padded convex hull of the hyperedge;
    * ``hyperedges with intrusions`` – their number of distinct hyperedges;
    * ``mean hull area`` – average area of the padded hulls.
    """
    from matplotlib.path import Path

    from .plotting.geometry import padded_hull, polygon_area
    D = dissimilarity(H, measure, transitive=transitive)
    Y = np.array([pos[v] for v in H.nodes])
    d = np.sqrt(((Y[:, None, :] - Y[None, :, :]) ** 2).sum(-1))
    iu = np.triu_indices(H.n_nodes, 1)
    a = (d[iu] @ D[iu]) / max(D[iu] @ D[iu], 1e-12)
    stress = float(((d[iu] - a * D[iu]) ** 2).sum() / max((d[iu] ** 2).sum(), 1e-12))
    intr, bad, areas = 0, 0, []
    for _, mem in H:
        if len(mem) < 2:
            continue
        P = np.array([pos[v] for v in mem])
        hull = padded_hull(P, pad)
        areas.append(polygon_area(hull))
        path = Path(hull)
        others = [v for v in H.nodes if v not in set(mem)]
        if not others:
            continue
        inside = path.contains_points(np.array([pos[v] for v in others]))
        intr += int(inside.sum())
        bad += int(inside.any())
    return pd.Series({"stress": stress, "intrusions": intr, "hyperedges with intrusions": bad,
                      "mean hull area": float(np.mean(areas)) if areas else 0.0})
