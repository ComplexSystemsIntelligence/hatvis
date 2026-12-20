> Generalized hypergraph of a house of quality (Abonyi and Czvetkó 2022). Hyperedges may contain other hyperedges: the vertex set is Vcup E (requirements and parameters) and the hyperedge of parameter k contains the requirements it…

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.qfd.generalized_qfd_hypergraph.html

# hatvis.qfd.generalized_qfd_hypergraph

hatvis.qfd.generalized_qfd_hypergraph(*relationship*, *correlation=None*, *importance=None*, *name=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/qfd.html#generalized_qfd_hypergraph)

Generalized hypergraph of a house of quality (Abonyi and Czvetkó 2022).

Hyperedges may contain other hyperedges: the vertex set is $V\cup E$ (requirements and parameters) and the hyperedge of parameter $k$ contains the requirements it influences and the parameters it is correlated with, so that the incidence matrix has size $(|V|+|E|)\times|E|$ and direct and indirect effects can be analyzed together. `node_data["kind"]` is `"CR"` or `"DP"`.
