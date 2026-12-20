> The s-betweenness centrality (Aksoy et al. 2020). BC_s(e)=Σ_fne ene gσ^s_fg(e)/σ^s_fg, the share of shortest s-walks between other hyperedges that pass through e; it is the betweenness of e in the s-line graph.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.s_betweenness.html

# hatvis.centrality.s_betweenness

hatvis.centrality.s_betweenness(*H*, *s=1*, *edges=True*, *normalized=True*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/centrality.html#s_betweenness)

The $s$-betweenness centrality (Aksoy et al. 2020).

$BC_s(e)=\sum_{f\ne e\ne g}\sigma^s_{fg}(e)/\sigma^s_{fg}$, the share of shortest $s$-walks between other hyperedges that pass through $e$; it is the betweenness of $e$ in the $s$-line graph. `edges=False` ranks the vertices (via the dual). Elements with $|e|<s$ get 0.
