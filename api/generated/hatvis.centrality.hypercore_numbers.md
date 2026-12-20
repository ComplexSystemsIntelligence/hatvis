> Core numbers of the (k,m)-hyper-core decomposition (Mancastroppa et al. 2023). The (k,m)-hyper-core is the maximal sub-hypergraph in which every vertex belongs to at least k hyperedges that have at least m vertices inside the…

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.centrality.hypercore_numbers.html

# hatvis.centrality.hypercore_numbers

hatvis.centrality.hypercore_numbers(*H*, *m=2*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/centrality.html#hypercore_numbers)

Core numbers of the $(k,m)$-hyper-core decomposition (Mancastroppa et al. 2023).

The $(k,m)$-hyper-core is the maximal sub-hypergraph in which every vertex belongs to at least $k$ hyperedges that have at least $m$ vertices *inside the core* (hyperedges shrink as vertices are removed). Returns, for each vertex, the largest $k$ for which it is in the core.
