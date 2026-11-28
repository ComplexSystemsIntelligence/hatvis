r"""Geometric primitives for drawing hyperedges.

* :func:`convex_hull` — Andrew's monotone chain algorithm, :math:`O(n\log n)`;
* :func:`padded_hull` — the HyperGodot construction: points on a circle
  around every member vertex, then the convex hull of all these points, so
  that one- and two-vertex hyperedges also get a proper outline;
* :func:`smooth_closed_curve` — Chaikin corner cutting for rounded outlines;
* :func:`min_volume_ellipse` — minimum-volume enclosing ellipse (Khachiyan's
  algorithm), the bounding ellipses of the HAT-VIS scripts;
* :func:`minimum_spanning_segments` — the minimum spanning tree that HAT-VIS
  draws inside every hyperedge;
* :func:`isocontour` — a Bubble Sets-like implicit outline (Collins et al. 2009)
  from a sum of kernels centred on the members.
"""

from __future__ import annotations

import numpy as np

__all__ = ["convex_hull", "padded_hull", "smooth_closed_curve", "polygon_area", "min_volume_ellipse",
           "ellipse_points", "minimum_spanning_segments", "isocontour"]


def _cross(o, a, b) -> float:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def convex_hull(points) -> np.ndarray:
    """Convex hull vertices in counter-clockwise order (Andrew's monotone chain).

    Collinear and duplicate points are removed. Returns an ``(h, 2)`` array
    (``h`` may be 1 or 2 for degenerate input).

    >>> convex_hull([[0, 0], [1, 0], [1, 1], [0, 1], [0.5, 0.5]]).tolist()
    [[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]]
    """
    pts = sorted({(float(x), float(y)) for x, y in np.asarray(points, float)})
    if len(pts) <= 2:
        return np.array(pts)
    lower: list = []
    for p in pts:
        while len(lower) >= 2 and _cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper: list = []
    for p in reversed(pts):
        while len(upper) >= 2 and _cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return np.array(lower[:-1] + upper[:-1])


def padded_hull(points, pad, n_circle: int = 24) -> np.ndarray:
    """Convex hull of circles of radius ``pad`` around the points (HyperGodot style).

    ``pad`` may be a scalar or one radius per point. The result is a closed
    polygon (first point repeated at the end).
    """
    P = np.atleast_2d(np.asarray(points, float))
    r = np.broadcast_to(np.asarray(pad, float), (P.shape[0],))
    t = np.linspace(0, 2 * np.pi, n_circle, endpoint=False)
    circ = np.c_[np.cos(t), np.sin(t)]
    cloud = (P[:, None, :] + r[:, None, None] * circ[None, :, :]).reshape(-1, 2)
    h = convex_hull(cloud)
    return np.vstack([h, h[:1]])


def smooth_closed_curve(poly, iterations: int = 2) -> np.ndarray:
    """Chaikin corner cutting of a closed polygon (rounded hull outlines)."""
    P = np.asarray(poly, float)
    if np.allclose(P[0], P[-1]):
        P = P[:-1]
    for _ in range(iterations):
        Q = 0.75 * P + 0.25 * np.roll(P, -1, axis=0)
        R = 0.25 * P + 0.75 * np.roll(P, -1, axis=0)
        P = np.empty((2 * len(Q), 2))
        P[0::2], P[1::2] = Q, R
    return np.vstack([P, P[:1]])


def polygon_area(poly) -> float:
    """Area of a simple polygon (shoelace formula)."""
    P = np.asarray(poly, float)
    x, y = P[:, 0], P[:, 1]
    return float(0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))))


def min_volume_ellipse(points, tol: float = 1e-3, max_iter: int = 1000) -> tuple[np.ndarray, np.ndarray]:
    r"""Minimum-volume enclosing ellipse of a point set.

    The ellipse is :math:`\{\mathbf{x}:(\mathbf{x}-\mathbf{c})^\mathsf{T}\mathbf{A}(\mathbf{x}-\mathbf{c})\le1\}`.

    Khachiyan's barycentric coordinate-ascent algorithm (Khachiyan 1996;
    Todd and Yildirim 2007). Needs at least three affinely independent points;
    otherwise a small circle/segment-shaped ellipse is returned.
    """
    P = np.asarray(points, float)
    n, d = P.shape
    if n < d + 1 or np.linalg.matrix_rank(P - P.mean(0)) < d:
        c = P.mean(axis=0)
        span = max(np.ptp(P, axis=0).max(), 1e-3)
        return np.eye(d) / (0.5 * span + 1e-3) ** 2, c
    Q = np.vstack([P.T, np.ones(n)])
    u = np.ones(n) / n
    for _ in range(max_iter):
        X = Q @ np.diag(u) @ Q.T
        M = np.einsum("ij,ji->i", Q.T @ np.linalg.inv(X), Q)
        j = int(np.argmax(M))
        step = (M[j] - d - 1) / ((d + 1) * (M[j] - 1))
        new = (1 - step) * u
        new[j] += step
        if np.linalg.norm(new - u) < tol:
            u = new
            break
        u = new
    c = P.T @ u
    A = np.linalg.inv(P.T @ np.diag(u) @ P - np.outer(c, c)) / d
    return A, c


def ellipse_points(A, c, n: int = 60, scale: float = 1.0) -> np.ndarray:
    """Boundary points (a closed curve) of the ellipse returned by :func:`min_volume_ellipse`."""
    vals, vecs = np.linalg.eigh(A)
    t = np.linspace(0, 2 * np.pi, n)
    circ = np.c_[np.cos(t), np.sin(t)] * (scale / np.sqrt(np.maximum(vals, 1e-12)))[None, :]
    return circ @ vecs.T + np.asarray(c)[None, :]


def minimum_spanning_segments(points, dissim=None) -> list[tuple[int, int]]:
    """Edges of the minimum spanning tree of a point set (Prim's algorithm).

    ``dissim`` is an optional dissimilarity matrix of the points (HAT-VIS uses
    :math:`1-s_{ij}`); by default Euclidean distances are used. Pairs with
    infinite dissimilarity are not connected (a forest is returned).
    """
    P = np.asarray(points, float)
    n = len(P)
    if n < 2:
        return []
    W = np.sqrt(((P[:, None, :] - P[None, :, :]) ** 2).sum(-1)) if dissim is None else np.asarray(dissim, float)
    in_tree = np.zeros(n, bool)
    best = np.full(n, np.inf)
    parent = np.full(n, -1)
    edges = []
    for _ in range(n):
        cand = np.where(~in_tree)[0]
        if not cand.size:
            break
        k = cand[np.argmin(best[cand])]
        if not np.isfinite(best[k]) and in_tree.any():
            best[k] = 0  # start a new tree of the forest
            parent[k] = -1
        in_tree[k] = True
        if parent[k] >= 0:
            edges.append((int(parent[k]), int(k)))
        upd = (~in_tree) & (W[k] < best)
        best[upd] = W[k][upd]
        parent[upd] = k
    return edges


def isocontour(points, others=None, sigma: float = 0.05, level: float = 0.5, grid: int = 160,
               negative: float = 0.6, bounds=None) -> list[np.ndarray]:
    r"""Implicit outline of a point set (in the spirit of Bubble Sets, Collins et al. 2009).

    The field :math:`f(\mathbf{x})=\sum_{i\in e}k(\mathbf{x}-\mathbf{y}_i)-\eta\sum_{j\notin e}k(\mathbf{x}-\mathbf{y}_j)`
    with Gaussian kernels of width :math:`\sigma` is thresholded at
    ``level`` (relative to the kernel peak); non-members (``others``) push the
    outline away with weight :math:`\eta` (``negative``). Returns the contour
    polygons (closed) that contain at least one member.
    """
    import contourpy
    from matplotlib.path import Path

    P = np.atleast_2d(np.asarray(points, float))
    O = np.zeros((0, 2)) if others is None or len(others) == 0 else np.atleast_2d(np.asarray(others, float))
    if bounds is None:
        allp = np.vstack([P, O]) if len(O) else P
        lo = allp.min(0) - 4 * sigma
        hi = allp.max(0) + 4 * sigma
    else:
        lo, hi = np.asarray(bounds[0], float), np.asarray(bounds[1], float)
    xs = np.linspace(lo[0], hi[0], grid)
    ys = np.linspace(lo[1], hi[1], grid)
    X, Y = np.meshgrid(xs, ys)
    F = np.zeros_like(X)
    for p in P:
        F += np.exp(-((X - p[0]) ** 2 + (Y - p[1]) ** 2) / (2 * sigma ** 2))
    for q in O:
        F -= negative * np.exp(-((X - q[0]) ** 2 + (Y - q[1]) ** 2) / (2 * (0.6 * sigma) ** 2))
    # connect the members: add kernels along the minimum spanning tree
    for a, b in minimum_spanning_segments(P):
        for t in np.linspace(0, 1, 12)[1:-1]:
            m = P[a] * (1 - t) + P[b] * t
            F += 0.8 * np.exp(-((X - m[0]) ** 2 + (Y - m[1]) ** 2) / (2 * (0.6 * sigma) ** 2))
    out = []
    for poly in contourpy.contour_generator(X, Y, F).lines(level):
        if len(poly) < 4:
            continue
        if Path(poly).contains_points(P).any():
            out.append(np.vstack([poly, poly[:1]]))
    return out
