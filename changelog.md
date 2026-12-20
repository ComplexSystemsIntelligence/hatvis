> Release history of hatvis: new methods, changes and fixes in every version.

Source: https://complexsystemsintelligence.github.io/hatvis/changelog.html

# Changelog

## 1.0 (2026-11-29)

First release.

- **Data model**: `Hypergraph` on a sparse incidence matrix with hyperedge weights, fuzzy memberships and α-cuts, vertex and hyperedge attributes, dual, restriction and collapsing; `DirectedHypergraph` (hyperarcs with tail and head sets) and `TemporalHypergraph`.

- **Representations**: clique and star expansions, line and s-line graphs, intersection and co-occurrence matrices, four hypergraph Laplacians, adjacency, degree and Laplacian tensors, simplicial closure.

- **Interchange**: HIF (read and write), HyperGodot text files, SPMF itemsets and rules, incidence CSV and Excel; converters to and from HyperNetX, XGI, Hypergraphx and NetworkX bipartite graphs.

- **Visualization**: barycentric, correspondence and hierarchical seriation with quality measures and bicluster blocks; HAT-VIS similarity layout with max-product transitive closure, classical MDS and Sammon mapping; HyperGodot force-directed layout; a membership-aware layout that keeps non-members out of hyperedge regions; circular, radial, spectral and bipartite layouts; layout quality (stress, intrusions); seven hyperedge styles; PAOH and UpSet views; house of quality; primal-dual views; interactive HTML viewer.

- **Analysis**: s-components, s-distances and s-profiles; s-betweenness, s-closeness and averages over s; clique, Z-, H- and nonlinear node-edge eigenvector centralities; PageRank; hyper-cores; clustering coefficients, assortativity, nestedness, simpliciality, entropies.

- **Clustering and partitioning**: strict and all-or-nothing hypergraph modularity, hypergraph Louvain, label propagation, spectral clustering and co-clustering, Fiduccia-Mattheyses and recursive bisection, cut metrics.

- **Patterns**: itemset hypergraphs, frequent, closed and maximal itemsets, association-rule hyperarcs, ARHP weights, statistically validated hyperedges, inclusion lattices and formal concepts.

- **Higher-order structure**: h-motifs and node motifs with z-scores against uniform, random, Chung-Lu and configuration null models; planted-partition generator.

- **Problem solving**: set cover and hitting set (exact and greedy), minimal transversals, matching, coloring and 2-colorability, GYO reduction and join trees, conformality and the Helly property, B-reachability and shortest hyperpaths, hypergraph and network-flow based QFD.

- **Dynamics and learning**: diffusion, nonlinear group consensus, threshold contagion, label spreading (with class mass normalization), HGNN features and classifier, hyperedge prediction; temporal turnover, persistence, differences and centrality.

- **Datasets**: HAT-VIS and HyperGodot examples, collaborative manufacturing CPS, electric-car QFD, wire-harness assembly network, synthetic news transactions.

- 39 gallery examples, Sphinx documentation and the companion book *Hypergraph Analysis and Visualization in Python* (PDF, EPUB, web edition).
