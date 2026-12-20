> Parallel Aggregated Ordered Hypergraph (PAOH) view (Valdivia et al. 2021). Vertices are horizontal lines (rows), every hyperedge is a vertical line with dots at its members.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.plotting.plot_paoh.html

# hatvis.plotting.plot_paoh

hatvis.plotting.plot_paoh(*H*, ***, *ax=None*, *time=None*, *row_order='barycentric'*, *edge_color=None*, *labels=True*, *label_size=7*, *title=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/plotting/matrix.html#plot_paoh)

Parallel Aggregated Ordered Hypergraph (PAOH) view (Valdivia et al. 2021).

Vertices are horizontal lines (rows), every hyperedge is a vertical line with dots at its members. With `time` (an `edge_data` column) the columns are grouped by time stamp and separated by gaps, which makes the evolution of a dynamic hypergraph readable without any node-link clutter.

## Examples using `hatvis.plotting.plot_paoh`

!

[PAOH: a dynamic hypergraph without clutter](https://complexsystemsintelligence.github.io/hatvis/auto_examples/02_matrix_views/plot_07_paoh.html)

PAOH: a dynamic hypergraph without clutter
