> Similarity of vertices, hyperedges and whole hypergraphs. Vertex similarity is the heart of the HAT-VIS visualization (Czvetkó and Abonyi 2024): two vertices are similar when they belong to the same hyperedges with similar…

Source: https://complexsystemsintelligence.github.io/hatvis/api/similarity.html

# `hatvis.similarity`

Similarity of vertices, hyperedges and whole hypergraphs.

Vertex similarity is the heart of the HAT-VIS visualization (Czvetkó and Abonyi 2024): two vertices are similar when they belong to the same hyperedges with similar incidence values. The similarity of the *strongest chain* connecting two vertices (transitive similarity) reveals indirect relations, and $\boldsymbol{\Delta}=\mathbf{1}-\mathbf{S}$ is the dissimilarity that the layout algorithms embed in the plane.

Weighted Jaccard and other profile similarities, transitive closure, hypergraph distances.

## Functions

| [`vertex_similarity`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.similarity.vertex_similarity.html#hatvis.similarity.vertex_similarity)(H[, measure, weighted, ...]) | Vertex similarity matrix $\mathbf{S}$(rows and columns follow `H.nodes`). |
|---|---|
| [`edge_similarity`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.similarity.edge_similarity.html#hatvis.similarity.edge_similarity)(H[, measure, transitive]) | Hyperedge similarity matrix: the vertex similarity of the dual hypergraph. |
| [`transitive_closure`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.similarity.transitive_closure.html#hatvis.similarity.transitive_closure)(S[, method]) | Transitive closure of a similarity matrix (strongest-chain similarity). |
| [`dissimilarity`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.similarity.dissimilarity.html#hatvis.similarity.dissimilarity)(H[, measure, weighted, ...]) | Dissimilarity matrix $\boldsymbol{\Delta}=\mathbf{1}-\mathbf{S}$ used by the similarity layouts. |
| [`hypergraph_distance`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.similarity.hypergraph_distance.html#hatvis.similarity.hypergraph_distance)(H1, H2[, kind]) | Distance between two hypergraphs. |
| [`pairwise_profile_similarity`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.similarity.pairwise_profile_similarity.html#hatvis.similarity.pairwise_profile_similarity)(X[, measure]) | Similarity between the rows of a non-negative profile matrix `X`. |
