> The s-connected components. edges=True: sets of hyperedges pairwise connected by s-walks (sequences of hyperedges whose consecutive members share at least s vertices).

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.metrics.s_connected_components.html

# hatvis.metrics.s_connected_components

hatvis.metrics.s_connected_components(*H*, *s=1*, *edges=True*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/metrics.html#s_connected_components)

The $s$-connected components.

`edges=True`: sets of hyperedges pairwise connected by $s$-walks (sequences of hyperedges whose consecutive members share at least $s$ vertices). `edges=False`: the same for vertices (walks through vertex pairs that share at least $s$ hyperedges). Components are sorted by decreasing size.
