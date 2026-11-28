"""Plots of analysis results: distributions, s-profiles, rankings, lattices, motifs, temporal activity."""

from __future__ import annotations

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd

from ..core import Hypergraph, TemporalHypergraph
from ._style import BRAND, GRAY, INK, PALETTE, color_cycle, get_ax, scale_values

__all__ = ["plot_distributions", "plot_s_profile", "plot_ranking", "plot_lattice", "plot_motif_profile",
           "plot_activity", "plot_s_walks"]


def plot_distributions(H: Hypergraph, axes=None, log: bool = False):
    """Degree and hyperedge-size distributions side by side."""
    from ..metrics import degree_distribution, size_distribution
    if axes is None:
        _, axes = plt.subplots(1, 2, figsize=(9, 3.4))
    for ax, s, lab, col in ((axes[0], degree_distribution(H), "vertex degree", BRAND),
                            (axes[1], size_distribution(H), "hyperedge size", PALETTE[1])):
        ax.bar(s.index.astype(int), s.to_numpy(), color=col, width=0.7)
        ax.set_xlabel(lab)
        ax.set_ylabel("count")
        if log:
            ax.set_yscale("log")
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    return axes


def plot_s_profile(H: Hypergraph, s_values=None, edges: bool = True, measure: str = "component", ax=None,
                   labels: bool = True, title: str | None = None):
    r"""The *s-profile* (new in hatvis): how every hyperedge behaves as the overlap threshold :math:`s` grows.

    Columns are :math:`s=1,2,\dots`, rows are hyperedges (or vertices). With
    ``measure="component"`` a cell shows which :math:`s`-connected component
    the element belongs to (empty if :math:`|e|<s`); with
    ``"betweenness"`` it shows the :math:`s`-betweenness. Strongly overlapping
    groups persist to the right, weakly attached elements drop out early.
    """
    from ..centrality import s_betweenness
    from ..metrics import s_connected_components
    ax = get_ax(ax, figsize=(5.5, 6))
    s_values = list(range(1, max(H.rank(), 1) + 1)) if s_values is None else list(s_values)
    labels_ = H.edges if edges else H.nodes
    M = np.full((len(labels_), len(s_values)), np.nan)
    pos = {x: k for k, x in enumerate(labels_)}
    for j, s in enumerate(s_values):
        if measure == "component":
            comps = s_connected_components(H, s, edges)
            for c_idx, comp in enumerate(comps):
                if len(comp) == 1 and len(comps) > 1:
                    val = -1  # singleton component
                else:
                    val = c_idx
                for x in comp:
                    M[pos[x], j] = val
        else:
            bc = s_betweenness(H, s, edges)
            M[:, j] = bc.reindex(labels_).to_numpy()
    order = np.lexsort(tuple(np.nan_to_num(M[:, j], nan=1e9) for j in reversed(range(M.shape[1]))))
    M = M[order]
    if measure == "component":
        ncomp = int(np.nanmax(M)) + 1 if np.isfinite(M).any() else 1
        cols = ["#D9DEE4"] + color_cycle(max(ncomp, 1))
        from matplotlib.colors import ListedColormap
        cmap = ListedColormap(cols).with_extremes(bad="white")
        ax.imshow(np.ma.masked_invalid(M + 1), aspect="auto", cmap=cmap, vmin=0, vmax=len(cols) - 1,
                  interpolation="nearest")
    else:
        im = ax.imshow(np.ma.masked_invalid(M), aspect="auto", cmap="viridis", interpolation="nearest")
        plt.colorbar(im, ax=ax, fraction=0.05, label="s-betweenness")
    ax.set_xticks(range(len(s_values)), [str(s) for s in s_values])
    ax.set_xlabel("s")
    if labels:
        ax.set_yticks(range(len(labels_)), [str(labels_[i]) for i in order], fontsize=7)
    else:
        ax.set_yticks([])
    ax.set_title(title or ("s-connected components" if measure == "component" else "s-betweenness"))
    return ax


def plot_ranking(values: pd.Series, top: int = 15, ax=None, color=BRAND, title: str | None = None,
                 xlabel: str | None = None):
    """Horizontal bar chart of the largest values of a centrality (or any) Series."""
    ax = get_ax(ax, figsize=(5, 0.3 * min(top, len(values)) + 1))
    s = values.sort_values(ascending=False).head(top)[::-1]
    ax.barh([str(i) for i in s.index], s.to_numpy(), color=color, height=0.65)
    ax.set_xlabel(xlabel or (values.name or "value"))
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(axis="y", labelsize=8)
    if title:
        ax.set_title(title)
    return ax


def plot_lattice(G: nx.DiGraph, ax=None, label: str = "members", size_attr: str = "weight", max_label: int = 4,
                 title: str | None = None):
    """Draw an inclusion lattice (Hasse diagram, :func:`hatvis.patterns.inclusion_lattice`) in levels by size.

    Node area grows with ``size_attr`` (e.g. support); arcs go upwards from a
    set to its covers.
    """
    ax = get_ax(ax, figsize=(8, 5))
    levels: dict[int, list] = {}
    for u, d in G.nodes(data=True):
        levels.setdefault(d.get("level", 0), []).append(u)
    pos = {}
    for lv, us in levels.items():
        us.sort(key=lambda u: (np.mean([pos.get(p, np.array([0, 0]))[0] for p in G.predecessors(u)])
                               if list(G.predecessors(u)) else 0, str(u)))
        for k, u in enumerate(us):
            pos[u] = np.array([k - (len(us) - 1) / 2, lv], float)
    for a, b in G.edges():
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color="#B8C0CA", lw=0.8, zorder=1)
    nodes = list(G.nodes)
    w = np.array([G.nodes[u].get(size_attr, 1.0) for u in nodes], float)
    ax.scatter([pos[u][0] for u in nodes], [pos[u][1] for u in nodes], s=scale_values(w, 40, 420), color=BRAND,
               zorder=2, edgecolors="white")
    for u in nodes:
        mem = G.nodes[u].get(label, (u,))
        txt = ",".join(map(str, mem[:max_label])) + ("…" if len(mem) > max_label else "")
        ax.annotate(txt, pos[u], xytext=(0, 8), textcoords="offset points", ha="center", fontsize=7, color=INK)
    ax.set_ylabel("size")
    ax.set_yticks(sorted(levels))
    ax.set_xticks([])
    for sp in ("top", "right", "bottom"):
        ax.spines[sp].set_visible(False)
    if title:
        ax.set_title(title)
    return ax


def plot_motif_profile(table: pd.DataFrame, column: str = "z", ax=None, title: str | None = None):
    """Bar chart of motif significance (output of :func:`hatvis.motifs.motif_zscores`)."""
    ax = get_ax(ax, figsize=(8, 3))
    v = table[column]
    ax.bar(range(len(v)), v.to_numpy(), color=[PALETTE[2] if x >= 0 else PALETTE[1] for x in v])
    ax.axhline(0, color=GRAY, lw=0.8)
    ax.set_xticks(range(len(v)), [str(i) for i in v.index], rotation=90, fontsize=7)
    ax.set_ylabel(column)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    if title:
        ax.set_title(title)
    return ax


def plot_activity(T: TemporalHypergraph, ax=None, top: int | None = None, title: str | None = None):
    """Vertex activity over time: the number of hyperedges of each vertex per time stamp (heat map)."""
    ax = get_ax(ax, figsize=(8, 4))
    times = T.times
    deg = pd.DataFrame({t: T.at(t).degrees() for t in times}).reindex(T.nodes).fillna(0)
    if top is not None:
        deg = deg.loc[deg.sum(axis=1).sort_values(ascending=False).index[:top]]
    from .matrix import BRAND_CMAP
    im = ax.imshow(deg.to_numpy(), aspect="auto", cmap=BRAND_CMAP, interpolation="nearest")
    ax.set_xticks(range(len(times)), [str(t) for t in times], fontsize=8)
    ax.set_yticks(range(len(deg)), [str(v) for v in deg.index], fontsize=7)
    ax.set_xlabel("time")
    plt.colorbar(im, ax=ax, fraction=0.04, label="hyperedges")
    if title:
        ax.set_title(title)
    return ax


def plot_s_walks(H: Hypergraph, s_values=(1, 2), axes=None, random_state=0, title_prefix: str = ""):
    """Side-by-side :math:`s`-line graphs of the vertices for several :math:`s` (cf. Nagy et al. 2022, Fig. 13)."""
    from ..representations import s_line_graph
    if axes is None:
        _, axes = plt.subplots(1, len(s_values), figsize=(5 * len(s_values), 4.5))
    axes = np.atleast_1d(axes)
    G1 = s_line_graph(H, min(s_values), edges=False)
    pos = nx.spring_layout(G1, seed=random_state)
    for ax, s in zip(axes, s_values, strict=True):
        G = s_line_graph(H, s, edges=False)
        nx.draw_networkx_edges(G, pos, ax=ax, edge_color="#B8C0CA",
                               width=[0.5 + 0.4 * d["weight"] for _, _, d in G.edges(data=True)])
        bc = nx.betweenness_centrality(G) if G.number_of_nodes() else {}
        nodes = list(G.nodes)
        nx.draw_networkx_nodes(G, pos, nodelist=nodes, ax=ax, node_size=scale_values(
            [bc.get(u, 0) for u in nodes], 40, 400) if nodes else 40, node_color=BRAND, edgecolors="white")
        nx.draw_networkx_labels(G, pos, ax=ax, font_size=7)
        ax.set_title(f"{title_prefix}s = {s}")
        ax.axis("off")
    return axes
