> Community detection and clustering of hypergraphs. hypergraph modularity (strict / all-or-nothing form of Kamiński et al. 2019 and Chodrow, Veldt and Benson 2021) and the graph modularity of projections;

Source: https://complexsystemsintelligence.github.io/hatvis/api/community.html

# `hatvis.community`

Community detection and clustering of hypergraphs.

- hypergraph modularity (strict / all-or-nothing form of Kamiński et al. 2019 and Chodrow, Veldt and Benson 2021) and the graph modularity of projections;

- a Louvain-type local-moving and aggregation heuristic that maximizes the hypergraph modularity directly;

- Louvain on the clique expansion or on the line graph (as in Nagy et al. 2022);

- label propagation on the vertex–hyperedge incidence structure;

- spectral co-clustering of the incidence matrix (simultaneous clusters of vertices and hyperedges, Dhillon 2001).

Strict hypergraph modularity, hypergraph Louvain, Louvain on projections, label propagation, co-clustering.

## Functions

| [`modularity`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.community.modularity.html#hatvis.community.modularity)(H, partition[, resolution]) | Strict (all-or-nothing) hypergraph modularity. |
|---|---|
| [`graph_modularity`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.community.graph_modularity.html#hatvis.community.graph_modularity)(H, partition[, projection, ...]) | Newman–Girvan modularity of a projection (clique expansion of the vertices). |
| [`hypergraph_louvain`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.community.hypergraph_louvain.html#hatvis.community.hypergraph_louvain)(H[, resolution, init, ...]) | Maximize the strict hypergraph modularity ([`modularity()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.community.modularity.html#hatvis.community.modularity)) by local moving and merging. |
| [`louvain`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.community.louvain.html#hatvis.community.louvain)(H[, target, weighting, resolution, ...]) | Louvain communities of a projection (networkx implementation). |
| [`label_propagation`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.community.label_propagation.html#hatvis.community.label_propagation)(H[, max_iter, random_state]) | Label propagation through the incidence structure (after Raghavan et al. 2007). |
| [`spectral_coclustering`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.community.spectral_coclustering.html#hatvis.community.spectral_coclustering)(H, n_clusters[, ...]) | Simultaneous clustering of vertices and hyperedges (spectral co-clustering, Dhillon 2001). |
| [`partition_sizes`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.community.partition_sizes.html#hatvis.community.partition_sizes)(partition) | Number of members per community, largest first. |
| [`communities`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.community.communities.html#hatvis.community.communities)(partition) | Partition as a list of member lists (community 0 first). |
