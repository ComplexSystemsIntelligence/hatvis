> Random walks and spectral methods. Random walks on hypergraphs differ in how the walker moves through a hyperedge. The Zhou walk (Zhou, Huang and Schölkopf 2006) picks a hyperedge and then a vertex uniformly;

Source: https://complexsystemsintelligence.github.io/hatvis/api/spectral.html

# `hatvis.spectral`

Random walks and spectral methods.

Random walks on hypergraphs differ in how the walker moves through a hyperedge. The *Zhou walk* (Zhou, Huang and Schölkopf 2006) picks a hyperedge and then a vertex uniformly; the *edge-dependent* walk uses vertex weights that depend on the hyperedge (Chitra and Raphael 2019); the *higher-order* walk of Carletti et al. (2020) favours large hyperedges. Spectral embeddings and spectral clustering use the eigenvectors of the hypergraph Laplacian.

Transition matrices, stationary distributions, spectral embedding and clustering.

## Functions

| [`transition_matrix`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.spectral.transition_matrix.html#hatvis.spectral.transition_matrix)(H[, kind]) | Row-stochastic transition matrix of a random walk on the vertices. |
|---|---|
| [`stationary_distribution`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.spectral.stationary_distribution.html#hatvis.spectral.stationary_distribution)(H[, kind, tol, max_iter]) | Stationary distribution $\boldsymbol{\pi}=\boldsymbol{\pi}\mathbf{P}$ of a random walk. |
| [`spectral_embedding`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.spectral.spectral_embedding.html#hatvis.spectral.spectral_embedding)(H[, dim, kind, drop_first]) | Spectral embedding of the vertices (Zhou et al. 2006). |
| [`spectral_clustering`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.spectral.spectral_clustering.html#hatvis.spectral.spectral_clustering)(H, n_clusters[, kind, ...]) | Spectral clustering of the vertices with the hypergraph Laplacian (Zhou et al. 2006). |
| [`fiedler_vector`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.spectral.fiedler_vector.html#hatvis.spectral.fiedler_vector)(H[, kind]) | Eigenvector of the second smallest Laplacian eigenvalue (sign fixed: first entry non-negative). |
| [`algebraic_connectivity`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.spectral.algebraic_connectivity.html#hatvis.spectral.algebraic_connectivity)(H[, kind]) | Second smallest Laplacian eigenvalue (zero iff the hypergraph is disconnected). |
