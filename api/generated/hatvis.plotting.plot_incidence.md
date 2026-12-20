> Incidence matrix as a heat map, optionally seriated and with highlighted biclusters. order: "barycentric" (HAT-VIS iteration), "correspondence", "hierarchical", None or an explicit (row_labels, col_labels) tuple.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.plotting.plot_incidence.html

# hatvis.plotting.plot_incidence

hatvis.plotting.plot_incidence(*H*, *order='barycentric'*, ***, *ax=None*, *weighted=True*, *transpose=False*, *biclusters=None*, *labels=True*, *cmap=None*, *colorbar=False*, *grid=True*, *node_groups=None*, *label_size=7*, *title=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/plotting/matrix.html#plot_incidence)

Incidence matrix as a heat map, optionally seriated and with highlighted biclusters.

`order`: `"barycentric"` (HAT-VIS iteration), `"correspondence"`, `"hierarchical"`, `None` or an explicit `(row_labels,col_labels)` tuple. `transpose=True` puts the hyperedges in rows (as in the manufacturing-space figure of Nagy et al. 2022). `biclusters` is the output of [`hatvis.seriation.bicluster_blocks()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.seriation.bicluster_blocks.html#hatvis.seriation.bicluster_blocks); each block is outlined by the rectangle spanning its rows and columns in the current order. `node_groups` colors the vertex tick labels by a `node_data` column.

## Examples using `hatvis.plotting.plot_incidence`

!

[A first hypergraph: incidence matrix, dual and degrees](https://complexsystemsintelligence.github.io/hatvis/auto_examples/01_representations/plot_01_quickstart.html)

A first hypergraph: incidence matrix, dual and degrees

!

[Seriation of the incidence matrix](https://complexsystemsintelligence.github.io/hatvis/auto_examples/02_matrix_views/plot_05_seriation.html)

Seriation of the incidence matrix

!

[Biclusters of the manufacturing space](https://complexsystemsintelligence.github.io/hatvis/auto_examples/02_matrix_views/plot_06_biclusters.html)

Biclusters of the manufacturing space

!

[Forming manufacturing cells from the hypergraph](https://complexsystemsintelligence.github.io/hatvis/auto_examples/06_clustering/plot_22_cell_formation.html)

Forming manufacturing cells from the hypergraph

!

[Co-clustering vertices and hyperedges](https://complexsystemsintelligence.github.io/hatvis/auto_examples/06_clustering/plot_24_coclustering.html)

Co-clustering vertices and hyperedges
