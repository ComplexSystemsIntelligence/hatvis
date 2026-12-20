> Biclusters of the incidence matrix by spectral co-clustering. Returns a list of {"nodes", "edges", "density"} dictionaries, the densest first; blocks with density below min_density are dropped.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.seriation.bicluster_blocks.html

# hatvis.seriation.bicluster_blocks

hatvis.seriation.bicluster_blocks(*H*, *n_clusters*, *random_state=None*, *min_density=0.5*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/seriation.html#bicluster_blocks)

Biclusters of the incidence matrix by spectral co-clustering.

Returns a list of `{"nodes","edges","density"}` dictionaries, the densest first; blocks with density below `min_density` are dropped. Use with [`hatvis.plotting.plot_incidence()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.plotting.plot_incidence.html#hatvis.plotting.plot_incidence) to highlight them.

## Examples using `hatvis.seriation.bicluster_blocks`

!

[Biclusters of the manufacturing space](https://complexsystemsintelligence.github.io/hatvis/auto_examples/02_matrix_views/plot_06_biclusters.html)

Biclusters of the manufacturing space
