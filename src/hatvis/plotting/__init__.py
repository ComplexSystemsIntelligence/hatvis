"""Plotting functions of hatvis (matplotlib).

Every function takes ``ax=None`` (or ``axes``/``fig``), returns the axes and
never calls ``plt.show()``. Categorical colors follow the Okabe–Ito palette
:data:`PALETTE`.
"""

from ._style import BRAND, GRAY, INK, LINESTYLES, MARKERS, PALETTE, color_cycle
from .analysis import (
                       plot_activity,
                       plot_distributions,
                       plot_lattice,
                       plot_motif_profile,
                       plot_ranking,
                       plot_s_profile,
                       plot_s_walks,
)
from .geometry import (
                       convex_hull,
                       ellipse_points,
                       isocontour,
                       min_volume_ellipse,
                       minimum_spanning_segments,
                       padded_hull,
                       polygon_area,
                       smooth_closed_curve,
)
from .matrix import plot_house_of_quality, plot_incidence, plot_paoh, plot_similarity_matrix, plot_upset
from .nodelink import (
                       draw_bipartite,
                       draw_circular,
                       draw_clique,
                       draw_hatvis,
                       draw_hypergraph,
                       draw_line_graph,
                       draw_primal_dual,
                       resolve_layout,
)

__all__ = [
    "PALETTE", "BRAND", "GRAY", "INK", "LINESTYLES", "MARKERS", "color_cycle",
    "draw_hypergraph", "draw_hatvis", "draw_bipartite", "draw_clique", "draw_line_graph", "draw_circular",
    "draw_primal_dual", "resolve_layout",
    "plot_incidence", "plot_paoh", "plot_upset", "plot_house_of_quality", "plot_similarity_matrix",
    "plot_distributions", "plot_s_profile", "plot_ranking", "plot_lattice", "plot_motif_profile",
    "plot_activity", "plot_s_walks",
    "convex_hull", "padded_hull", "smooth_closed_curve", "polygon_area", "min_volume_ellipse",
    "ellipse_points", "minimum_spanning_segments", "isocontour",
]
