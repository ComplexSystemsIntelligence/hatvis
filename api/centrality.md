> Centrality measures for vertices and hyperedges. degree-type: (weighted) degree, hyperedge size and strength; s-walk based (Aksoy et al.

Source: https://complexsystemsintelligence.github.io/hatvis/api/centrality.html

# `hatvis.centrality`

Centrality measures for vertices and hyperedges.

- degree-type: (weighted) degree, hyperedge size and strength;

- $s$-walk based (Aksoy et al. 2020): $s$-betweenness, $s$-closeness, harmonic $s$-closeness, $s$-eigenvector and their averages over $s$ (Nagy et al. 2022);

- spectral: clique-expansion eigenvector (CEC), Z- and H-eigenvector centralities of uniform hypergraphs (Benson 2019), nonlinear node–edge eigenvector centralities (Tudisco and Higham 2021), hypergraph PageRank;

- hyper-coreness (Mancastroppa et al. 2023).

Degree, s-centralities, clique/Z/H-eigenvector and nonlinear node-edge centralities, PageRank, hyper-cores.

## Functions

| [`degree_centrality`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.degree_centrality.html#hatvis.centrality.degree_centrality)(H[, weighted, normalized]) | Vertex degree, divided by the number of hyperedges (or the total weight) when `normalized`. |
|---|---|
| [`edge_strength`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.edge_strength.html#hatvis.centrality.edge_strength)(H[, normalized]) | Strength of a hyperedge: $w_e\sum_{i} b_{ie}$ (size for an unweighted hypergraph). |
| [`s_betweenness`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.s_betweenness.html#hatvis.centrality.s_betweenness)(H[, s, edges, normalized]) | The $s$-betweenness centrality (Aksoy et al. 2020). |
| [`s_closeness`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.s_closeness.html#hatvis.centrality.s_closeness)(H[, s, edges]) | The $s$-closeness centrality: reciprocal mean $s$-distance to the reachable elements. |
| [`s_harmonic_closeness`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.s_harmonic_closeness.html#hatvis.centrality.s_harmonic_closeness)(H[, s, edges]) | Harmonic $s$-closeness: $HCC_s(e)=\frac{1}{\|E_s\|-1}\sum_{f\in E_s, f\ne e} 1/d_s(e,f)$, with $E_s=\{e:\|e\|\ge s\}$ (unreachable pairs contribute 0). |
| [`s_eigenvector`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.s_eigenvector.html#hatvis.centrality.s_eigenvector)(H[, s, edges, weight]) | The $s$-eigenvector centrality: principal eigenvector of the $s$-line graph. |
| [`average_s_centrality`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.average_s_centrality.html#hatvis.centrality.average_s_centrality)(H[, func, s_max, edges]) | Average of an $s$-centrality over $s=1,\dots,s_{\max}$. |
| [`s_centrality_table`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.s_centrality_table.html#hatvis.centrality.s_centrality_table)(H[, s_values, edges]) | Table of $s$-betweenness and harmonic $s$-closeness for several $s$ values. |
| [`clique_eigenvector`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.clique_eigenvector.html#hatvis.centrality.clique_eigenvector)(H[, weighting]) | Clique-expansion eigenvector centrality (CEC; Benson 2019): Perron vector of $\mathbf{A}$. |
| [`z_eigenvector`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.z_eigenvector.html#hatvis.centrality.z_eigenvector)(H[, alpha, tol, max_iter]) | Z-eigenvector centrality (ZEC) of a uniform hypergraph (Benson 2019). |
| [`h_eigenvector`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.h_eigenvector.html#hatvis.centrality.h_eigenvector)(H[, tol, max_iter]) | H-eigenvector centrality (HEC) of a uniform hypergraph (Benson 2019). |
| [`node_edge_eigenvector`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.node_edge_eigenvector.html#hatvis.centrality.node_edge_eigenvector)(H[, kind, p, tol, ...]) | Node and edge nonlinear eigenvector centralities (Tudisco and Higham 2021). |
| [`pagerank`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.pagerank.html#hatvis.centrality.pagerank)(H[, alpha, personalization, ...]) | PageRank of the hypergraph random walk. |
| [`hypercore_numbers`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.hypercore_numbers.html#hatvis.centrality.hypercore_numbers)(H[, m]) | Core numbers of the $(k,m)$-hyper-core decomposition (Mancastroppa et al. 2023). |
| [`hypercoreness`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.hypercoreness.html#hatvis.centrality.hypercoreness)(H[, m_values]) | Hyper-coreness $R(i)=\sum_{m}C_m(i)/k_{\max}(m)$ (Mancastroppa et al. 2023). |
