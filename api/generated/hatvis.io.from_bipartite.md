> Build a hypergraph from a bipartite graph (inverse of star_expansion()). The hyperedge side is edge_nodes or the nodes whose kind_attr equals edge_value (kind="edge" is also recognized). Graph edge weights become incidence values.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.io.from_bipartite.html

# hatvis.io.from_bipartite

hatvis.io.from_bipartite(*G*, *edge_nodes=None*, *kind_attr='bipartite'*, *edge_value=1*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/io.html#from_bipartite)

Build a hypergraph from a bipartite graph (inverse of [`star_expansion()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.representations.star_expansion.html#hatvis.representations.star_expansion)).

The hyperedge side is `edge_nodes` or the nodes whose `kind_attr` equals `edge_value` (`kind="edge"` is also recognized). Graph edge weights become incidence values.
