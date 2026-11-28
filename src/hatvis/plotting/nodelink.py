"""Node-link and set-based drawings of hypergraphs."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, PathPatch, Polygon
from matplotlib.path import Path

from ..core import Hypergraph
from ..layout import (
    layout_bipartite,
    layout_circular,
    layout_force,
    layout_grid,
    layout_membership,
    layout_radial,
    layout_similarity,
    layout_spectral,
)
from ._style import BRAND, GRAY, INK, LINESTYLES, MARKERS, PALETTE, color_cycle, get_ax, scale_values
from .geometry import (
    ellipse_points,
    isocontour,
    min_volume_ellipse,
    minimum_spanning_segments,
    padded_hull,
    smooth_closed_curve,
)

__all__ = ["draw_hypergraph", "draw_hatvis", "draw_bipartite", "draw_clique", "draw_line_graph",
           "draw_circular", "draw_primal_dual", "resolve_layout"]

_LAYOUTS = {"similarity": layout_similarity, "force": layout_force, "membership": layout_membership,
            "circular": layout_circular, "spectral": layout_spectral, "radial": layout_radial,
            "bipartite": layout_bipartite, "grid": layout_grid}


def resolve_layout(H: Hypergraph, pos=None, layout: str = "similarity", random_state=0) -> dict:
    """Return ``pos`` if given, otherwise compute the named layout."""
    if pos is not None:
        return pos
    f = _LAYOUTS[layout]
    try:
        return f(H, random_state=random_state)
    except TypeError:
        return f(H)


def _categorical(values, labels, palette=None) -> dict:
    vals = pd.Series(values, index=labels) if not isinstance(values, pd.Series) else values.reindex(labels)
    cats = list(dict.fromkeys(vals.dropna().tolist()))
    pal = color_cycle(len(cats)) if palette is None else palette
    cmap = {c: pal[k % len(pal)] for k, c in enumerate(cats)}
    return {lab: cmap.get(vals[lab], GRAY) for lab in labels}


def _edge_colors(H, edge_color) -> dict:
    if edge_color is None:
        return dict(zip(H.edges, color_cycle(H.n_edges), strict=True))
    if isinstance(edge_color, str) and edge_color in H.edge_data:
        return _categorical(H.edge_data[edge_color], H.edges)
    if isinstance(edge_color, str):
        return dict.fromkeys(H.edges, edge_color)
    if isinstance(edge_color, dict):
        return {e: edge_color.get(e, GRAY) for e in H.edges}
    if isinstance(edge_color, pd.Series):
        if edge_color.dtype.kind in "if" and edge_color.nunique() > 12:
            cm = plt.get_cmap("viridis")
            v = scale_values(edge_color.reindex(H.edges).to_numpy(), 0, 1)
            return {e: cm(x) for e, x in zip(H.edges, v, strict=True)}
        return _categorical(edge_color, H.edges)
    return dict(zip(H.edges, list(edge_color), strict=True))


def _node_colors(H, node_color, labels=None) -> dict:
    labels = H.nodes if labels is None else labels
    if node_color is None:
        return dict.fromkeys(labels, INK)
    if isinstance(node_color, str) and node_color in H.node_data:
        return _categorical(H.node_data[node_color], labels)
    if isinstance(node_color, str):
        return dict.fromkeys(labels, node_color)
    if isinstance(node_color, dict):
        return {v: node_color.get(v, GRAY) for v in labels}
    s = pd.Series(node_color, index=labels) if not isinstance(node_color, pd.Series) else node_color
    s = s.reindex(labels)
    if s.dtype.kind == "f" and s.nunique() > 8:
        cm = plt.get_cmap("viridis")
        v = scale_values(s.to_numpy(), 0, 1)
        return {u: cm(x) for u, x in zip(labels, v, strict=True)}
    return _categorical(s, labels)


def _sizes(H, node_size, size_by, lo=30, hi=200) -> dict:
    if node_size is not None:
        if np.isscalar(node_size):
            return dict.fromkeys(H.nodes, float(node_size))
        s = pd.Series(node_size).reindex(H.nodes).fillna(0).to_numpy(float)
        return dict(zip(H.nodes, scale_values(s, lo, hi), strict=True))
    if isinstance(size_by, pd.Series):
        return dict(zip(H.nodes, scale_values(size_by.reindex(H.nodes).fillna(0).to_numpy(float), lo, hi),
                        strict=True))
    if isinstance(size_by, str) and size_by == "degree":
        d = H.degrees().to_numpy(float)
        # HyperGodot: radius = base + gain * centrality / max
        return dict(zip(H.nodes, lo + (hi - lo) * d / max(d.max(), 1), strict=True))
    return dict.fromkeys(H.nodes, (lo + hi) / 3)


def _widths(H, edge_width, width_by, lo=1.0, hi=3.5) -> dict:
    if edge_width is not None:
        if np.isscalar(edge_width):
            return dict.fromkeys(H.edges, float(edge_width))
        s = pd.Series(edge_width).reindex(H.edges).fillna(0).to_numpy(float)
        return dict(zip(H.edges, scale_values(s, lo, hi), strict=True))
    if isinstance(width_by, pd.Series):
        return dict(zip(H.edges, scale_values(width_by.reindex(H.edges).fillna(0).to_numpy(float), lo, hi),
                        strict=True))
    if isinstance(width_by, str) and width_by == "weight" and np.ptp(H.weights) > 0:
        return dict(zip(H.edges, scale_values(H.weights, lo, hi), strict=True))
    return dict.fromkeys(H.edges, 1.6)


def _group_styles(H, group, group_styles):
    if group is None or group not in H.edge_data:
        return dict.fromkeys(H.edges, "-"), {}
    vals = H.edge_data[group]
    cats = list(dict.fromkeys(vals.dropna().tolist()))
    styles = group_styles or {c: LINESTYLES[k % len(LINESTYLES)] for k, c in enumerate(cats)}
    return {e: styles.get(vals[e], "-") for e in H.edges}, styles


def draw_hypergraph(H: Hypergraph, pos: dict | None = None, *, layout: str = "similarity", style: str = "hull",
                    ax=None, node_color=None, node_size=None, size_by="degree", edge_color=None, edge_width=None,
                    width_by="weight", group: str | None = None, group_styles: dict | None = None,
                    fill: bool = True, alpha: float = 0.13, pad: float = 0.03, pad_step: float = 0.45,
                    labels: bool = True, label_size: float = 9, edge_labels: bool = False, legend=None,
                    edges=None, highlight=None, random_state=0, title: str | None = None):
    """Draw a hypergraph as vertices with hyperedge outlines.

    Parameters
    ----------
    H : Hypergraph
    pos : dict, optional
        Vertex positions; otherwise the named ``layout`` is computed
        (``"similarity"`` = HAT-VIS, ``"force"`` = HyperGodot, ``"membership"``,
        ``"circular"``, ``"spectral"``, ``"radial"``, ``"bipartite"``, ``"grid"``).
    style : str
        ``"hull"`` – padded convex hulls with concentric padding per vertex
        (HyperGodot); ``"smooth"`` – the same with rounded corners; ``"bubble"``
        – implicit isocontours that avoid non-members; ``"ellipse"`` –
        minimum-volume enclosing ellipses; ``"polygon"`` – filled convex polygons
        of the members (no padding); ``"star"`` – spokes from a hyperedge hub
        (the extra-node / star-expansion drawing); ``"mst"`` – minimum spanning
        tree of the members.
    node_color, node_size, size_by : vertex colors (value, mapping, Series or a
        ``node_data`` column) and sizes (``size_by="degree"`` scales with the degree).
    edge_color, edge_width, width_by : hyperedge colors (``None``: palette, or an
        ``edge_data`` column for categorical colors) and line widths
        (``width_by="weight"`` or a Series such as a centrality).
    group : str, optional
        ``edge_data`` column whose values select the line style (solid, dashed,
        ...), the comparative view of HyperGodot.
    edges : list, optional
        Draw only these hyperedges (vertices are all drawn).
    highlight : vertex label, optional
        Draw only the hyperedges that contain this vertex in color, the others
        in light gray (the vertex filter of HyperGodot / ego view of HAT-VIS).
    """
    ax = get_ax(ax)
    pos = resolve_layout(H, pos, layout, random_state)
    ecol = _edge_colors(H, edge_color)
    width = _widths(H, edge_width, width_by)
    ls, gstyles = _group_styles(H, group, group_styles)
    sizes_n = _sizes(H, node_size, size_by)
    ncol = _node_colors(H, node_color)
    ed = H.edge_dict()
    draw_edges = [e for e in H.edges if (edges is None or e in set(edges)) and len(ed[e])]
    focus = set(H.memberships(highlight)) if highlight is not None else None
    order = sorted(draw_edges, key=lambda e: len(ed[e]))
    layer = dict.fromkeys(H.nodes, 0)
    allp = np.array([pos[v] for v in H.nodes])
    span = max(np.ptp(allp), 1e-9) if len(allp) else 1.0
    pad_abs = pad * span
    for rank, e in enumerate(order):
        mem = ed[e]
        P = np.array([pos[v] for v in mem])
        pads = np.array([pad_abs * (1 + pad_step * layer[v]) for v in mem])
        for v in mem:
            layer[v] += 1
        col = ecol[e] if (focus is None or e in focus) else "#C9CED6"
        lw = width[e]
        z = 2 + (len(order) - rank) * 0.01
        if style in ("hull", "smooth"):
            poly = padded_hull(P, pads)
            if style == "smooth":
                poly = smooth_closed_curve(poly, 2)
            _poly(ax, poly, col, lw, ls[e], fill, alpha, z)
        elif style == "ellipse":
            pts = padded_hull(P, pads, 12)[:-1]
            A, c = min_volume_ellipse(pts)
            _poly(ax, ellipse_points(A, c, 80), col, lw, ls[e], fill, alpha, z)
        elif style == "bubble":
            others = np.array([pos[v] for v in H.nodes if v not in set(mem)])
            for poly in isocontour(P, others, sigma=1.4 * pad_abs, level=0.35):
                _poly(ax, poly, col, lw, ls[e], fill, alpha, z)
        elif style == "polygon":
            if len(P) >= 3:
                from .geometry import convex_hull
                h = convex_hull(P)
                _poly(ax, np.vstack([h, h[:1]]), col, lw, ls[e], fill, max(alpha, 0.25), z)
            elif len(P) == 2:
                ax.plot(P[:, 0], P[:, 1], color=col, lw=lw + 1.5, ls=ls[e], zorder=z, solid_capstyle="round")
            else:
                ax.scatter(*P[0], s=sizes_n[mem[0]] * 3, facecolors="none", edgecolors=col, lw=lw, zorder=z)
        elif style == "star":
            c = P.mean(axis=0)
            for p in P:
                ax.plot([c[0], p[0]], [c[1], p[1]], color=col, lw=lw, ls=ls[e], zorder=z)
            ax.scatter([c[0]], [c[1]], marker="s", s=22, color=col, zorder=z + 0.5, edgecolors="white", lw=0.5)
        elif style == "mst":
            for a, b in minimum_spanning_segments(P):
                ax.plot(P[[a, b], 0], P[[a, b], 1], color=col, lw=lw + 0.8, ls=ls[e], zorder=z,
                        solid_capstyle="round")
        else:
            raise ValueError(f"unknown style {style!r}")
        if edge_labels:
            top = P[np.argmax(P[:, 1])]
            ax.text(top[0], top[1] + pads.max() * 1.15, str(e), color=col, fontsize=label_size - 1,
                    ha="center", va="bottom", zorder=10)
    xy = np.array([pos[v] for v in H.nodes])
    if len(xy):
        ax.scatter(xy[:, 0], xy[:, 1], s=[sizes_n[v] for v in H.nodes], c=[ncol[v] for v in H.nodes],
                   zorder=20, edgecolors="white", linewidths=0.8)
    if labels:
        annotate_nodes(ax, pos, H.nodes, size=label_size)
    if legend is None:
        legend = bool(gstyles) or H.n_edges <= 12
    if legend:
        handles = []
        if gstyles:
            handles += [Line2D([], [], color=GRAY, ls=s, lw=1.6, label=str(g)) for g, s in gstyles.items()]
        if H.n_edges <= 12 and edge_color is None:
            handles += [Patch(facecolor=ecol[e], alpha=0.6, label=str(e)) for e in draw_edges]
        if handles:
            ax.legend(handles=handles, loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False, fontsize=8)
    ax.set_aspect("equal")
    ax.autoscale_view()
    ax.margins(0.08)
    ax.axis("off")
    if title:
        ax.set_title(title)
    return ax


def annotate_nodes(ax, pos, labels, names=None, size=9, color=INK, offset=(4, 4), bold=None, z=21):
    """Annotate vertices; vertices at (nearly) the same position get one joined label."""
    names = names or {}
    pts = np.array([pos[v] for v in labels]) if len(labels) else np.zeros((0, 2))
    span = max(np.ptp(pts), 1e-9) if len(pts) else 1.0
    done = set()
    for k, v in enumerate(labels):
        if v in done:
            continue
        same = [u for j, u in enumerate(labels) if u not in done and np.linalg.norm(pts[j] - pts[k]) < 1e-3 * span]
        done.update(same)
        text = ", ".join(str(names.get(u, u)) for u in same)
        ax.annotate(text, pos[v], xytext=offset, textcoords="offset points", fontsize=size, color=color, zorder=z,
                    fontweight="bold" if (bold is not None and bold in same) else None)


def _poly(ax, poly, col, lw, ls, fill, alpha, z):
    if fill:
        ax.add_patch(Polygon(poly, closed=True, facecolor=col, edgecolor="none", alpha=alpha, zorder=z))
    ax.add_patch(Polygon(poly, closed=True, facecolor="none", edgecolor=col, lw=lw, ls=ls, zorder=z + 0.001))


def draw_hatvis(H: Hypergraph, pos: dict | None = None, *, ax=None, measure: str = "jaccard",
                transitive: bool = True, mode: str = "mst", ego=None, width_by=None, size_by=None,
                offset: float = 0.006, node_names: dict | None = None, legend: bool = True,
                label_size: float = 9, title: str | None = None):
    """The HAT-VIS drawing (Czvetkó and Abonyi 2024).

    Vertices are placed by :func:`hatvis.layout.layout_similarity`; inside
    every hyperedge the members are joined by a minimum spanning tree of the
    vertex dissimilarities :math:`1-s_{ij}` (lines in the hyperedge color, with
    a hyperedge-specific line style and marker, and a small offset so that
    coinciding segments remain visible).

    ``mode="labels"`` instead annotates every vertex with the hyperedges it
    belongs to (useful for crowded data); ``ego=v`` shows only the hyperedges
    containing ``v`` (ego-network view). ``width_by`` / ``size_by`` take
    hyperedge / vertex centralities for the line widths and marker sizes.
    """
    from ..similarity import vertex_similarity
    ax = get_ax(ax)
    pos = layout_similarity(H, measure, transitive=transitive) if pos is None else pos
    S = vertex_similarity(H, measure)
    Dm = np.where(S > 0, 1 - S, np.inf)
    edges = list(H.edges) if ego is None else list(H.memberships(ego))
    shown_nodes = list(H.nodes) if ego is None else list(dict.fromkeys(v for e in edges for v in H.members(e)))
    cols = color_cycle(H.n_edges)
    ecol = dict(zip(H.edges, cols, strict=True))
    widths = _widths(H, None, width_by if width_by is not None else "weight", 1.2, 4.5)
    sizes_n = _sizes(H, None, size_by if size_by is not None else "degree", 40, 260)
    names = node_names or {}
    handles = []
    if mode == "mst":
        for _k, e in enumerate(edges):
            mem = H.members(e)
            idx = [H.node_index(v) for v in mem]
            P = np.array([pos[v] for v in mem]) + np.array([0.0, offset * (H.edge_index(e) - H.n_edges / 2)])
            col = ecol[e]
            lsk = LINESTYLES[H.edge_index(e) % len(LINESTYLES)]
            mk = MARKERS[H.edge_index(e) % len(MARKERS)]
            for a, b in minimum_spanning_segments(P, Dm[np.ix_(idx, idx)]):
                ax.plot(P[[a, b], 0], P[[a, b], 1], color=col, lw=widths[e], ls=lsk, alpha=0.85, zorder=3,
                        solid_capstyle="round")
            ax.scatter(P[:, 0], P[:, 1], marker=mk, s=28, color=col, zorder=4)
            handles.append(Line2D([], [], color=col, ls=lsk, marker=mk, lw=2, label=str(e)))
    elif mode == "labels":
        mem = H.node_dict()
        for v in shown_nodes:
            ax.annotate(", ".join(map(str, mem[v])), pos[v], xytext=(4, -10), textcoords="offset points",
                        fontsize=label_size - 2, color=GRAY, zorder=21)
    else:
        raise ValueError("mode must be 'mst' or 'labels'")
    xy = np.array([pos[v] for v in shown_nodes])
    ax.scatter(xy[:, 0], xy[:, 1], s=[sizes_n[v] for v in shown_nodes], color=BRAND, zorder=5,
               edgecolors="white", linewidths=0.8)
    annotate_nodes(ax, pos, shown_nodes, names=names, size=label_size, offset=(5, 4), bold=ego, z=6)
    if legend and handles:
        ax.legend(handles=handles, loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False, fontsize=8)
    ax.set_aspect("equal")
    ax.margins(0.1)
    ax.axis("off")
    if title:
        ax.set_title(title)
    return ax


def draw_bipartite(H: Hypergraph, pos=None, *, ax=None, layout: str = "spring", node_color=BRAND,
                   edge_node_color=None, labels: bool = True, label_size: float = 8, random_state=0, title=None):
    """Star-expansion (bipartite, extra-node) drawing: vertices as circles, hyperedges as squares.

    ``layout="spring"`` uses a spring layout of the star expansion,
    ``"columns"`` puts vertices and hyperedges in two seriated columns.
    """
    ax = get_ax(ax)
    if layout == "columns":
        from ..seriation import seriate
        rows, cols = seriate(H)
        vp = {v: np.array([0.0, -k / max(len(rows) - 1, 1)]) for k, v in enumerate(rows)}
        ep = {e: np.array([1.0, -k / max(len(cols) - 1, 1)]) for k, e in enumerate(cols)}
    else:
        vp, ep = layout_bipartite(H, random_state=random_state, return_edges=True) if pos is None else pos
    ecol = _edge_colors(H, edge_node_color)
    C = H.incidence.tocoo()
    for i, k, val in zip(C.row, C.col, C.data, strict=True):
        a, b = vp[H.nodes[i]], ep[H.edges[k]]
        ax.plot([a[0], b[0]], [a[1], b[1]], color=ecol[H.edges[k]], lw=0.8 + 0.6 * (val != 1), alpha=0.7, zorder=1)
    V = np.array([vp[v] for v in H.nodes])
    E = np.array([ep[e] for e in H.edges])
    ax.scatter(V[:, 0], V[:, 1], s=60, color=node_color, zorder=3, edgecolors="white")
    ax.scatter(E[:, 0], E[:, 1], s=55, marker="s", color=[ecol[e] for e in H.edges], zorder=3, edgecolors="white")
    if labels:
        for v in H.nodes:
            ax.annotate(str(v), vp[v], xytext=(-4 if layout == "columns" else 4, 3), textcoords="offset points",
                        fontsize=label_size, ha="right" if layout == "columns" else "left")
        for e in H.edges:
            ax.annotate(str(e), ep[e], xytext=(4, 3), textcoords="offset points", fontsize=label_size,
                        color=ecol[e])
    ax.axis("off")
    ax.margins(0.12)
    if title:
        ax.set_title(title)
    return ax


def draw_clique(H: Hypergraph, pos=None, *, ax=None, weighting: str = "count", layout: str = "similarity",
                node_color=BRAND, labels: bool = True, random_state=0, title=None):
    """Clique expansion drawn as a weighted graph (line width ~ pair weight)."""
    from ..representations import clique_expansion
    ax = get_ax(ax)
    pos = resolve_layout(H, pos, layout, random_state)
    G = clique_expansion(H, weighting)
    w = np.array([d["weight"] for _, _, d in G.edges(data=True)]) if G.number_of_edges() else np.array([])
    lw = scale_values(w, 0.6, 4.0)
    for (u, v), l_ in zip(G.edges(), lw, strict=True):
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=GRAY, lw=l_, alpha=0.6, zorder=1)
    xy = np.array([pos[v] for v in H.nodes])
    nc = _node_colors(H, node_color)
    ax.scatter(xy[:, 0], xy[:, 1], s=70, c=[nc[v] for v in H.nodes], zorder=3, edgecolors="white")
    if labels:
        for v in H.nodes:
            ax.annotate(str(v), pos[v], xytext=(4, 4), textcoords="offset points", fontsize=8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.margins(0.08)
    if title:
        ax.set_title(title)
    return ax


def draw_line_graph(H: Hypergraph, s: int = 1, *, ax=None, pos=None, edge_color=None, labels: bool = True,
                    random_state=0, title=None):
    """The :math:`s`-line graph: hyperedges as nodes (size ~ :math:`|e|`), links width ~ :math:`|e\\cap f|`."""
    import networkx as nx

    from ..representations import line_graph
    ax = get_ax(ax)
    G = line_graph(H, s=s)
    pos = nx.spring_layout(G, seed=random_state, weight="weight") if pos is None else pos
    ecol = _edge_colors(H, edge_color)
    sizes = H.edge_sizes()
    w = np.array([d["weight"] for _, _, d in G.edges(data=True)]) if G.number_of_edges() else np.array([])
    for (a, b), l_ in zip(G.edges(), scale_values(w, 0.8, 4), strict=True):
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color=GRAY, lw=l_, alpha=0.6, zorder=1)
    nodes = list(G.nodes)
    if nodes:
        xy = np.array([pos[e] for e in nodes])
        ax.scatter(xy[:, 0], xy[:, 1], s=scale_values(sizes[nodes].to_numpy(float), 60, 300),
                   c=[ecol[e] for e in nodes], marker="s", zorder=3, edgecolors="white")
        if labels:
            for e in nodes:
                ax.annotate(str(e), pos[e], xytext=(5, 4), textcoords="offset points", fontsize=8)
    ax.axis("off")
    ax.margins(0.1)
    ax.set_title(title or f"{s}-line graph")
    return ax


def draw_circular(H: Hypergraph, *, ax=None, order="seriation", edge_color=None, labels: bool = True,
                  hub_radius: float = 0.55, title=None):
    """Circular drawing: vertices on a circle, every hyperedge as a hub with curved spokes.

    The hub lies inside the circle, towards the members; spokes are quadratic
    Bézier curves. With the seriated vertex order the hyperedges stay short.
    """
    ax = get_ax(ax)
    pos = layout_circular(H, order=order)
    center = np.array([0.5, 0.5])
    ecol = _edge_colors(H, edge_color)
    for e, mem in H:
        if not mem:
            continue
        P = np.array([pos[v] for v in mem])
        c = P.mean(axis=0)
        hub = center + (c - center) * (hub_radius if len(mem) > 1 else 0.9)
        for p in P:
            ctrl = (hub + p) / 2 + (center - (hub + p) / 2) * 0.25
            path = Path([hub, ctrl, p], [Path.MOVETO, Path.CURVE3, Path.CURVE3])
            ax.add_patch(PathPatch(path, facecolor="none", edgecolor=ecol[e], lw=1.4, alpha=0.8, zorder=2))
        ax.scatter([hub[0]], [hub[1]], s=18 + 6 * len(mem), marker="o", color=ecol[e], zorder=3,
                   edgecolors="white", lw=0.5)
    xy = np.array([pos[v] for v in H.nodes])
    ax.scatter(xy[:, 0], xy[:, 1], s=55, color=INK, zorder=4, edgecolors="white")
    if labels:
        for v in H.nodes:
            d = pos[v] - center
            d = d / (np.linalg.norm(d) or 1)
            ax.text(*(pos[v] + 0.045 * d), str(v), ha="center", va="center", fontsize=8, zorder=5)
    ax.set_aspect("equal")
    ax.set_xlim(-0.08, 1.08)
    ax.set_ylim(-0.08, 1.08)
    ax.axis("off")
    if title:
        ax.set_title(title)
    return ax


def draw_primal_dual(H: Hypergraph, axes=None, *, layout: str = "similarity", style: str = "hull",
                     random_state=0, titles=("primal", "dual"), **kwargs):
    """Linked primal and dual views (after Qu, Zhang and Zhang 2022).

    The color of hyperedge :math:`e` in the primal view is the color of vertex
    :math:`e` in the dual view (and vice versa), so that the two drawings can
    be read together.
    """
    if axes is None:
        _, axes = plt.subplots(1, 2, figsize=(12, 5.2))
    ecol = dict(zip(H.edges, color_cycle(H.n_edges), strict=True))
    D = H.dual()
    vcol = dict(zip(H.nodes, [PALETTE[k % len(PALETTE)] for k in range(H.n_nodes)], strict=True)) \
        if H.n_nodes <= len(PALETTE) else dict(zip(H.nodes, color_cycle(H.n_nodes), strict=True))
    draw_hypergraph(H, layout=layout, style=style, ax=axes[0], edge_color=ecol, node_color=vcol,
                    random_state=random_state, title=titles[0], legend=False, **kwargs)
    draw_hypergraph(D, layout=layout, style=style, ax=axes[1], edge_color=vcol, node_color=ecol,
                    random_state=random_state, title=titles[1], legend=False, **kwargs)
    return axes
