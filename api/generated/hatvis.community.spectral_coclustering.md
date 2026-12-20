> Simultaneous clustering of vertices and hyperedges (spectral co-clustering, Dhillon 2001). Bipartite spectral partitioning of the (weighted) incidence matrix, as implemented in scikit-learn.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.community.spectral_coclustering.html

# hatvis.community.spectral_coclustering

hatvis.community.spectral_coclustering(*H*, *n_clusters*, *random_state=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/community.html#spectral_coclustering)

Simultaneous clustering of vertices and hyperedges (spectral co-clustering, Dhillon 2001).

Bipartite spectral partitioning of the (weighted) incidence matrix, as implemented in scikit-learn. Returns `(vertexlabels,hyperedgelabels)`; a pair of equal labels defines a bicluster — a block of the incidence matrix that the seriated matrix plot can highlight. Empty rows or columns receive the label `-1`.
