"""hatvis — Hypergraph Analysis and Visualization Toolbox.

The Python successor of the MATLAB HAT-VIS toolbox (Czvetkó and Abonyi 2024)
and of the HyperGodot viewer (Ficsor et al. 2025): hypergraph data structures
and representations, interchange with other hypergraph libraries, similarity-
based and force-directed layouts, matrix and set visualizations, structural
analysis, centrality, clustering, frequent patterns, higher-order motifs, null
models, combinatorial problem solving, dynamics and learning on hypergraphs.

>>> import hatvis as hv
>>> H = hv.Hypergraph({"e1": ["a", "b", "c"], "e2": ["b", "c", "d"], "e3": ["d", "e"]})
>>> int(H.summary()["hyperedges"])
3
>>> hv.s_betweenness(H, s=1).round(2).to_dict()
{'e1': 0.0, 'e2': 1.0, 'e3': 0.0}
"""

from . import (
               centrality,
               community,
               datasets,
               dynamics,
               interactive,
               io,
               layout,
               learning,
               metrics,
               models,
               motifs,
               partition,
               patterns,
               plotting,
               problems,
               qfd,
               representations,
               seriation,
               similarity,
               spectral,
               temporal,
)
from .centrality import (
               average_s_centrality,
               clique_eigenvector,
               degree_centrality,
               edge_strength,
               h_eigenvector,
               hypercore_numbers,
               hypercoreness,
               node_edge_eigenvector,
               pagerank,
               s_betweenness,
               s_centrality_table,
               s_closeness,
               s_eigenvector,
               s_harmonic_closeness,
               z_eigenvector,
)
from .community import (
               graph_modularity,
               hypergraph_louvain,
               label_propagation,
               louvain,
               modularity,
               spectral_coclustering,
)
from .core import DirectedHypergraph, Hypergraph, TemporalHypergraph, union
from .interactive import to_html
from .io import from_hif, read_hif, read_hypergodot, to_hif, write_hif, write_hypergodot
from .layout import (
               layout_bipartite,
               layout_circular,
               layout_force,
               layout_grid,
               layout_membership,
               layout_quality,
               layout_radial,
               layout_similarity,
               layout_spectral,
)
from .metrics import (
               degree_distribution,
               s_component_profile,
               s_connected_components,
               s_diameter,
               s_distance,
               simpliciality,
               size_distribution,
)
from .patterns import association_rules, closed_itemsets, frequent_itemsets, itemset_hypergraph, maximal_itemsets
from .representations import clique_adjacency, clique_expansion, laplacian, line_graph, s_line_graph, star_expansion
from .seriation import seriate
from .similarity import dissimilarity, edge_similarity, transitive_closure, vertex_similarity
from .spectral import spectral_clustering, spectral_embedding, transition_matrix

__version__ = "1.0"

__all__ = [
    "Hypergraph", "DirectedHypergraph", "TemporalHypergraph", "union",
    "centrality", "community", "datasets", "dynamics", "interactive", "io", "layout", "learning", "metrics",
    "models", "motifs", "partition", "patterns", "plotting", "problems", "qfd", "representations",
    "seriation", "similarity", "spectral", "temporal",
    "clique_adjacency", "clique_expansion", "star_expansion", "line_graph", "s_line_graph", "laplacian",
    "to_hif", "from_hif", "read_hif", "write_hif", "read_hypergodot", "write_hypergodot", "to_html",
    "vertex_similarity", "edge_similarity", "transitive_closure", "dissimilarity",
    "degree_distribution", "size_distribution", "s_connected_components", "s_distance", "s_diameter",
    "s_component_profile", "simpliciality",
    "degree_centrality", "edge_strength", "s_betweenness", "s_closeness", "s_harmonic_closeness",
    "s_eigenvector", "average_s_centrality", "s_centrality_table", "clique_eigenvector", "z_eigenvector",
    "h_eigenvector", "node_edge_eigenvector", "pagerank", "hypercore_numbers", "hypercoreness",
    "transition_matrix", "spectral_embedding", "spectral_clustering",
    "modularity", "graph_modularity", "hypergraph_louvain", "louvain", "label_propagation",
    "spectral_coclustering",
    "frequent_itemsets", "closed_itemsets", "maximal_itemsets", "association_rules", "itemset_hypergraph",
    "layout_similarity", "layout_force", "layout_membership", "layout_circular", "layout_grid", "layout_radial",
    "layout_spectral", "layout_bipartite", "layout_quality", "seriate",
    "__version__",
]
