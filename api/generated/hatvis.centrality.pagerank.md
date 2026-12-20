> PageRank of the hypergraph random walk. The walker at vertex u picks a hyperedge eni u with probability w_e/d_u and then a vertex v∈ e with probability γ_e(v)/Σ_x∈ eγ_e(x) (Zhou et al. 2006).

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.pagerank.html

# hatvis.centrality.pagerank

hatvis.centrality.pagerank(*H*, *alpha=0.85*, *personalization=None*, *edge_dependent=True*, *tol=1e-12*, *max_iter=1000*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/centrality.html#pagerank)

PageRank of the hypergraph random walk.

The walker at vertex $u$ picks a hyperedge $e\ni u$ with probability $w_e/d_u$ and then a vertex $v\in e$ with probability $\gamma_e(v)/\sum_{x\in e}\gamma_e(x)$ (Zhou et al. 2006). With `edge_dependent=True` the incidence values act as edge-dependent vertex weights $\gamma_e(v)=b_{ve}$ (Chitra and Raphael 2019); otherwise the second step is uniform. With probability $1-\alpha$ the walker teleports.
