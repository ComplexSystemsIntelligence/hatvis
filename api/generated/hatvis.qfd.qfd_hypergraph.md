> Hypergraph of a house of quality: vertices = requirements, hyperedges = parameters. The incidence value of requirement i in parameter k is the relationship score a_ik (e.g.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.qfd.qfd_hypergraph.html

# hatvis.qfd.qfd_hypergraph

hatvis.qfd.qfd_hypergraph(*relationship*, *importance=None*, *weighted=True*, *name=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/qfd.html#qfd_hypergraph)

Hypergraph of a house of quality: vertices = requirements, hyperedges = parameters.

The incidence value of requirement $i$ in parameter $k$ is the relationship score $a_{ik}$ (e.g. 9/3/1), multiplied by the importance rating $\lambda_i$ when `importance` is given (as in HAT-VIS); `weighted=False` keeps only the 0/1 pattern. The importance is stored in `node_data["importance"]`.
