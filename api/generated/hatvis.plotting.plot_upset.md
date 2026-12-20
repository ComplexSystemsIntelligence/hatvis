> UpSet plot (Lex et al. 2014) of a hypergraph. by="edges": one column per distinct vertex set (hyperedge pattern), bar height = total weight (or multiplicity) of the hyperedges with that set, dot matrix = the member vertices…

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.plotting.plot_upset.html

# hatvis.plotting.plot_upset

hatvis.plotting.plot_upset(*H*, *by='edges'*, *max_bars=20*, *weighted=True*, *fig=None*, *title=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/plotting/matrix.html#plot_upset)

UpSet plot (Lex et al. 2014) of a hypergraph.

`by="edges"`: one column per distinct vertex set (hyperedge pattern), bar height = total weight (or multiplicity) of the hyperedges with that set, dot matrix = the member vertices, horizontal bars = vertex degrees. This is the natural view of frequent itemsets. `by="nodes"`: the dual view, one column per distinct membership pattern of the vertices. Returns the figure and a dict of axes.

## Examples using `hatvis.plotting.plot_upset`

!

[UpSet view of frequent theme combinations](https://complexsystemsintelligence.github.io/hatvis/auto_examples/02_matrix_views/plot_08_upset.html)

UpSet view of frequent theme combinations
