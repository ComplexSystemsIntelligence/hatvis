> Hypergraph of the roof: every parameter is a hyperedge of itself and the parameters it correlates with. Only correlations with absolute value above threshold are used;

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.qfd.correlation_hypergraph.html

# hatvis.qfd.correlation_hypergraph

hatvis.qfd.correlation_hypergraph(*correlation*, *threshold=0.0*, *name=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/qfd.html#correlation_hypergraph)

Hypergraph of the roof: every parameter is a hyperedge of itself and the parameters it correlates with.

Only correlations with absolute value above `threshold` are used; the signed value is kept as the incidence value (the parameter itself gets 1).
